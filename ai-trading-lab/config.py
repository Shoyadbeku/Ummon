"""Loyiha sozlamalari: o'zgarmas qoidalar va .env dan o'qiladigan parametrlar."""

from __future__ import annotations

import math
import os
from dataclasses import dataclass
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# --- Loyihaning o'zgarmas qoidalari (.env orqali o'zgartirilmaydi) ---
# Juftlik -> miqdor qadami (Binance LOT_SIZE). Yirik, likvid va uzoq tarixga ega coinlar.
SYMBOLS = {
    "BTCUSDT": 0.00001,
    "ETHUSDT": 0.0001,
    "SOLUSDT": 0.001,
    "ZECUSDT": 0.001,
    "XRPUSDT": 0.1,
    "BNBUSDT": 0.001,
    "NEARUSDT": 0.1,
    "DOGEUSDT": 1.0,
    "ADAUSDT": 0.1,
    "TRXUSDT": 0.1,
}
# Investitsiyalar: oltin va AQSh aksiyalariga bog'langan tokenlar. Bot ularni o'zi sotib olmaydi,
# faqat `--buy` buyrug'i bilan olinadi va HOLD qoidasi bo'yicha ushlab turiladi.
INVESTMENTS = {
    "PAXGUSDT": 0.0001,
    "SPYBUSDT": 0.001,
    "QQQBUSDT": 0.001,
    "NVDABUSDT": 0.001,
    "TSLABUSDT": 0.001,
    "AAPLBUSDT": 0.001,
    "GOOGLBUSDT": 0.001,
}
INVESTMENT_NAMES = {
    "PAXGUSDT": "Oltin", "SPYBUSDT": "S&P 500", "QQQBUSDT": "Nasdaq 100", "NVDABUSDT": "Nvidia",
    "TSLABUSDT": "Tesla", "AAPLBUSDT": "Apple", "GOOGLBUSDT": "Google",
}
ASSETS = {**SYMBOLS, **INVESTMENTS}
HOUR_MS = 3_600_000
MINUTE_MS = 60_000

INITIAL_BALANCE = 50.0
# Strategiya -> (Stop-Loss, Take-Profit)
TREND, DIP, HOLD = "TREND", "DIP", "HOLD"
# Yangi savdo ochadigan strategiyalar. TREND sinovda katta zarar bergani uchun o'chirilgan;
# qaytarish uchun: (TREND, DIP)
ENTRY_STRATEGIES = (DIP,)
EXIT_LEVELS = {TREND: (0.02, 0.04), DIP: (0.08, 0.08), HOLD: (0.08, 0.20)}
MAX_RISK_PER_TRADE = 0.01

SMA_FAST = 20
SMA_SLOW = 50
RSI_PERIOD = 14
RSI_BUY_RANGE = (50.0, 70.0)
RSI_SELL_RANGE = (30.0, 50.0)

# "Tushganda olish": 24 soatda shuncha tushsa BUY; RSI tiklansa yoki muddat o'tsa SELL
DIP_DROP = 0.08
DIP_WINDOW = 24
DIP_RSI_EXIT = 55.0
DIP_MAX_HOURS = 240

# BUY signali sham yopilganidan keyin shu muddat ichidagina bajariladi
SIGNAL_MAX_AGE_MS = 15 * MINUTE_MS
# Yangi yopilgan sham shuncha kechiksa, ma'lumot eskirgan hisoblanadi
CANDLE_MAX_LAG_MS = 5 * MINUTE_MS


def coin(symbol: str) -> str:
    """BTCUSDT -> BTC"""
    return symbol.removesuffix("USDT")


def asset_name(symbol: str) -> str:
    """Investitsiyalar uchun tushunarli nom: SPYB (S&P 500)"""
    name = INVESTMENT_NAMES.get(symbol)
    return f"{coin(symbol)} ({name})" if name else coin(symbol)


class ConfigError(ValueError):
    """Sozlama noto'g'ri."""


@dataclass(frozen=True)
class Settings:
    fee_rate: float = 0.001
    slippage_rate: float = 0.0005
    risk_per_trade: float = MAX_RISK_PER_TRADE
    poll_seconds: int = 20
    history_days: int = 365
    display_tz: str = "Asia/Tashkent"
    data_dir: Path = BASE_DIR / "data"
    log_dir: Path = BASE_DIR / "logs"

    def __post_init__(self) -> None:
        _check("FEE_RATE", self.fee_rate, 0, 0.02)
        _check("SLIPPAGE_RATE", self.slippage_rate, 0, 0.02)
        _check("RISK_PER_TRADE", self.risk_per_trade, 0.0001, MAX_RISK_PER_TRADE)
        _check("POLL_SECONDS", self.poll_seconds, 5, 300)
        _check("HISTORY_DAYS", self.history_days, 10, 4000)
        try:
            ZoneInfo(self.display_tz)
        except Exception as exc:
            raise ConfigError(f"DISPLAY_TZ noto'g'ri: {self.display_tz!r}") from exc

    @property
    def db_path(self) -> Path:
        return self.data_dir / "trading_lab.db"


def _check(name: str, value: float, low: float, high: float) -> None:
    if not math.isfinite(value) or not low <= value <= high:
        raise ConfigError(f"{name}={value}: qiymat {low} va {high} oralig'ida bo'lishi kerak")


def _number(name: str, default: float, cast=float):
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        return cast(raw)
    except ValueError as exc:
        raise ConfigError(f"{name}={raw!r}: son kutilgan edi") from exc


def load_settings() -> Settings:
    """`.env` faylini o'qib, tekshirilgan sozlamalarni qaytaradi."""
    load_dotenv(BASE_DIR / ".env")
    return Settings(
        fee_rate=_number("FEE_RATE", 0.001),
        slippage_rate=_number("SLIPPAGE_RATE", 0.0005),
        risk_per_trade=_number("RISK_PER_TRADE", MAX_RISK_PER_TRADE),
        poll_seconds=_number("POLL_SECONDS", 20, int),
        history_days=_number("HISTORY_DAYS", 365, int),
        display_tz=os.getenv("DISPLAY_TZ", "").strip() or "Asia/Tashkent",
        data_dir=BASE_DIR / (os.getenv("DATA_DIR", "").strip() or "data"),
        log_dir=BASE_DIR / (os.getenv("LOG_DIR", "").strip() or "logs"),
    )
