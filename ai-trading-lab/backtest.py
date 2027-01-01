"""Tarixiy sinov: strategiya, risk va xarajat qoidalari demo savdodagi bilan bir xil.

    python backtest.py --days 1825

Signal sham yopilganda hisoblanadi, buyurtma KEYINGI shamning ochilish narxida
ijro etiladi. Kelajakdagi ma'lumotdan foydalanilmaydi.
"""

from __future__ import annotations

import argparse
import sqlite3
import sys

import numpy as np
import pandas as pd

from config import HOUR_MS, INITIAL_BALANCE, ConfigError, Settings, load_settings
from database import Database
from logger import setup_logging
from market_data import DAY_MS, MarketData, MarketDataError
from paper_trading import EXIT_LABELS, SIGNAL_EXIT
from risk_manager import check_exit, plan_entry, sell_fill
from strategy import BUY, SELL, generate_signals

MIN_TRADES = 100
DISCLAIMER = "O'tmishdagi natija kelajakdagi foydaga kafolat bermaydi."


def run_backtest(candles: pd.DataFrame, settings: Settings) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    """(hisobot, savdolar, equity) qaytaradi."""
    if len(candles) < 2:
        raise ValueError("Backtest uchun shamlar yetarli emas")
    data = generate_signals(candles)
    cash, position, pending = INITIAL_BALANCE, None, None
    trades: list[dict] = []
    curve: list[tuple[int, float]] = []
    bars_in_market = ambiguous = 0

    def close(price: float, reason: str, ts: int) -> None:
        nonlocal cash, position
        plan = position["plan"]
        fill = sell_fill(price, settings)
        gross = plan.quantity * fill
        fee = gross * settings.fee_rate
        cash += gross - fee
        trades.append({
            "entry_time": position["time"], "exit_time": ts,
            "entry_price": plan.fill_price, "exit_price": fill, "quantity": plan.quantity,
            "fees": plan.fee + fee, "pnl": gross - fee - plan.total_cost, "reason": reason,
        })
        position = None

    for bar in data.itertuples(index=False):
        # 1. Oldingi sham signali shu shamning ochilishida bajariladi
        if pending == BUY and position is None:
            plan = plan_entry(bar.open, cash, cash, settings)
            if plan:
                cash -= plan.total_cost
                position = {"plan": plan, "time": bar.open_time}
        elif pending == SELL and position:
            close(bar.open, SIGNAL_EXIT, bar.open_time)
        # 2. Sham ichida Stop-Loss / Take-Profit
        if position:
            bars_in_market += 1
            plan = position["plan"]
            hit = check_exit(bar.open, bar.high, bar.low, plan.stop_price, plan.take_price)
            if hit:
                ambiguous += bar.low <= plan.stop_price and bar.high >= plan.take_price
                close(hit[1], hit[0], bar.open_time + HOUR_MS)
        # 3. Sham yopildi: kapital va keyingi sham uchun signal
        curve.append((bar.open_time + HOUR_MS, cash + (position["plan"].quantity * bar.close if position else 0)))
        pending = bar.signal

    if position:
        close(bar.close, "END_OF_TEST", bar.open_time + HOUR_MS)
        curve[-1] = (curve[-1][0], cash)

    trades_df = pd.DataFrame(trades, columns=[
        "entry_time", "exit_time", "entry_price", "exit_price", "quantity", "fees", "pnl", "reason"])
    equity_df = pd.DataFrame(curve, columns=["ts", "equity"])
    report = trade_statistics(trades_df["pnl"])
    first, last = candles.iloc[0], candles.iloc[-1]
    report.update({
        "start": int(first["open_time"]), "end": int(last["open_time"]) + HOUR_MS,
        "candles": len(candles),
        "missing_candles": int((last["open_time"] - first["open_time"]) // HOUR_MS + 1 - len(candles)),
        "initial_balance": INITIAL_BALANCE, "final_balance": cash,
        "return_pct": (cash / INITIAL_BALANCE - 1) * 100,
        "buy_hold_pct": (last["close"] / first["open"] - 1) * 100,
        "max_drawdown_pct": max_drawdown(equity_df["equity"]),
        "fees": float(trades_df["fees"].sum()),
        "exposure_pct": bars_in_market / len(candles) * 100,
        "ambiguous_exits": int(ambiguous),
        "fee_rate": settings.fee_rate, "slippage_rate": settings.slippage_rate,
        "by_reason": {k: int(v) for k, v in trades_df["reason"].value_counts().items()},
        "by_year": _by_year(trades_df),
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


def _by_year(trades: pd.DataFrame) -> list[dict]:
    if trades.empty:
        return []
    years = pd.to_datetime(trades["exit_time"], unit="ms", utc=True).dt.year
    return [
        {"year": int(year), "trades": len(group), "win_rate": float((group > 0).mean() * 100),
         "pnl": float(group.sum())}
        for year, group in trades["pnl"].groupby(years)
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
        "", "=== BACKTEST HISOBOTI: BTC/USDT, 1H (virtual) ===",
        f"Davr:                    {date(r['start'])} - {date(r['end'])}",
        f"Shamlar:                 {r['candles']:,} (yetishmayotgani: {r['missing_candles']})",
        f"Komissiya / slippage:    {r['fee_rate']:.3%} / {r['slippage_rate']:.3%} (har ijroda)",
        f"Yakuniy balans:          ${r['final_balance']:,.2f} (boshlang'ich ${r['initial_balance']:,.0f})",
        f"Natija:                  {r['return_pct']:+.2f}%",
        f"Shunchaki BTC ushlash:   {r['buy_hold_pct']:+.2f}%",
        f"Maksimal pasayish:       {r['max_drawdown_pct']:.2f}%",
        f"Savdolar:                {r['trades']} (foydali {r['wins']}, zararli {r['losses']})",
        f"Win Rate:                {show(r['win_rate'], '{:.1f}%')}",
        f"O'rtacha foyda / zarar:  {show(r['avg_win'], '{:+,.2f}')} / {show(r['avg_loss'], '{:+,.2f}')} USD",
        f"Eng yaxshi / yomon:      {show(r['best'], '{:+,.2f}')} / {show(r['worst'], '{:+,.2f}')} USD",
        f"Profit Factor:           {show(r['profit_factor'], '{:.2f}')}",
        f"Jami komissiya:          ${r['fees']:,.2f}",
        f"Bozorda bo'lgan vaqt:    {r['exposure_pct']:.1f}%",
        f"SL va TP bir shamda:     {r['ambiguous_exits']} (SL birinchi deb olingan)",
        "Yopilish sabablari:      " + ", ".join(f"{EXIT_LABELS[k]}: {v}" for k, v in r["by_reason"].items()),
        "", "Yil    Savdo  Win Rate        P/L",
        *(f"{y['year']}  {y['trades']:>5}  {y['win_rate']:>7.1f}%  {y['pnl']:>+10,.2f}" for y in r["by_year"]),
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

    market = MarketData(db)
    try:
        now = market.server_time()
        log.info("Tarix tekshirilmoqda (%s kun)...", args.days)
        market.sync_candles(now, args.days)
        since = now - args.days * DAY_MS
    except MarketDataError as exc:
        log.warning("%s. Bazadagi mavjud ma'lumot bilan davom etiladi.", exc)
        _, last = db.candle_range()
        since = (last or 0) - args.days * DAY_MS
    candles = db.load_candles(since=since)
    if len(candles) < 100:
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
