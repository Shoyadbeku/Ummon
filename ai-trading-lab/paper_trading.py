"""Demo savdo mexanizmi: virtual broker va har tekshiruvda ishlaydigan dvigatel.

Barcha "ijro"lar SQLite bazasidagi yozuvlardan iborat. Bu modulda tarmoqqa
buyurtma yuboradigan kod yo'q.
"""

from __future__ import annotations

import sqlite3

from config import HOUR_MS, MINUTE_MS, SIGNAL_MAX_AGE_MS, Settings
from database import Database, now_ms
from logger import get_logger
from market_data import MarketData, MarketDataError
from risk_manager import EntryPlan, check_exit, plan_entry, sell_fill
from strategy import BUY, SELL, WAIT, generate_signals

SIGNAL_EXIT = "SELL_SIGNAL"
EQUITY_INTERVAL_MS = 5 * MINUTE_MS
# RSI (Wilder) boshlang'ich nuqtaga bog'liq; shuncha sham bilan bu ta'sir yo'qoladi
SIGNAL_LOOKBACK = 500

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

    def equity(self, price: float) -> float:
        trade = self.db.open_trade()
        return self.db.account()["cash"] + (trade["quantity"] * price if trade else 0.0)

    def open_long(self, price: float, signal_candle: int, ts: int) -> tuple[EntryPlan | None, str]:
        """Virtual BUY. (reja, natija matni) qaytaradi; rad etilsa reja None."""
        # Barcha tekshiruvlar yozish qulfi ostida: ular va yozuv orasida holat o'zgara olmaydi
        with self.db.transaction() as conn:
            stop = conn.execute("SELECT value FROM state WHERE key = 'emergency_stop'").fetchone()
            if stop and stop["value"] == "1":
                return None, "Emergency Stop yoqilgan: savdo ochilmadi"
            if conn.execute("SELECT 1 FROM trades WHERE status = 'OPEN'").fetchone():
                return None, "Ochiq pozitsiya bor: takroriy savdo ochilmadi"
            if conn.execute("SELECT 1 FROM trades WHERE signal_candle = ?", (signal_candle,)).fetchone():
                return None, "Bu signal bo'yicha savdo allaqachon bo'lgan"
            cash = conn.execute("SELECT cash FROM account WHERE id = 1").fetchone()["cash"]
            plan = plan_entry(price, equity=cash, cash=cash, settings=self.settings)
            if plan is None:
                return None, "Virtual balans savdo uchun yetarli emas"
            conn.execute("UPDATE account SET cash = cash - ? WHERE id = 1", (plan.total_cost,))
            conn.execute(
                "INSERT INTO trades (status, signal_candle, quantity, entry_time, entry_price, entry_fee,"
                " stop_price, take_price, risk_amount, checked_until)"
                " VALUES ('OPEN', ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (signal_candle, plan.quantity, ts, plan.fill_price, plan.fee,
                 plan.stop_price, plan.take_price, plan.risk_amount, ts),
            )
        return plan, "Virtual BUY bajarildi"

    def close_long(self, price: float, reason: str, ts: int) -> float | None:
        """Virtual SELL. Sof foyda/zararni qaytaradi; ochiq pozitsiya bo'lmasa None."""
        with self.db.transaction() as conn:
            trade = conn.execute("SELECT * FROM trades WHERE status = 'OPEN'").fetchone()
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
        # Avval barcha ma'lumot olinadi, keyin qaror qabul qilinadi
        now = self.market.server_time()
        added = self.market.sync_candles(now, self.settings.history_days)
        trade = self.db.open_trade()
        history = []
        if trade and now >= trade["checked_until"] + MINUTE_MS:
            history = self.market.candles_since(trade["checked_until"], now)
        price = self.market.current_price()

        if added > 1:
            self.record("INFO", f"{added} ta 1H sham yuklandi")
        self.db.set_state("price", repr(price))
        self.db.set_state("price_time", str(now_ms()))

        if trade:
            self._check_protection(trade, history, price, now)
        self._process_signals(price, now)
        self._snapshot_equity(price, now)
        self._leave_safe_mode()
        self.db.set_state("heartbeat", str(now_ms()))

    # --- Stop-Loss / Take-Profit ---
    def _check_protection(self, trade: dict, history: list, price: float, now: int) -> None:
        """Oxirgi tekshiruvdan beri o'tgan har bir sham, so'ng joriy narx tekshiriladi."""
        stop, take = trade["stop_price"], trade["take_price"]
        for i, candle in enumerate(history):
            hit = check_exit(candle.open, candle.high, candle.low, stop, take)
            if hit:
                closed_by = history[i + 1].open_time if i + 1 < len(history) else now
                self._close(hit[1], hit[0], min(closed_by, now))
                return
        hit = check_exit(price, price, price, stop, take)
        if hit:
            self._close(hit[1], hit[0], now)
        elif history:
            self.db.set_checked_until(trade["id"], history[-1].open_time + MINUTE_MS)

    def _close(self, price: float, reason: str, ts: int) -> None:
        pnl = self.broker.close_long(price, reason, ts)
        if pnl is not None:
            self.record("INFO", f"Virtual SELL ({EXIT_LABELS[reason]}): P/L {pnl:+,.2f} USD")
            self._snapshot_equity(self._last_price(price), ts, force=True)

    def _last_price(self, default: float) -> float:
        return float(self.db.get_state("price") or default)

    # --- Signallar ---
    def _process_signals(self, price: float, now: int) -> None:
        """Hali ko'rilmagan har bir yopilgan shamni tartib bilan qayta ishlaydi."""
        last = self.db.last_signal()
        _, latest = self.db.candle_range()
        if last and last["candle_time"] >= latest:
            return
        missed = (latest - last["candle_time"]) // HOUR_MS if last else 1
        signals = generate_signals(self.db.load_candles(limit=SIGNAL_LOOKBACK + missed))
        # Birinchi ishga tushishda faqat eng oxirgi sham olinadi
        fresh = signals[signals["open_time"] > last["candle_time"]] if last else signals.tail(1)
        for row in fresh.to_dict("records"):
            action = self._act(row, price, now)
            values = {k: None if row[k] != row[k] else row[k] for k in ("sma20", "sma50", "rsi")}
            self.db.save_signal({
                "candle_time": row["open_time"], "signal": row["signal"], "reason": row["reason"],
                "close": row["close"], "action": action, **values,
            })
            if row["signal"] != WAIT:
                self.record("INFO", f"{row['signal']} signali: {row['reason']}. Natija: {action}")

    def _act(self, row: dict, price: float, now: int) -> str:
        closed_at = row["open_time"] + HOUR_MS
        if row["signal"] == BUY:
            if now - closed_at > SIGNAL_MAX_AGE_MS:
                return "Signal eskirgan: savdo ochilmadi"
            plan, message = self.broker.open_long(price, row["open_time"], now)
            if plan:
                self.record(
                    "INFO",
                    f"Virtual BUY: {plan.quantity:.5f} BTC, narx {plan.fill_price:,.2f}, "
                    f"SL {plan.stop_price:,.2f}, TP {plan.take_price:,.2f}, xavf {plan.risk_amount:,.2f} USD",
                )
                self._snapshot_equity(price, now, force=True)
            return message
        if row["signal"] == SELL:
            trade = self.db.open_trade()
            if trade is None:
                return "Ochiq pozitsiya yo'q: hech narsa sotilmadi"
            if closed_at <= trade["entry_time"]:
                return "Signal pozitsiyadan oldingi: e'tiborga olinmadi"
            self._close(price, SIGNAL_EXIT, now)
            return "Virtual SELL bajarildi"
        return "Kutish"

    # --- Hisobot va holat ---
    def _snapshot_equity(self, price: float, now: int, force: bool = False) -> None:
        if force or now - self.db.last_equity_time() >= EQUITY_INTERVAL_MS:
            self.db.save_equity(now, self.broker.equity(price), self.db.account()["cash"], price)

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
