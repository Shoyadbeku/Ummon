"""Demo savdo mexanizmi: virtual broker va har tekshiruvda ishlaydigan dvigatel.

Barcha "ijro"lar SQLite bazasidagi yozuvlardan iborat. Bu modulda tarmoqqa
buyurtma yuboradigan kod yo'q.
"""

from __future__ import annotations

import sqlite3

from config import (
    ASSETS, DIP, HOLD, HOUR_MS, INVESTMENTS, MINUTE_MS, SIGNAL_MAX_AGE_MS, TREND, Settings, coin,
)
from database import Database, now_ms
from logger import get_logger
from market_data import MarketData, MarketDataError
from risk_manager import EntryPlan, check_exit, plan_entry, sell_fill
from strategy import BUY, WAIT, generate_signals, should_sell

SIGNAL_EXIT = "SELL_SIGNAL"
EQUITY_INTERVAL_MS = 5 * MINUTE_MS
# RSI (Wilder) boshlang'ich nuqtaga bog'liq; shuncha sham bilan bu ta'sir yo'qoladi
SIGNAL_LOOKBACK = 500

STRATEGY_LABELS = {TREND: "Trend", DIP: "Tushganda olish", HOLD: "Ushlab turish"}

EXIT_LABELS = {
    "STOP_LOSS": "Stop-Loss",
    "TAKE_PROFIT": "Take-Profit",
    SIGNAL_EXIT: "SELL signali",
    "END_OF_TEST": "Sinov yakuni",
}


class PaperBroker:
    """Virtual hisob. Har bir ochish va yopish bitta atomik tranzaksiyada bajariladi."""

    def __init__(self, db: Database, settings: Settings) -> None:
        self.db = db
        self.settings = settings

    def equity(self) -> float:
        """Naqd + ochiq pozitsiyalarning oxirgi narxdagi qiymati."""
        prices = self.db.prices()
        return self.db.account()["cash"] + sum(
            t["quantity"] * prices.get(t["symbol"], t["entry_price"]) for t in self.db.open_trades()
        )

    def open_long(
        self, symbol: str, price: float, signal_candle: int, ts: int, strategy: str = TREND
    ) -> tuple[EntryPlan | None, str]:
        """Virtual BUY. (reja, natija matni) qaytaradi; rad etilsa reja None."""
        # Barcha tekshiruvlar yozish qulfi ostida: ular va yozuv orasida holat o'zgara olmaydi
        with self.db.transaction() as conn:
            stop = conn.execute("SELECT value FROM state WHERE key = 'emergency_stop'").fetchone()
            if stop and stop["value"] == "1":
                return None, "Emergency Stop yoqilgan: savdo ochilmadi"
            if conn.execute("SELECT 1 FROM trades WHERE status = 'OPEN' AND symbol = ?", (symbol,)).fetchone():
                return None, "Ochiq pozitsiya bor: takroriy savdo ochilmadi"
            if conn.execute(
                "SELECT 1 FROM trades WHERE symbol = ? AND signal_candle = ?", (symbol, signal_candle)
            ).fetchone():
                return None, "Bu signal bo'yicha savdo allaqachon bo'lgan"
            cash = conn.execute("SELECT cash FROM account WHERE id = 1").fetchone()["cash"]
            invested = conn.execute(
                "SELECT COALESCE(SUM(t.quantity * COALESCE(CAST(s.value AS REAL), t.entry_price)), 0) AS total"
                " FROM trades t LEFT JOIN state s ON s.key = 'price:' || t.symbol WHERE t.status = 'OPEN'"
            ).fetchone()["total"]
            plan = plan_entry(price, cash + invested, cash, ASSETS[symbol], self.settings, strategy)
            if plan is None:
                return None, "Bo'sh virtual balans yangi savdo uchun yetarli emas"
            conn.execute("UPDATE account SET cash = cash - ? WHERE id = 1", (plan.total_cost,))
            conn.execute(
                "INSERT INTO trades (status, symbol, strategy, signal_candle, quantity, entry_time, entry_price, entry_fee,"
                " stop_price, take_price, risk_amount, checked_until)"
                " VALUES ('OPEN', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (symbol, strategy, signal_candle, plan.quantity, ts, plan.fill_price, plan.fee,
                 plan.stop_price, plan.take_price, plan.risk_amount, ts),
            )
        return plan, "Virtual BUY bajarildi"

    def close_long(self, symbol: str, price: float, reason: str, ts: int) -> float | None:
        """Virtual SELL. Sof foyda/zararni qaytaradi; ochiq pozitsiya bo'lmasa None."""
        with self.db.transaction() as conn:
            trade = conn.execute("SELECT * FROM trades WHERE status = 'OPEN' AND symbol = ?", (symbol,)).fetchone()
            if trade is None:
                return None
            fill = sell_fill(price, self.settings)
            gross = trade["quantity"] * fill
            fee = gross * self.settings.fee_rate
            pnl = gross - fee - trade["quantity"] * trade["entry_price"] - trade["entry_fee"]
            conn.execute(
                "UPDATE trades SET status = 'CLOSED', exit_time = ?, exit_price = ?, exit_fee = ?,"
                " exit_reason = ?, pnl = ? WHERE id = ?",
                (ts, fill, fee, reason, pnl, trade["id"]),
            )
            conn.execute("UPDATE account SET cash = cash + ? WHERE id = 1", (gross - fee,))
        return pnl


class PaperTradingEngine:
    """Bitta `tick()` — bozorni bir marta to'liq tekshirish."""

    def __init__(self, db: Database, market: MarketData, settings: Settings) -> None:
        self.db = db
        self.market = market
        self.settings = settings
        self.broker = PaperBroker(db, settings)
        self.log = get_logger()

    # --- Hodisalar ---
    def record(self, level: str, message: str) -> None:
        """Hodisani log fayliga va (iloji bo'lsa) bazaga yozadi."""
        getattr(self.log, level.lower())(message)
        try:
            self.db.add_event(level, message)
        except sqlite3.Error:
            self.log.exception("Hodisa bazaga yozilmadi")

    # --- Asosiy qadam ---
    def tick(self) -> bool:
        """Xato bo'lsa dastur qulamaydi: xavfsiz holatga o'tadi va False qaytaradi."""
        try:
            self._tick()
        except MarketDataError as exc:
            self._enter_safe_mode(str(exc))
            return False
        except Exception as exc:  # noqa: BLE001 - bot hech qanday holatda to'xtab qolmasligi kerak
            self.log.exception("Kutilmagan xato")
            self._enter_safe_mode(f"Kutilmagan xato: {type(exc).__name__}: {exc}")
            return False
        return True

    def _tick(self) -> None:
        now = self.market.server_time()
        # 1. Ma'lumot. Bitta coindagi nosozlik qolganlarini to'xtatmaydi
        markets, errors = {}, []
        for symbol in ASSETS:
            try:
                markets[symbol] = self._load(symbol, now)
                self._set_error(symbol, "")
            except MarketDataError as exc:
                errors.append(str(exc))
                self._set_error(symbol, str(exc))
        if not markets:
            raise MarketDataError(errors[0])

        # 2. Himoya: avval barcha pozitsiyalarning SL/TP si
        for symbol, (history, price) in markets.items():
            trade = self.db.open_trade(symbol)
            if trade:
                self._check_protection(trade, history, price, now)
        # 3. Signallar: avval SELL (naqd bo'shaydi), keyin BUY
        rows = [(symbol, row) for symbol in markets for row in self._new_signals(symbol)]
        rows.sort(key=lambda item: (item[1]["signal"] == BUY, item[1]["open_time"]))
        for symbol, row in rows:
            self._process_signal(symbol, row, markets[symbol][1], now)

        self._snapshot_equity(now)
        self._leave_safe_mode()
        self.db.set_state("heartbeat", str(now_ms()))

    def _load(self, symbol: str, now: int) -> tuple[list, float]:
        """(oxirgi tekshiruvdan beri o'tgan shamlar, joriy narx)"""
        added = self.market.sync_candles(symbol, now, self.settings.history_days)
        trade, history = self.db.open_trade(symbol), []
        if trade and now >= trade["checked_until"] + MINUTE_MS:
            history = self.market.candles_since(symbol, trade["checked_until"], now)
        price = self.market.current_price(symbol)
        if added > 1:
            self.record("INFO", f"{coin(symbol)}: {added} ta 1H sham yuklandi")
        self.db.set_state(f"price:{symbol}", repr(float(price)))
        self.db.set_state("price_time", str(now_ms()))
        return history, price

    def _set_error(self, symbol: str, message: str) -> None:
        key = f"error:{symbol}"
        if (self.db.get_state(key) or "") == message:
            return
        self.db.set_state(key, message)
        if message:
            self.record("ERROR", f"{coin(symbol)} vaqtincha o'tkazib yuborildi: {message}")
        else:
            self.record("INFO", f"{coin(symbol)}: ma'lumot tiklandi")

    # --- Stop-Loss / Take-Profit ---
    def _check_protection(self, trade: dict, history: list, price: float, now: int) -> None:
        """Oxirgi tekshiruvdan beri o'tgan har bir sham, so'ng joriy narx tekshiriladi."""
        stop, take = trade["stop_price"], trade["take_price"]
        for i, candle in enumerate(history):
            hit = check_exit(candle.open, candle.high, candle.low, stop, take)
            if hit:
                closed_by = history[i + 1].open_time if i + 1 < len(history) else now
                self._close(trade["symbol"], hit[1], hit[0], min(closed_by, now))
                return
        hit = check_exit(price, price, price, stop, take)
        if hit:
            self._close(trade["symbol"], hit[1], hit[0], now)
        elif history:
            self.db.set_checked_until(trade["id"], history[-1].open_time + MINUTE_MS)

    def _close(self, symbol: str, price: float, reason: str, ts: int) -> None:
        pnl = self.broker.close_long(symbol, price, reason, ts)
        if pnl is not None:
            self.record("INFO", f"{coin(symbol)} virtual SELL ({EXIT_LABELS[reason]}): P/L {pnl:+,.2f} USD")
            self._snapshot_equity(ts, force=True)

    # --- Signallar ---
    def _new_signals(self, symbol: str) -> list[dict]:
        """Hali ko'rilmagan yopilgan shamlar signallari."""
        last = self.db.last_signal(symbol)
        _, latest = self.db.candle_range(symbol)
        if last and last["candle_time"] >= latest:
            return []
        missed = (latest - last["candle_time"]) // HOUR_MS if last else 1
        signals = generate_signals(self.db.load_candles(symbol, limit=SIGNAL_LOOKBACK + missed))
        # Birinchi ishga tushishda faqat eng oxirgi sham olinadi
        fresh = signals[signals["open_time"] > last["candle_time"]] if last else signals.tail(1)
        return fresh.to_dict("records")

    def _process_signal(self, symbol: str, row: dict, price: float, now: int) -> None:
        action = self._act(symbol, row, price, now)
        values = {k: None if row[k] != row[k] else row[k] for k in ("sma20", "sma50", "rsi")}
        self.db.save_signal({
            "symbol": symbol, "candle_time": row["open_time"], "signal": row["signal"],
            "reason": row["reason"], "close": row["close"], "action": action, **values,
        })
        if row["signal"] != WAIT:
            self.record("INFO", f"{coin(symbol)} {row['signal']} signali: {row['reason']}. Natija: {action}")

    def _act(self, symbol: str, row: dict, price: float, now: int) -> str:
        closed_at = row["open_time"] + HOUR_MS
        trade = self.db.open_trade(symbol)
        if trade and closed_at > trade["entry_time"] and should_sell(trade["strategy"], trade["entry_time"], row):
            self._close(symbol, price, SIGNAL_EXIT, now)
            return "Virtual SELL bajarildi"
        if row["signal"] == BUY:
            if symbol in INVESTMENTS:
                return "Investitsiya: avtomatik sotib olinmaydi"
            if now - closed_at > SIGNAL_MAX_AGE_MS:
                return "Signal eskirgan: savdo ochilmadi"
            return self._buy(symbol, price, row["open_time"], now, row.get("strategy", TREND))
        return "Kutish" if row["signal"] == WAIT else "Bu signal yopadigan pozitsiya yo'q"

    def _buy(self, symbol: str, price: float, signal_candle: int, now: int, strategy: str) -> str:
        plan, message = self.broker.open_long(symbol, price, signal_candle, now, strategy)
        if plan:
            self.record(
                "INFO",
                f"{coin(symbol)} virtual BUY ({STRATEGY_LABELS[strategy]}): {plan.quantity:g} dona, "
                f"{plan.total_cost:,.2f} USD, narx {plan.fill_price:.6g}, SL {plan.stop_price:.6g}, "
                f"TP {plan.take_price:.6g}, xavf {plan.risk_amount:,.2f} USD",
            )
            self._snapshot_equity(now, force=True)
        return message

    def manual_buy(self, symbol: str) -> str:
        """Foydalanuvchi buyrug'i bilan demo xarid. Kripto DIP, investitsiya HOLD qoidasi bilan yopiladi."""
        try:
            now = self.market.server_time()
            _, price = self._load(symbol, now)
        except MarketDataError as exc:
            return f"Narx olinmadi, xarid qilinmadi: {exc}"
        _, latest = self.db.candle_range(symbol)
        return self._buy(symbol, price, latest, now, HOLD if symbol in INVESTMENTS else DIP)

    # --- Hisobot va holat ---
    def _snapshot_equity(self, now: int, force: bool = False) -> None:
        if force or now - self.db.last_equity_time() >= EQUITY_INTERVAL_MS:
            self.db.save_equity(now, self.broker.equity(), self.db.account()["cash"])

    def _enter_safe_mode(self, message: str) -> None:
        """Yangi qaror qabul qilinmaydi; pozitsiya va balans bazada o'zgarishsiz qoladi."""
        try:
            already = self.db.get_state("safe_mode") == "1"
            self.db.set_state("safe_mode", "1")
            self.db.set_state("safe_mode_reason", message)
            self.db.set_state("heartbeat", str(now_ms()))
        except sqlite3.Error:
            self.log.exception("Holatni bazaga yozib bo'lmadi")
            already = False
        if already:
            self.log.warning("Xavfsiz holat davom etmoqda: %s", message)
        else:
            self.record("ERROR", f"Xavfsiz holatga o'tildi. {message}")

    def _leave_safe_mode(self) -> None:
        if self.db.get_state("safe_mode") == "1":
            self.db.set_state("safe_mode", "0")
            self.record("INFO", "Aloqa tiklandi: bot odatdagi rejimga qaytdi")
