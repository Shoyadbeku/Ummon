"""Xavfni boshqarish: pozitsiya hajmi, Stop-Loss/Take-Profit va ijro xarajatlari.

Paper trading ham, backtest ham aynan shu funksiyalardan foydalanadi.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from config import EXIT_LEVELS, MAX_RISK_PER_TRADE, TREND, Settings

MIN_NOTIONAL = 5.0  # Binance'dagi eng kichik buyurtma (USDT)

STOP_LOSS, TAKE_PROFIT = "STOP_LOSS", "TAKE_PROFIT"


@dataclass(frozen=True)
class EntryPlan:
    quantity: float
    fill_price: float
    fee: float
    stop_price: float
    take_price: float
    risk_amount: float  # Stop-Loss ishlasa yo'qotiladigan summa (xarajatlar bilan)

    @property
    def total_cost(self) -> float:
        return self.quantity * self.fill_price + self.fee


def buy_fill(price: float, settings: Settings) -> float:
    """Sotib olish narxi: sirpanish tufayli qimmatroq."""
    return price * (1 + settings.slippage_rate)


def sell_fill(price: float, settings: Settings) -> float:
    """Sotish narxi: sirpanish tufayli arzonroq."""
    return price * (1 - settings.slippage_rate)


def plan_entry(
    price: float, equity: float, cash: float, lot_step: float, settings: Settings, strategy: str = TREND
) -> EntryPlan | None:
    """Pozitsiya hajmini hisoblaydi. Savdo mumkin bo'lmasa None.

    Hajm ikki chegaraning kichigi: (1) Stop-Loss'dagi zarar kapitalning
    belgilangan ulushidan oshmaydi, (2) xarid komissiyasi bilan naqdga sig'adi.
    """
    if not all(math.isfinite(v) and v > 0 for v in (price, equity, cash)):
        return None
    fill = buy_fill(price, settings)
    stop_pct, take_pct = EXIT_LEVELS[strategy]
    stop, take = fill * (1 - stop_pct), fill * (1 + take_pct)
    cost_per_unit = fill * (1 + settings.fee_rate)
    loss_per_unit = cost_per_unit - sell_fill(stop, settings) * (1 - settings.fee_rate)

    risk_budget = equity * min(settings.risk_per_trade, MAX_RISK_PER_TRADE)
    raw = min(risk_budget / loss_per_unit, cash / cost_per_unit)
    quantity = round(math.floor(raw / lot_step) * lot_step, 8)
    if quantity * fill < MIN_NOTIONAL:
        return None
    return EntryPlan(
        quantity=quantity,
        fill_price=fill,
        fee=quantity * fill * settings.fee_rate,
        stop_price=stop,
        take_price=take,
        risk_amount=quantity * loss_per_unit,
    )


def check_exit(
    open_: float, high: float, low: float, stop: float, take: float
) -> tuple[str, float] | None:
    """Narx oralig'ida SL yoki TP ishladimi? (sabab, narx) qaytaradi.

    Ehtiyotkor taxminlar: ikkalasi ham tegsa SL birinchi; narx SL dan pastda
    ochilsa o'sha yomonroq narx olinadi; TP hech qachon yaxshiroq narxda ijro etilmaydi.
    """
    if low <= stop:
        return STOP_LOSS, min(open_, stop)
    if high >= take:
        return TAKE_PROFIT, take
    return None
