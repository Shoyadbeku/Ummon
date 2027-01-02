"""Tarixiy sinov: strategiya, risk va xarajat qoidalari demo savdodagi bilan bir xil.

    python backtest.py --days 1825

Signal sham yopilganda hisoblanadi, buyurtma KEYINGI shamning ochilish narxida
ijro etiladi. Kelajakdagi ma'lumotdan foydalanilmaydi.
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from config import HOUR_MS, INITIAL_BALANCE, SYMBOLS, TREND, ConfigError, Settings, coin, load_settings
from database import Database, now_ms
from logger import setup_logging
from market_data import DAY_MS, MarketData, MarketDataError
from paper_trading import EXIT_LABELS, SIGNAL_EXIT, STRATEGY_LABELS
from risk_manager import check_exit, plan_entry, sell_fill
from strategy import BUY, generate_signals, should_sell

MIN_TRADES = 100
DISCLAIMER = "O'tmishdagi natija kelajakdagi foydaga kafolat bermaydi."


def run_backtest(
    candles: dict[str, pd.DataFrame], settings: Settings
) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    """Umumiy balansli portfel sinovi. (hisobot, savdolar, equity) qaytaradi."""
    candles = {symbol: df for symbol, df in candles.items() if len(df) >= 2}
    if not candles:
        raise ValueError("Backtest uchun shamlar yetarli emas")
    timeline: dict[int, list] = {}
    for symbol, df in candles.items():
        for bar in generate_signals(df).itertuples(index=False):
            timeline.setdefault(bar.open_time, []).append((symbol, bar))

    cash = INITIAL_BALANCE
    positions: dict[str, dict] = {}
    pending: dict[str, dict] = {}
    last_price: dict[str, float] = {}
    trades: list[dict] = []
    curve: list[tuple[int, float]] = []
    hours_in_market = ambiguous = skipped = 0

    def equity() -> float:
        return cash + sum(p["plan"].quantity * last_price[s] for s, p in positions.items())

    def close(symbol: str, price: float, reason: str, ts: int) -> None:
        nonlocal cash
        position = positions.pop(symbol)
        plan = position["plan"]
        fill = sell_fill(price, settings)
        gross = plan.quantity * fill
        fee = gross * settings.fee_rate
        cash += gross - fee
        trades.append({
            "symbol": symbol, "strategy": position["strategy"], "entry_time": position["time"], "exit_time": ts,
            "entry_price": plan.fill_price, "exit_price": fill, "quantity": plan.quantity,
            "fees": plan.fee + fee, "pnl": gross - fee - plan.total_cost, "reason": reason,
        })

    for ts in sorted(timeline):
        bars = timeline[ts]
        last_price.update((symbol, bar.open) for symbol, bar in bars)
        # 1. Oldingi sham signallari shu shamning ochilishida: avval SELL, keyin BUY
        for symbol, bar in bars:
            held = positions.get(symbol)
            if held and symbol in pending and should_sell(held["strategy"], held["time"], pending[symbol]):
                close(symbol, bar.open, SIGNAL_EXIT, ts)
        for symbol, bar in bars:
            signal = pending.get(symbol)
            if (signal and signal["signal"] == BUY and signal["open_time"] == ts - HOUR_MS
                    and symbol not in positions):
                strategy = signal.get("strategy", TREND)
                plan = plan_entry(bar.open, equity(), cash, SYMBOLS[symbol], settings, strategy)
                if plan:
                    cash -= plan.total_cost
                    positions[symbol] = {"plan": plan, "time": ts, "strategy": strategy}
                else:
                    skipped += 1
        hours_in_market += bool(positions)
        # 2. Sham ichida Stop-Loss / Take-Profit
        for symbol, bar in bars:
            if symbol in positions:
                plan = positions[symbol]["plan"]
                hit = check_exit(bar.open, bar.high, bar.low, plan.stop_price, plan.take_price)
                if hit:
                    ambiguous += bar.low <= plan.stop_price and bar.high >= plan.take_price
                    close(symbol, hit[1], hit[0], ts + HOUR_MS)
        # 3. Shamlar yopildi: kapital va keyingi sham uchun signallar
        for symbol, bar in bars:
            last_price[symbol] = bar.close
            pending[symbol] = bar._asdict()
        curve.append((ts + HOUR_MS, equity()))

    for symbol in list(positions):
        close(symbol, last_price[symbol], "END_OF_TEST", ts + HOUR_MS)
    curve[-1] = (curve[-1][0], cash)

    trades_df = pd.DataFrame(trades, columns=[
        "symbol", "strategy", "entry_time", "exit_time", "entry_price", "exit_price", "quantity", "fees", "pnl", "reason"])
    equity_df = pd.DataFrame(curve, columns=["ts", "equity"])
    report = trade_statistics(trades_df["pnl"])
    times = [(int(df["open_time"].iloc[0]), int(df["open_time"].iloc[-1])) for df in candles.values()]
    btc = candles.get("BTCUSDT")
    report.update({
        "start": min(t[0] for t in times), "end": max(t[1] for t in times) + HOUR_MS,
        "symbols": list(candles),
        "candles": sum(map(len, candles.values())),
        "missing_candles": sum((b - a) // HOUR_MS + 1 - len(df) for (a, b), df in zip(times, candles.values())),
        "initial_balance": INITIAL_BALANCE, "final_balance": cash,
        "return_pct": (cash / INITIAL_BALANCE - 1) * 100,
        "buy_hold_pct": None if btc is None else float((btc["close"].iloc[-1] / btc["open"].iloc[0] - 1) * 100),
        "max_drawdown_pct": max_drawdown(equity_df["equity"]),
        "fees": float(trades_df["fees"].sum()),
        "exposure_pct": hours_in_market / len(timeline) * 100,
        "ambiguous_exits": int(ambiguous), "skipped_entries": skipped,
        "fee_rate": settings.fee_rate, "slippage_rate": settings.slippage_rate,
        "by_reason": {k: int(v) for k, v in trades_df["reason"].value_counts().items()},
        "by_year": _grouped(
            trades_df, pd.to_datetime(trades_df["exit_time"], unit="ms", utc=True).dt.year, "year"),
        "by_strategy": _grouped(trades_df, trades_df["strategy"], "strategy"),
        "by_symbol": _grouped(trades_df, trades_df["symbol"], "symbol"),
        "verdict": verdict(len(trades_df), cash - INITIAL_BALANCE),
    })
    return report, trades_df, equity_df


def trade_statistics(pnl: pd.Series) -> dict:
    """Foydali/zararli savdolar statistikasi (panel ham shundan foydalanadi)."""
    pnl = pnl.astype(float)
    wins, losses = pnl[pnl > 0], pnl[pnl <= 0]
    gross_loss = -losses.sum()
    return {
        "trades": len(pnl), "wins": len(wins), "losses": len(losses),
        "win_rate": len(wins) / len(pnl) * 100 if len(pnl) else None,
        "avg_win": float(wins.mean()) if len(wins) else None,
        "avg_loss": float(losses.mean()) if len(losses) else None,
        "best": float(wins.max()) if len(wins) else None,
        "worst": float(pnl.min()) if len(losses) else None,
        "profit_factor": float(wins.sum() / gross_loss) if gross_loss > 0 else None,
    }


def max_drawdown(equity: pd.Series) -> float:
    """Eng yuqori nuqtadan eng katta pasayish, foizda (musbat son)."""
    if equity.empty:
        return 0.0
    values = equity.to_numpy(dtype=float)
    return float((1 - values / np.maximum.accumulate(values)).max() * 100)


def _grouped(trades: pd.DataFrame, by: pd.Series, name: str) -> list[dict]:
    """Yil yoki coin bo'yicha savdolar soni, win rate va P/L."""
    return [
        {name: key if isinstance(key, str) else int(key), "trades": len(pnl),
         "win_rate": float((pnl > 0).mean() * 100), "pnl": float(pnl.sum())}
        for key, pnl in trades["pnl"].astype(float).groupby(by)
    ]


def verdict(trades: int, profit: float) -> str:
    if trades < MIN_TRADES:
        return f"Savdolar soni {trades} ta: xulosa uchun yetarli emas (kamida {MIN_TRADES} ta kerak). {DISCLAIMER}"
    if profit <= 0:
        return f"Sinov davrida strategiya zarar ko'rdi. {DISCLAIMER}"
    return f"Sinov davri musbat yakunlandi, lekin bu strategiya foydali degani emas. {DISCLAIMER}"


def format_report(r: dict) -> str:
    def date(ms: int) -> str:
        return pd.Timestamp(ms, unit="ms").strftime("%Y-%m-%d")

    def show(value, pattern: str) -> str:
        return "-" if value is None else pattern.format(value)

    lines = [
        "", "=== BACKTEST HISOBOTI: 1H (virtual) ===",
        f"Davr:                    {date(r['start'])} - {date(r['end'])}",
        f"Coinlar:                 {', '.join(map(coin, r['symbols']))}",
        f"Shamlar:                 {r['candles']:,} (yetishmayotgani: {r['missing_candles']})",
        f"Komissiya / slippage:    {r['fee_rate']:.3%} / {r['slippage_rate']:.3%} (har ijroda)",
        f"Yakuniy balans:          ${r['final_balance']:,.2f} (boshlang'ich ${r['initial_balance']:,.0f})",
        f"Natija:                  {r['return_pct']:+.2f}%",
        f"Shunchaki BTC ushlash:   {show(r['buy_hold_pct'], '{:+.2f}%')}",
        f"Maksimal pasayish:       {r['max_drawdown_pct']:.2f}%",
        f"Savdolar:                {r['trades']} (foydali {r['wins']}, zararli {r['losses']})",
        f"Win Rate:                {show(r['win_rate'], '{:.1f}%')}",
        f"O'rtacha foyda / zarar:  {show(r['avg_win'], '{:+,.2f}')} / {show(r['avg_loss'], '{:+,.2f}')} USD",
        f"Eng yaxshi / yomon:      {show(r['best'], '{:+,.2f}')} / {show(r['worst'], '{:+,.2f}')} USD",
        f"Profit Factor:           {show(r['profit_factor'], '{:.2f}')}",
        f"Jami komissiya:          ${r['fees']:,.2f}",
        f"Bozorda bo'lgan vaqt:    {r['exposure_pct']:.1f}%",
        f"SL va TP bir shamda:     {r['ambiguous_exits']} (SL birinchi deb olingan)",
        f"Balans yetmay o'tkazilgan: {r['skipped_entries']} ta BUY",
        "Yopilish sabablari:      " + ", ".join(f"{EXIT_LABELS[k]}: {v}" for k, v in r["by_reason"].items()),
        "", "Yil    Savdo  Win Rate        P/L",
        *(f"{y['year']}  {y['trades']:>5}  {y['win_rate']:>7.1f}%  {y['pnl']:>+10,.2f}" for y in r["by_year"]),
        "", "Strategiya        Savdo  Win Rate        P/L",
        *(f"{STRATEGY_LABELS[c['strategy']]:16} {c['trades']:>6}  {c['win_rate']:>7.1f}%  {c['pnl']:>+10,.2f}"
          for c in r["by_strategy"]),
        "", "Coin   Savdo  Win Rate        P/L",
        *(f"{coin(c['symbol']):5} {c['trades']:>5}  {c['win_rate']:>7.1f}%  {c['pnl']:>+10,.2f}" for c in r["by_symbol"]),
        "", "XULOSA: " + r["verdict"], "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Strategiyani tarixiy ma'lumotda sinash")
    parser.add_argument("--days", type=int, default=1095, help="sinov davri, kun (standart: 1095)")
    args = parser.parse_args(argv)
    if not 10 <= args.days <= 4000:
        parser.error("--days 10 va 4000 oralig'ida bo'lishi kerak")
    try:
        settings = load_settings()
        log = setup_logging(settings.log_dir, "backtest.log")
        db = Database(settings.db_path)
    except (ConfigError, OSError, sqlite3.Error) as exc:
        print(f"Ishga tushmadi: {exc}", file=sys.stderr)
        return 1

    def load(symbol: str) -> pd.DataFrame:
        try:
            market = MarketData(db)  # har bir oqim o'z sessiyasi bilan ishlaydi
            market.sync_candles(symbol, market.server_time(), args.days)
        except MarketDataError as exc:
            log.warning("%s: %s. Bazadagi mavjud ma'lumot bilan davom etiladi.", coin(symbol), exc)
        return db.load_candles(symbol, since=now_ms() - args.days * DAY_MS)

    log.info("Tarix tekshirilmoqda (%s kun, %s ta coin)...", args.days, len(SYMBOLS))
    with ThreadPoolExecutor(max_workers=5) as pool:
        candles = dict(zip(SYMBOLS, pool.map(load, SYMBOLS)))
    if max(map(len, candles.values())) < 100:
        log.error("Backtest uchun tarixiy ma'lumot yetarli emas")
        return 1

    report, trades, equity = run_backtest(candles, settings)
    trades.to_csv(settings.data_dir / "backtest_trades.csv", index=False)
    # Panel grafigi uchun kunlik nuqtalar yetarli; drawdown to'liq qatordan hisoblangan
    daily = equity.iloc[::24]
    if daily.index[-1] != equity.index[-1]:
        daily = pd.concat([daily, equity.tail(1)])
    db.save_backtest(report | {"equity": daily.values.tolist()})
    print(format_report(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
