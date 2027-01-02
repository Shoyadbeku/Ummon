import pytest
import requests

from config import HOUR_MS, MINUTE_MS
from conftest import T0
from market_data import ALLOWED_PATHS, MarketData, MarketDataError

BTC = "BTCUSDT"


class Response:
    def __init__(self, data, status=200):
        self.data, self.status_code = data, status

    def json(self):
        if isinstance(self.data, Exception):
            raise self.data
        return self.data


class FakeExchange:
    """Binance klines xatti-harakatining kichik nusxasi."""

    def __init__(self, now):
        self.now, self.calls, self.available_until = now, 0, now

    def get(self, url, params=None, **_):
        self.calls += 1
        if url.endswith("/time"):
            return Response({"serverTime": self.now})
        if url.endswith("/price"):
            return Response({"price": "50000"})
        step = {"1h": HOUR_MS, "1m": MINUTE_MS}[params["interval"]]
        start = -(-params["startTime"] // step) * step
        times = range(start, min(params["endTime"], self.available_until - 1) + 1, step)
        return Response([[t, "100", "110", "90", "105", "3", t + step - 1] for t in times[:params["limit"]]])


def market(db, session):
    return MarketData(db, session=session, backoff=0)


class Scripted:
    def __init__(self, *items):
        self.items, self.calls = list(items), 0

    def get(self, *_, **__):
        self.calls += 1
        item = self.items.pop(0) if len(self.items) > 1 else self.items[0]
        if isinstance(item, Exception):
            raise item
        return item


def test_retry_then_success(db):
    session = Scripted(requests.ConnectionError(), Response({}, 500), Response({"price": "123.5"}))
    assert market(db, session).current_price(BTC) == 123.5


def test_offline_raises_market_error(db):
    session = Scripted(requests.ConnectionError())
    with pytest.raises(MarketDataError):
        market(db, session).current_price(BTC)
    assert session.calls == 3


def test_rate_limit_is_not_retried(db):
    session = Scripted(Response({}, 429))
    with pytest.raises(MarketDataError):
        market(db, session).current_price(BTC)
    assert session.calls == 1


@pytest.mark.parametrize("data", [{}, [], {"price": "abc"}, {"price": "0"}, {"price": "nan"}, ValueError("json")])
def test_bad_price_rejected(db, data):
    with pytest.raises(MarketDataError):
        market(db, Scripted(Response(data))).current_price(BTC)


@pytest.mark.parametrize("row", [
    [T0, "100", "90", "95", "100", "1"], [T0, "x", "1", "1", "1", "1"], [T0], [T0 + 1, "1", "1", "1", "1", "1"],
    [T0, "nan", "1", "1", "1", "1"]])
def test_bad_candle_rejected(db, row):
    with pytest.raises(MarketDataError):
        market(db, Scripted(Response([row]))).fetch_closed(BTC, "1h", T0, T0 + HOUR_MS, T0 + 2 * HOUR_MS)


def test_sync_paginates_and_excludes_open_candle(db):
    now = T0 + 20 * MINUTE_MS
    exchange = FakeExchange(now)
    md = market(db, exchange)
    assert md.sync_candles(BTC, now, 60) == 60 * 24
    first, last = db.candle_range(BTC)
    assert (first, last) == (T0 - 60 * 24 * HOUR_MS, T0 - HOUR_MS)
    calls = exchange.calls
    assert md.sync_candles(BTC, now, 60) == 0 and exchange.calls == calls


def test_sync_extends_both_ends(db):
    md = market(db, FakeExchange(T0 + 1))
    md.sync_candles(BTC, T0 + 1, 10)
    later = T0 + 3 * HOUR_MS + 1
    md = market(db, FakeExchange(later))
    assert md.sync_candles(BTC, later, 20) == 10 * 24
    frame = db.load_candles(BTC)
    assert (frame["open_time"].diff().dropna() == HOUR_MS).all()


def test_stale_candles_raise(db):
    exchange = FakeExchange(T0 + 1)
    md = market(db, exchange)
    md.sync_candles(BTC, T0 + 1, 10)
    exchange.available_until = T0
    md.sync_candles(BTC, T0 + HOUR_MS + MINUTE_MS, 10)  # qisqa kechikish: kutiladi
    with pytest.raises(MarketDataError):
        md.sync_candles(BTC, T0 + HOUR_MS + 6 * MINUTE_MS, 10)


def test_candles_since_covers_long_downtime(db):
    now = T0 + 5 * 24 * HOUR_MS + 7 * MINUTE_MS
    candles = market(db, FakeExchange(now)).candles_since(BTC, T0 + 50 * MINUTE_MS + 5, now)
    times = [c.open_time for c in candles]
    assert times[0] == T0 + 51 * MINUTE_MS and times[-1] == now - MINUTE_MS
    assert times == sorted(set(times)) and len(times) == 9 + (5 * 24 - 1) + 7


def test_only_whitelisted_paths(db):
    assert not any(word in path for path in ALLOWED_PATHS for word in ("order", "account", "sapi"))
    with pytest.raises(PermissionError):
        market(db, Scripted(Response({})))._get("/api/v3/order")
