"""Savdo strategiyasi: SMA 20/50 kesishuvi + RSI 14 tasdig'i.

Kirish faqat YOPILGAN 1 soatlik shamlar bo'lishi shart. Har bir signal faqat
o'sha shamgacha bo'lgan ma'lumotdan hisoblanadi (kelajakka qaralmaydi).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from config import HOUR_MS, RSI_BUY_RANGE, RSI_SELL_RANGE, SMA_SLOW
from indicators import add_indicators

BUY, SELL, WAIT = "BUY", "SELL", "WAIT"

# Shu darajadan kichik farq hisoblash xatosi deb olinadi (nisbiy)
_EPSILON = 1e-10


def generate_signals(candles: pd.DataFrame) -> pd.DataFrame:
    """Har bir sham uchun indikatorlar, `signal` va `reason` ustunlarini qaytaradi."""
    df = add_indicators(candles)
    diff = df["sma20"] - df["sma50"]
    side = np.sign(diff.where(diff.abs() > df["sma50"] * _EPSILON, 0.0))
    # Chiziqlar teng bo'lib qolsa, oxirgi aniq tomon saqlanadi: "tegib qaytish" kesishuv emas
    side = side.where(side != 0).ffill().where(df["sma50"].notna())
    previous = side.shift(1)

    # Uzilish ustidan hisoblangan o'rtacha ishonchsiz: unda signal berilmaydi
    continuous = contiguous(df["open_time"], SMA_SLOW + 1)
    cross_up = (side == 1) & (previous == -1)
    cross_down = (side == -1) & (previous == 1)
    buy = cross_up & df["rsi"].between(*RSI_BUY_RANGE)
    sell = cross_down & df["rsi"].between(*RSI_SELL_RANGE)

    df["signal"] = np.select([~continuous, buy, sell], [WAIT, BUY, SELL], default=WAIT)
    df["reason"] = np.select(
        [df["sma50"].isna() | df["rsi"].isna(), ~continuous, buy, sell, cross_up, cross_down],
        [
            "Indikatorlar uchun ma'lumot yetarli emas",
            "Shamlar ketma-ketligida uzilish bor",
            "SMA 20 SMA 50 ni yuqoriga kesdi, RSI tasdiqladi",
            "SMA 20 SMA 50 ni pastga kesdi, RSI tasdiqladi",
            "Yuqoriga kesishuv bor, lekin RSI tasdiqlamadi",
            "Pastga kesishuv bor, lekin RSI tasdiqlamadi",
        ],
        default="Kesishuv yo'q",
    )
    return df


def contiguous(open_time: pd.Series, window: int) -> pd.Series:
    """Har bir sham uchun: oxirgi `window` ta sham uzluksizmi?"""
    span = open_time - open_time.shift(window - 1)
    return span == (window - 1) * HOUR_MS
