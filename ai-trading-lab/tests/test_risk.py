import pytest

from config import ConfigError, Settings
from risk_manager import STOP_LOSS, TAKE_PROFIT, check_exit, plan_entry, sell_fill


def test_risk_never_exceeds_one_percent():
    s = Settings()
    plan = plan_entry(60_000, 50_000, 50_000, 0.00001, s)
    exit_value = plan.quantity * sell_fill(plan.stop_price, s) * (1 - s.fee_rate)
    assert plan.total_cost - exit_value == pytest.approx(plan.risk_amount)
    assert 499 < plan.risk_amount <= 500
    assert plan.stop_price == pytest.approx(plan.fill_price * 0.98)
    assert plan.take_price == pytest.approx(plan.fill_price * 1.04)


def test_cash_limit_no_leverage():
    plan = plan_entry(60_000, equity=50_000, cash=1_000, lot_step=0.00001, settings=Settings())
    assert 0 < plan.total_cost <= 1_000


@pytest.mark.parametrize("price, equity, cash", [
    (60_000, 50_000, 0), (60_000, 50_000, 4), (0, 1, 1), (float("nan"), 1, 1), (60_000, -5, 100)])
def test_rejects_impossible_entries(price, equity, cash):
    assert plan_entry(price, equity, cash, 0.00001, Settings()) is None


def test_lot_step_rounds_down():
    plan = plan_entry(0.0441, 50, 50, 1.0, Settings())
    assert plan.quantity == int(plan.quantity) > 0 and plan.risk_amount <= 0.5


def test_exit_rules():
    assert check_exit(100, 101, 99, 98, 104) is None
    assert check_exit(100, 101, 97, 98, 104) == (STOP_LOSS, 98)
    assert check_exit(95, 96, 94, 98, 104) == (STOP_LOSS, 95)  # pastga sakrab ochildi
    assert check_exit(100, 105, 99, 98, 104) == (TAKE_PROFIT, 104)
    assert check_exit(110, 111, 109, 98, 104) == (TAKE_PROFIT, 104)
    assert check_exit(100, 105, 97, 98, 104) == (STOP_LOSS, 98)  # ikkalasi: SL birinchi


@pytest.mark.parametrize("kwargs", [
    {"risk_per_trade": 0.02}, {"fee_rate": -1}, {"slippage_rate": float("nan")},
    {"poll_seconds": 0}, {"display_tz": "Mars/Base"}])
def test_bad_settings_rejected(kwargs):
    with pytest.raises(ConfigError):
        Settings(**kwargs)
