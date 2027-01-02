import pandas as pd
import pytest

import backtest
from backtest import max_drawdown, run_backtest, trade_statistics
from config import INITIAL_BALANCE, Settings
from conftest import frame, wave
from strategy import BUY, SELL, WAIT


def fixed_signals(monkeypatch, mapping):
    def fake(candles):
        df = candles.copy()
        df["signal"] = [mapping.get(i, WAIT) for i in range(len(df))]
        return df
    monkeypatch.setattr(backtest, "generate_signals", fake)


def test_max_drawdown():
    assert max_drawdown(pd.Series([100, 120, 90, 130, 117])) == pytest.approx(25)
    assert max_drawdown(pd.Series([1, 2, 3])) == 0
    assert max_drawdown(pd.Series(dtype=float)) == 0


def test_statistics():
    stats = trade_statistics(pd.Series([10, -5, 20, -5]))
    assert (stats["win_rate"], stats["best"], stats["worst"], stats["profit_factor"]) == (50, 20, -5, 3)
    assert trade_statistics(pd.Series(dtype=float))["win_rate"] is None


def test_entry_is_next_open(monkeypatch):
    fixed_signals(monkeypatch, {1: BUY, 3: SELL})
    data = frame([100, 100, 101, 101, 101, 101])
    _, trades, _ = run_backtest({"BTCUSDT": data}, Settings(fee_rate=0, slippage_rate=0))
    trade = trades.iloc[0]
    assert trade["entry_time"] == data["open_time"][2] and trade["entry_price"] == data["open"][2]
    assert trade["exit_time"] == data["open_time"][4] and trade["reason"] == "SELL_SIGNAL"


def test_stop_loss_is_one_percent(monkeypatch):
    fixed_signals(monkeypatch, {0: BUY})
    report, trades, _ = run_backtest({"BTCUSDT": frame([100, 100, 97, 97])}, Settings())
    # Sham SL dan o'tib ketdi, lekin SL dan yuqorida ochilgan: aynan SL narxida yopiladi
    assert trades["reason"].tolist() == ["STOP_LOSS"]
    assert trades["pnl"][0] == pytest.approx(-INITIAL_BALANCE * 0.01, rel=0.001)
    assert report["final_balance"] == pytest.approx(INITIAL_BALANCE + trades["pnl"].sum())


def test_costs_reduce_result():
    data = wave(4000)
    free, _, _ = run_backtest({"BTCUSDT": data}, Settings(fee_rate=0, slippage_rate=0))
    paid, trades, curve = run_backtest({"BTCUSDT": data}, Settings())
    assert paid["trades"] > 5 and paid["final_balance"] < free["final_balance"]
    assert paid["final_balance"] == pytest.approx(INITIAL_BALANCE + trades["pnl"].sum())
    assert curve["equity"].iloc[-1] == pytest.approx(paid["final_balance"])
    assert paid["wins"] + paid["losses"] == paid["trades"] == sum(y["trades"] for y in paid["by_year"])


def test_no_trades_report_is_printable():
    report, trades, _ = run_backtest({"BTCUSDT": frame([100] * 200)}, Settings())
    assert trades.empty and "yetarli emas" in report["verdict"]
    assert "Win Rate" in backtest.format_report(report)


def test_profit_is_never_called_proof():
    assert "foydali degani emas" in backtest.verdict(500, 1000)


def test_portfolio_shares_one_balance(monkeypatch):
    fixed_signals(monkeypatch, {0: BUY})
    coins = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT")
    report, trades, curve = run_backtest({c: frame([1] * 5) for c in coins}, Settings())
    spent = (trades["quantity"] * trades["entry_price"]).sum()
    assert 2 <= len(trades) < len(coins) and spent <= INITIAL_BALANCE
    assert report["skipped_entries"] == len(coins) - len(trades)
    assert report["final_balance"] == pytest.approx(INITIAL_BALANCE + trades["pnl"].sum())
    assert (curve["equity"] > 0).all() and sum(c["trades"] for c in report["by_symbol"]) == len(trades)
