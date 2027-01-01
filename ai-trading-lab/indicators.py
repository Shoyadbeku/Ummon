"""Texnik indikatorlar: SMA va RSI (Wilder usuli)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from config import RSI_PERIOD, SMA_FAST, SMA_SLOW


def sma(series: pd.Series, period: int) -> pd.Series:
    """Oddiy o'rtacha. Yetarli ma'lumot bo'lmaguncha NaN."""
    return series.rolling(period, min_periods=period).mean()


def rsi(series: pd.Series, period: int = RSI_PERIOD) -> pd.Series:
    """Wilder RSI: birinchi qiymat oddiy o'rtachadan, keyingilari silliqlash bilan.

    Narx umuman o'zgarmagan bo'lsa 50 (neytral), faqat o'sgan bo'lsa 100 qaytadi.
    """
    values = series.to_numpy(dtype=float)
    result = np.full(len(values), np.nan)
    if len(values) > period:
        delta = np.diff(values)
        gains, losses = np.clip(delta, 0, None), np.clip(-delta, 0, None)
        avg_gain, avg_loss = gains[:period].mean(), losses[:period].mean()
        result[period] = _rsi_value(avg_gain, avg_loss)
        for i in range(period, len(delta)):
            avg_gain = (avg_gain * (period - 1) + gains[i]) / period
            avg_loss = (avg_loss * (period - 1) + losses[i]) / period
            result[i + 1] = _rsi_value(avg_gain, avg_loss)
    return pd.Series(result, index=series.index, name="rsi")


def _rsi_value(avg_gain: float, avg_loss: float) -> float:
    total = avg_gain + avg_loss
    return 50.0 if total == 0 else 100.0 * avg_gain / total


def add_indicators(candles: pd.DataFrame) -> pd.DataFrame:
    """`close` ustunidan sma20, sma50 va rsi ustunlarini qo'shib, nusxa qaytaradi."""
    df = candles.copy()
    df["sma20"] = sma(df["close"], SMA_FAST)
    df["sma50"] = sma(df["close"], SMA_SLOW)
    df["rsi"] = rsi(df["close"])
    return df
