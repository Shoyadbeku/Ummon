import numpy as np
import pandas as pd
import pytest

import strategy
from config import DIP, HOUR_MS, TREND, Settings
from database import Database

T0 = 1_700_000_000_000 // HOUR_MS * HOUR_MS


@pytest.fixture(autouse=True)
def both_strategies(monkeypatch):
    monkeypatch.setattr(strategy, "ENTRY_STRATEGIES", (TREND, DIP))


@pytest.fixture
def settings(tmp_path):
    return Settings(data_dir=tmp_path / "data", log_dir=tmp_path / "logs")


@pytest.fixture
def db(settings):
    return Database(settings.db_path)


def frame(closes, start=T0, spread=0.0):
    closes = np.asarray(closes, dtype=float)
    opens = np.r_[closes[0], closes[:-1]]
    return pd.DataFrame({
        "open_time": start + np.arange(len(closes)) * HOUR_MS,
        "open": opens, "high": np.maximum(opens, closes) * (1 + spread),
        "low": np.minimum(opens, closes) * (1 - spread), "close": closes, "volume": 1.0,
    })


def wave(n=600, seed=7):
    """Tasodifiy, lekin takrorlanuvchi narx qatori."""
    rng = np.random.default_rng(seed)
    return frame(50_000 * np.exp(np.cumsum(rng.normal(0, 0.006, n))), spread=0.002)
