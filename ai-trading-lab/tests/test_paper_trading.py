import sqlite3
import threading

import numpy as np
import pandas as pd
import pytest

import paper_trading
from config import HOUR_MS, INITIAL_BALANCE, MINUTE_MS, SYMBOLS
from conftest import T0, frame
from database import Database, InstanceLock
from market_data import Candle, MarketDataError
from paper_trading import PaperBroker, PaperTradingEngine
from strategy import BUY, SELL, WAIT

BTC, ETH = "BTCUSDT", "ETHUSDT"


class FakeMarket:
    def __init__(self, db):
        self.db, self.now, self.price = db, T0 + MINUTE_MS, 50_000.0
        self.history, self.fail, self.broken = [], None, set()

    def server_time(self):
        if self.fail:
            raise self.fail
        return self.now

    def sync_candles(self, symbol, now, days):
        if symbol in self.broken:
            raise MarketDataError("coin ishlamayapti")
        end = now // HOUR_MS * HOUR_MS
        _, last = self.db.candle_range(symbol)
        start = last + HOUR_MS if last else end - 100 * HOUR_MS
        rows = [Candle(t, 100, 100, 100, 100, 1) for t in range(start, end, HOUR_MS)]
        self.db.save_candles(symbol, rows)
        return len(rows)

    def candles_since(self, symbol, start, now):
        return [c for c in self.history if start <= c.open_time]

    def current_price(self, symbol):
        return self.price


@pytest.fixture
def lab(db, settings, monkeypatch):
    """Dvigatel + signallarni sham vaqti bo'yicha qo'lda belgilash imkoniyati."""
    signals = {}
    # Signallar faqat BTC ga tegishli bo'lishi uchun qolgan coinlar o'chiq
    monkeypatch.setattr(paper_trading, "ASSETS", {BTC: SYMBOLS[BTC]})

    def fake_signals(candles):
        df = candles.copy()
        df["signal"] = df["open_time"].map(signals).fillna(WAIT)
        df["sma20"] = df["sma50"] = df["rsi"] = 50.0
        df["reason"] = "sinov"
        return df

    monkeypatch.setattr(paper_trading, "generate_signals", fake_signals)
    market = FakeMarket(db)
    engine = PaperTradingEngine(db, market, settings)
    engine.signals = signals
    return engine


def advance(engine, **delta):
    engine.market.now += int(pd.Timedelta(**delta).total_seconds() * 1000)
    assert engine.tick()


def buy(engine):
    engine.signals[T0 - HOUR_MS] = BUY
    assert engine.tick()
    trade = engine.db.open_trade(BTC)
    assert trade
    return trade


# --- Broker ---
def test_round_trip_accounting(db, settings):
    broker = PaperBroker(db, settings)
    plan, _ = broker.open_long(BTC, 50_000, T0, T0)
    assert db.account()["cash"] == pytest.approx(INITIAL_BALANCE - plan.total_cost)
    pnl = broker.close_long(BTC, 50_000, "STOP_LOSS", T0 + 1)
    assert pnl < 0  # narx o'zgarmasa ham komissiya va sirpanish yo'qotiladi
    assert db.account()["cash"] == pytest.approx(INITIAL_BALANCE + pnl)
    assert db.closed_trades()["pnl"].sum() == pytest.approx(pnl)
    assert broker.close_long(BTC, 50_000, "STOP_LOSS", T0 + 2) is None


def test_numpy_values_are_stored_as_numbers(db, settings):
    PaperBroker(db, settings).open_long(BTC, np.float64(50_000), np.int64(T0), np.int64(T0))
    trade = db.open_trade(BTC)
    assert trade["checked_until"] == trade["signal_candle"] == T0


def test_duplicates_blocked(db, settings):
    broker = PaperBroker(db, settings)
    assert broker.open_long(BTC, 50_000, T0, T0)[0]
    assert broker.open_long(BTC, 50_000, T0 + HOUR_MS, T0)[0] is None
    broker.close_long(BTC, 50_000, "STOP_LOSS", T0 + 1)
    assert broker.open_long(BTC, 50_000, T0, T0 + 2)[0] is None
    assert broker.open_long(BTC, 50_000, T0 + HOUR_MS, T0 + 2)[0]


def test_concurrent_opens_create_one_position(db, settings):
    results = []
    threads = [
        threading.Thread(target=lambda i=i: results.append(
            PaperBroker(Database(settings.db_path), settings).open_long(BTC, 50_000, T0 + i * HOUR_MS, T0)[0]))
        for i in range(8)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(results) == 8 and sum(r is not None for r in results) == 1


# --- Dvigatel ---
def test_buy_then_take_profit(lab):
    trade = buy(lab)
    lab.market.price = trade["take_price"] + 500
    advance(lab, seconds=20)
    closed = lab.db.closed_trades().iloc[0]
    assert closed["exit_reason"] == "TAKE_PROFIT" and closed["pnl"] > 0
    assert closed["exit_price"] < trade["take_price"]


def test_stop_loss_costs_at_most_one_percent(lab):
    trade = buy(lab)
    lab.market.price = trade["stop_price"]
    advance(lab, seconds=20)
    closed = lab.db.closed_trades().iloc[0]
    assert closed["exit_reason"] == "STOP_LOSS"
    assert -INITIAL_BALANCE * 0.01001 <= closed["pnl"] < -INITIAL_BALANCE * 0.0097


def test_wick_between_checks_triggers_stop(lab):
    """Narx SL ga tegib qaytgan bo'lsa, joriy narx normal bo'lsa ham pozitsiya yopiladi."""
    trade = buy(lab)
    stop = trade["stop_price"]
    lab.market.history = [
        Candle(T0 + 2 * MINUTE_MS, 50_000, 50_001, stop - 1, 50_000, 1),
        Candle(T0 + 3 * MINUTE_MS, 50_000, trade["take_price"] + 1, 50_000, 50_000, 1)]
    advance(lab, minutes=3)
    closed = lab.db.closed_trades().iloc[0]
    assert closed["exit_reason"] == "STOP_LOSS" and closed["exit_time"] == T0 + 3 * MINUTE_MS


def test_sell_signal_closes_once(lab):
    buy(lab)
    lab.signals[T0] = SELL
    advance(lab, hours=1)
    advance(lab, seconds=20)
    assert lab.db.closed_trades()["exit_reason"].tolist() == ["SELL_SIGNAL"]


def test_sell_without_position_does_nothing(lab):
    lab.signals[T0 - HOUR_MS] = SELL
    assert lab.tick()
    assert lab.db.open_trade(BTC) is None and lab.db.account()["cash"] == INITIAL_BALANCE


def test_same_signal_processed_once(lab):
    buy(lab)
    for _ in range(3):
        advance(lab, seconds=20)
    assert len(lab.db.recent_signals()) == 1 and lab.db.closed_trades().empty


def test_old_buy_signal_is_not_opened(lab):
    lab.market.now += 30 * MINUTE_MS
    lab.signals[T0 - HOUR_MS] = BUY
    assert lab.tick()
    assert lab.db.open_trade(BTC) is None
    assert "eskirgan" in lab.db.last_signal(BTC)["action"]


def test_sell_missed_during_downtime_closes_on_return(lab):
    buy(lab)
    lab.signals[T0 + 2 * HOUR_MS] = SELL
    advance(lab, hours=8)
    assert lab.db.closed_trades()["exit_reason"].tolist() == ["SELL_SIGNAL"]


def test_emergency_stop(lab):
    lab.db.set_emergency_stop(True)
    lab.signals[T0 - HOUR_MS] = BUY
    assert lab.tick()
    assert lab.db.open_trade(BTC) is None
    lab.db.set_emergency_stop(False)
    advance(lab, seconds=20)
    assert lab.db.open_trade(BTC) is None  # o'tib ketgan signal keyin ham bajarilmaydi


def test_emergency_stop_keeps_position_protected(lab):
    trade = buy(lab)
    lab.db.set_emergency_stop(True)
    advance(lab, seconds=20)
    assert lab.db.open_trade(BTC)["id"] == trade["id"]
    lab.market.price = trade["stop_price"] - 1
    advance(lab, seconds=20)
    assert lab.db.open_trade(BTC) is None


@pytest.mark.parametrize("error", [MarketDataError("uzildi"), RuntimeError("kutilmagan")])
def test_failure_enters_safe_mode_and_recovers(lab, error):
    trade, cash = buy(lab), lab.db.account()["cash"]
    lab.market.fail = error
    lab.market.price = 1.0
    assert lab.tick() is False
    assert lab.db.get_state("safe_mode") == "1"
    assert lab.db.open_trade(BTC)["id"] == trade["id"] and lab.db.account()["cash"] == cash
    lab.market.fail, lab.market.price = None, 50_000.0
    advance(lab, seconds=20)
    assert lab.db.get_state("safe_mode") == "0"
    assert "ERROR" in set(lab.db.recent_events()["level"])


def test_state_survives_restart(lab, settings):
    trade = buy(lab)
    again = Database(settings.db_path)
    assert again.open_trade(BTC) == trade
    assert again.account() == lab.db.account() and again.account()["cash"] < INITIAL_BALANCE
    assert not again.equity_curve().empty


def test_coins_share_balance_and_fail_independently(lab, monkeypatch):
    monkeypatch.setattr(paper_trading, "ASSETS", SYMBOLS)
    lab.market.broken = {ETH}
    lab.market.price = 1.0
    lab.signals[T0 - HOUR_MS] = BUY
    assert lab.tick()
    trades = lab.db.open_trades()
    assert len(trades) >= 2 and ETH not in {t["symbol"] for t in trades}
    assert lab.db.account()["cash"] >= 0 and lab.broker.equity() < INITIAL_BALANCE
    assert lab.db.get_state(f"error:{ETH}") and lab.db.get_state("safe_mode") != "1"
    lab.market.broken = set()
    advance(lab, seconds=20)
    assert not lab.db.get_state(f"error:{ETH}")


def test_single_coin_database_is_migrated(tmp_path):
    path = tmp_path / "old.db"
    conn = sqlite3.connect(path)
    conn.executescript("""
        CREATE TABLE candles (open_time INTEGER PRIMARY KEY, open REAL, high REAL, low REAL, close REAL, volume REAL);
        CREATE TABLE trades (id INTEGER PRIMARY KEY AUTOINCREMENT, status TEXT, signal_candle INTEGER UNIQUE,
            quantity REAL, entry_time INTEGER, entry_price REAL, entry_fee REAL, stop_price REAL, take_price REAL,
            risk_amount REAL, checked_until INTEGER, exit_time INTEGER, exit_price REAL, exit_fee REAL,
            exit_reason TEXT, pnl REAL);
        CREATE UNIQUE INDEX one_open_trade ON trades(status) WHERE status = 'OPEN';
        CREATE TABLE signals (candle_time INTEGER PRIMARY KEY, signal TEXT, reason TEXT, close REAL, sma20 REAL,
            sma50 REAL, rsi REAL, action TEXT);
        CREATE TABLE equity (ts INTEGER PRIMARY KEY, equity REAL, cash REAL, price REAL);
        CREATE TABLE state (key TEXT PRIMARY KEY, value TEXT);
        INSERT INTO candles VALUES (3600000, 1, 2, 1, 2, 5);
        INSERT INTO trades VALUES (4, 'OPEN', 1, 2, 3, 4, 5, 6, 7, 8, 9, NULL, NULL, NULL, NULL, NULL);
        INSERT INTO equity VALUES (1, 49, 27, 5);
        INSERT INTO state VALUES ('emergency_stop', '1');
    """)
    conn.close()
    for _ in range(2):  # ikkinchi ochilish hech narsani o'zgartirmaydi
        migrated = Database(path)
    assert migrated.open_trade(BTC)["id"] == 4 and migrated.candle_range(BTC) == (3600000, 3600000)
    assert migrated.emergency_stop() and migrated.equity_curve()["equity"].tolist() == [49]


def test_instance_lock(tmp_path):
    first, second = InstanceLock(tmp_path / "lock"), InstanceLock(tmp_path / "lock")
    assert first.acquire() and not second.acquire()
    first.release()
    assert second.acquire()
    second.release()


def test_manual_buy_uses_wide_levels_and_same_risk(lab):
    assert "bajarildi" in lab.manual_buy(BTC)
    trade = lab.db.open_trade(BTC)
    assert trade["strategy"] == "DIP" and trade["stop_price"] == pytest.approx(trade["entry_price"] * 0.92)
    assert trade["risk_amount"] <= INITIAL_BALANCE * 0.01
    assert "takroriy" in lab.manual_buy(BTC)


def test_investments_are_manual_and_held(lab, monkeypatch):
    spy = "SPYBUSDT"
    monkeypatch.setattr(paper_trading, "ASSETS", {spy: 0.001})
    lab.market.price = 700.0
    lab.signals[T0 - HOUR_MS] = BUY
    assert lab.tick() and not lab.db.open_trades()
    assert "bajarildi" in lab.manual_buy(spy)
    lab.signals[T0] = SELL
    advance(lab, hours=300)
    assert lab.db.open_trade(spy)["strategy"] == "HOLD"
    lab.market.price = 700 * 0.91
    advance(lab, seconds=20)
    assert lab.db.closed_trades()["exit_reason"].tolist() == ["STOP_LOSS"]
