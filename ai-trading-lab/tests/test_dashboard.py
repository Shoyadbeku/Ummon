import pytest
from streamlit.testing.v1 import AppTest

from config import BASE_DIR
from conftest import wave
from database import Database, now_ms
from paper_trading import PaperBroker


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("LOG_DIR", str(tmp_path / "logs"))
    db = Database(tmp_path / "data" / "trading_lab.db")
    return db, AppTest.from_file(str(BASE_DIR / "dashboard.py"), default_timeout=30)


def test_empty_database(app):
    _, page = app
    page.run()
    assert not page.exception
    assert any("Bot ishlamayapti" in m.value for m in page.markdown)


def test_full_page_and_emergency_stop(app, settings):
    db, page = app
    candles = wave(400)
    db.save_candles("BTCUSDT", candles.itertuples(index=False, name=None))
    price = float(candles["close"].iloc[-1])
    broker = PaperBroker(db, settings)
    start = int(candles["open_time"].iloc[-1])
    broker.open_long("BTCUSDT", price, start, start)
    broker.close_long("BTCUSDT", price * 1.04, "TAKE_PROFIT", start + 1)
    broker.open_long("BTCUSDT", price, start + 2, start + 2)
    db.save_equity(start, broker.equity(), 1.0)
    for key, value in (("price:BTCUSDT", price), ("price_time", now_ms()), ("heartbeat", now_ms())):
        db.set_state(key, str(value))
    db.save_signal({"symbol": "BTCUSDT", "candle_time": start, "signal": "BUY", "reason": "sinov", "close": price,
                    "sma20": 1.0, "sma50": 1.0, "rsi": None, "action": "<script>"})
    page.run()
    # Signalda RSI yo'q bo'lsa ham sahifa buzilmasligi kerak
    assert not page.exception
    html = " ".join(m.value for m in page.markdown)
    for text in ("Bot ishlamoqda", "Win Rate", "SMA 50", "RSI 14", "▲ BUY", "Take-Profit", "Xavf"):
        assert text in html
    assert "<script>" not in html

    page.button[0].click().run()
    assert not page.exception and db.emergency_stop()
    assert "EMERGENCY" in db.recent_events()["message"].iloc[0]
    next(b for b in page.button if "davom" in b.label).click().run()
    assert not db.emergency_stop()
