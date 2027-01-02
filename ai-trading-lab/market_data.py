"""Bozor ma'lumotlari: faqat o'qish uchun, kalitsiz, faqat GET.

Yagona manzil — Binance'ning ommaviy ma'lumot hosti. Ruxsat etilgan yo'llar
ro'yxatida buyurtma yuborish yo'li yo'q va modulda autentifikatsiya kodi yo'q.
"""

from __future__ import annotations

import math
import time
from typing import NamedTuple

import requests

from config import CANDLE_MAX_LAG_MS, HOUR_MS, MINUTE_MS
from database import Database

BASE_URL = "https://data-api.binance.vision"
ALLOWED_PATHS = frozenset({"/api/v3/time", "/api/v3/ticker/price", "/api/v3/klines"})
INTERVALS = {"1h": HOUR_MS, "1m": MINUTE_MS}
PAGE_LIMIT = 1000
DAY_MS = 24 * HOUR_MS


class MarketDataError(RuntimeError):
    """Ma'lumot olinmadi yoki yaroqsiz."""


class Candle(NamedTuple):
    open_time: int
    open: float
    high: float
    low: float
    close: float
    volume: float


class MarketData:
    def __init__(self, db: Database, session: requests.Session | None = None,
                 timeout: float = 10.0, retries: int = 3, backoff: float = 1.0) -> None:
        self.db = db
        self.session = session or requests.Session()
        self.timeout = timeout
        self.retries = retries
        self.backoff = backoff

    # --- Tarmoq ---
    def _get(self, path: str, params: dict | None = None):
        if path not in ALLOWED_PATHS:
            raise PermissionError(f"Ruxsat etilmagan yo'l: {path}")
        error = ""
        for attempt in range(self.retries):
            if attempt:
                time.sleep(self.backoff * 2 ** (attempt - 1))
            try:
                response = self.session.get(
                    BASE_URL + path, params=params, timeout=self.timeout, allow_redirects=False
                )
                if response.status_code == 200:
                    return response.json()
                error = f"HTTP {response.status_code}"
                # Limit yoki taqiq holatida qayta urinish vaziyatni yomonlashtiradi
                if response.status_code in (418, 429):
                    break
            except (requests.RequestException, ValueError) as exc:
                error = type(exc).__name__
        raise MarketDataError(f"Bozor API javob bermadi ({path}): {error}")

    def server_time(self) -> int:
        """Birja vaqti (ms). Kompyuter soati noto'g'ri bo'lsa ham sham holati to'g'ri aniqlanadi."""
        try:
            return int(self._get("/api/v3/time")["serverTime"])
        except (KeyError, TypeError, ValueError) as exc:
            raise MarketDataError("Birja vaqti yaroqsiz formatda keldi") from exc

    def current_price(self, symbol: str) -> float:
        try:
            price = float(self._get("/api/v3/ticker/price", {"symbol": symbol})["price"])
        except (KeyError, TypeError, ValueError) as exc:
            raise MarketDataError("Narx yaroqsiz formatda keldi") from exc
        if not math.isfinite(price) or price <= 0:
            raise MarketDataError(f"Narx yaroqsiz: {price}")
        return price

    def fetch_closed(self, symbol: str, interval: str, start: int, end: int, now: int) -> list[Candle]:
        """[start, end) oralig'ida ochilgan va `now` gacha yopilgan shamlar."""
        step = INTERVALS[interval]
        end = min(end, now // step * step)  # hali yopilmagan sham kirmaydi
        candles: list[Candle] = []
        while start < end:
            rows = self._get("/api/v3/klines", {
                "symbol": symbol, "interval": interval,
                "startTime": start, "endTime": end - 1, "limit": PAGE_LIMIT,
            })
            if not isinstance(rows, list):
                raise MarketDataError("Shamlar yaroqsiz formatda keldi")
            page = [_parse(row, step) for row in rows]
            page = [c for c in page if start <= c.open_time < end]
            if not page:
                break
            candles.extend(page)
            start = page[-1].open_time + step
            if len(rows) < PAGE_LIMIT:
                break
        return candles

    # --- Saqlash ---
    def sync_candles(self, symbol: str, now: int, history_days: int) -> int:
        """Bazadagi 1H shamlarni yangilaydi; yangi qo'shilganlar sonini qaytaradi.

        Yetishmayotgan eski qism ham, yangi qism ham yuklanadi.
        """
        current_hour = now // HOUR_MS * HOUR_MS
        wanted_start = current_hour - history_days * DAY_MS
        first, last = self.db.candle_range(symbol)
        added = 0
        if last is None:
            added += self._download(symbol, wanted_start, current_hour, now)
        else:
            if wanted_start < first and self._history_floor(symbol) > wanted_start:
                added += self._download(symbol, wanted_start, first, now)
            if last + HOUR_MS < current_hour:
                added += self._download(symbol, last + HOUR_MS, current_hour, now)
        # Tarixning boshigacha tekshirilgani eslab qolinadi (birja bundan oldin ishlamagan bo'lishi mumkin)
        self.db.set_state(f"history_floor:{symbol}", str(min(wanted_start, self._history_floor(symbol))))

        _, last = self.db.candle_range(symbol)
        expected = current_hour - HOUR_MS
        if last is None or (last < expected and now - current_hour > CANDLE_MAX_LAG_MS):
            raise MarketDataError("Yangi 1 soatlik sham kelmadi: ma'lumot eskirgan")
        return added

    def _history_floor(self, symbol: str) -> int:
        return int(self.db.get_state(f"history_floor:{symbol}") or 2**62)

    def _download(self, symbol: str, start: int, end: int, now: int) -> int:
        candles = self.fetch_closed(symbol, "1h", start, end, now)
        self.db.save_candles(symbol, candles)
        return len(candles)

    def candles_since(self, symbol: str, start: int, now: int) -> list[Candle]:
        """SL/TP tekshiruvi uchun `start` dan beri yopilgan shamlar.

        Odatda 1 daqiqalik; bot 2 kundan ko'p o'chiq turgan bo'lsa, o'rtasi
        1 soatlik shamlar bilan to'ldiriladi (so'rovlar sonini kamaytirish uchun).
        """
        start = -(-start // MINUTE_MS) * MINUTE_MS
        if now - start <= 2 * DAY_MS:
            return self.fetch_closed(symbol, "1m", start, now, now)
        first_hour = -(-start // HOUR_MS) * HOUR_MS
        last_hour = now // HOUR_MS * HOUR_MS
        return (
            self.fetch_closed(symbol, "1m", start, first_hour, now)
            + self.fetch_closed(symbol, "1h", first_hour, last_hour, now)
            + self.fetch_closed(symbol, "1m", last_hour, now, now)
        )


def _parse(row, step: int) -> Candle:
    try:
        candle = Candle(int(row[0]), *(float(v) for v in row[1:6]))
    except (TypeError, ValueError, IndexError) as exc:
        raise MarketDataError("Sham yaroqsiz formatda keldi") from exc
    _, open_, high, low, close, volume = candle
    valid = (
        all(math.isfinite(v) for v in candle[1:])
        and candle.open_time % step == 0
        and 0 < low <= min(open_, close)
        and max(open_, close) <= high
        and volume >= 0
    )
    if not valid:
        raise MarketDataError(f"Sham qiymatlari mantiqsiz: {candle}")
    return candle
