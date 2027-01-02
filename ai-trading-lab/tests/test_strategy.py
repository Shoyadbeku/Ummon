import numpy as np
import pandas as pd

import strategy
from config import DIP, HOUR_MS, TREND
from conftest import frame, wave
from strategy import BUY, SELL, WAIT, generate_signals, should_sell


def patched(monkeypatch, sma20, sma50, rsi):
    """Indikatorlarni qo'lda berib, faqat qoidani tekshirish."""
    def fake(candles):
        df = candles.copy()
        df["sma20"], df["sma50"], df["rsi"] = (pd.Series(v, dtype=float) for v in (sma20, sma50, rsi))
        return df
    monkeypatch.setattr(strategy, "add_indicators", fake)
    return generate_signals(frame([100] * len(sma20)))


def last_signal(monkeypatch, before, after, rsi):
    n = 60
    return patched(monkeypatch, [before] * (n - 1) + [after], [100] * n, [rsi] * n)["signal"].iloc[-1]


def test_buy_rules(monkeypatch):
    assert last_signal(monkeypatch, 99, 101, 60) == BUY
    assert last_signal(monkeypatch, 99, 101, 50) == BUY
    assert last_signal(monkeypatch, 99, 101, 70) == BUY
    assert last_signal(monkeypatch, 99, 101, 49.9) == WAIT
    assert last_signal(monkeypatch, 99, 101, 70.1) == WAIT


def test_sell_rules(monkeypatch):
    assert last_signal(monkeypatch, 101, 99, 40) == SELL
    assert last_signal(monkeypatch, 101, 99, 29.9) == WAIT
    assert last_signal(monkeypatch, 101, 99, 50.1) == WAIT


def test_no_cross_no_signal(monkeypatch):
    assert last_signal(monkeypatch, 101, 102, 60) == WAIT


def test_touch_is_not_a_cross(monkeypatch):
    n = 60
    touch = patched(monkeypatch, [101] * (n - 2) + [100, 101], [100] * n, [60] * n)
    assert (touch["signal"] == WAIT).all()
    through = patched(monkeypatch, [99] * (n - 2) + [100, 101], [100] * n, [60] * n)
    assert through["signal"].iloc[-1] == BUY


def test_signals_alternate_sides_and_exist():
    signals = generate_signals(wave(3000))
    assert {BUY, SELL} <= set(signals["signal"])
    buys = signals[(signals["signal"] == BUY) & (signals["strategy"] == TREND)]
    assert (buys["sma20"] > buys["sma50"]).all() and buys["rsi"].between(50, 70).all()


def test_no_lookahead():
    data = wave(800)
    full = generate_signals(data)["signal"]
    for cut in (200, 431, 650):
        part = generate_signals(data.iloc[:cut])["signal"]
        assert part.tolist() == full.iloc[:cut].tolist()


def test_gap_blocks_signal():
    data = wave(3000)
    position = np.flatnonzero(generate_signals(data)["signal"] == BUY)[0]
    broken = data.drop(index=position - 10).reset_index(drop=True)
    row = generate_signals(broken).iloc[position - 1]
    assert row["signal"] == WAIT and "uzilish" in row["reason"]


def test_not_enough_data():
    assert (generate_signals(frame(range(100, 130)))["signal"] == WAIT).all()


def test_dip_entry_and_exit_rules():
    data = generate_signals(frame([100] * 80 + [91]))
    assert (data["signal"].iloc[-1], data["strategy"].iloc[-1]) == (BUY, DIP)
    assert generate_signals(frame([100] * 80 + [93]))["signal"].iloc[-1] == WAIT
    row = {"open_time": 0, "rsi": 40, "signal": SELL}
    assert should_sell(TREND, 0, row) and not should_sell(DIP, 0, row)
    assert should_sell(DIP, 0, row | {"rsi": 56})
    assert should_sell(DIP, 0, row | {"open_time": 239 * HOUR_MS})


def test_disabled_trend_opens_nothing(monkeypatch):
    monkeypatch.setattr(strategy, "ENTRY_STRATEGIES", (DIP,))
    assert last_signal(monkeypatch, 99, 101, 60) == WAIT
    assert last_signal(monkeypatch, 101, 99, 40) == SELL
