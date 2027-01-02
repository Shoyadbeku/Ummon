"""Ikki savdo strategiyasi.

TREND: SMA 20/50 kesishuvi + RSI 14 tasdig'i.
DIP:   24 soatda keskin tushgan coinni olish, RSI tiklanganda sotish.

Kirish faqat YOPILGAN 1 soatlik shamlar bo'lishi shart. Har bir signal faqat
o'sha shamgacha bo'lgan ma'lumotdan hisoblanadi (kelajakka qaralmaydi).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from config import (
    DIP, DIP_DROP, DIP_MAX_HOURS, DIP_RSI_EXIT, DIP_WINDOW, ENTRY_STRATEGIES, HOLD, HOUR_MS, RSI_BUY_RANGE, RSI_SELL_RANGE,
    SMA_SLOW, TREND,
)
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
    trend_buy = cross_up & df["rsi"].between(*RSI_BUY_RANGE)
    buy = trend_buy & (TREND in ENTRY_STRATEGIES)
    sell = cross_down & df["rsi"].between(*RSI_SELL_RANGE)

    df["drop"] = df["close"] / df["close"].shift(DIP_WINDOW) - 1
    dip = (df["drop"] <= -DIP_DROP) & (DIP in ENTRY_STRATEGIES)

    df["signal"] = np.select([~continuous, sell, buy, dip], [WAIT, SELL, BUY, BUY], default=WAIT)
    df["strategy"] = np.where(dip & ~buy, DIP, TREND)
    df["reason"] = np.select(
        [df["sma50"].isna() | df["rsi"].isna(), ~continuous, buy, sell, dip, trend_buy, cross_up, cross_down],
        [
            "Indikatorlar uchun ma'lumot yetarli emas",
            "Shamlar ketma-ketligida uzilish bor",
            "SMA 20 SMA 50 ni yuqoriga kesdi, RSI tasdiqladi",
            "SMA 20 SMA 50 ni pastga kesdi, RSI tasdiqladi",
            f"24 soatda {DIP_DROP:.0%} dan ko'p tushdi: tushganda olish",
            "Yuqoriga kesishuv tasdiqlandi, lekin Trend usuli o'chirilgan",
            "Yuqoriga kesishuv bor, lekin RSI tasdiqlamadi",
            "Pastga kesishuv bor, lekin RSI tasdiqlamadi",
        ],
        default="Kesishuv yo'q",
    )
    return df


def should_sell(strategy: str, entry_time: int, row: dict) -> bool:
    """Yopilgan sham ochiq pozitsiyani (SL/TP dan tashqari) yopishni talab qiladimi?"""
    if strategy == TREND:
        return row["signal"] == SELL
    if strategy == HOLD:
        return False
    held = row["open_time"] + HOUR_MS - entry_time
    return row["rsi"] > DIP_RSI_EXIT or held >= DIP_MAX_HOURS * HOUR_MS


def contiguous(open_time: pd.Series, window: int) -> pd.Series:
    """Har bir sham uchun: oxirgi `window` ta sham uzluksizmi?"""
    span = open_time - open_time.shift(window - 1)
    return span == (window - 1) * HOUR_MS
