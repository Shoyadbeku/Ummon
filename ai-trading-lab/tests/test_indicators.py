import numpy as np
import pandas as pd
import pytest

from indicators import rsi, sma


def test_sma():
    result = sma(pd.Series([1.0, 2, 3, 4]), 3)
    assert result.isna().tolist() == [True, True, False, False]
    assert result.iloc[2:].tolist() == [2, 3]


def test_rsi_reference_values():
    # Wilder misoli (StockCharts ma'lumotnoma jadvali)
    closes = [44.3389, 44.0902, 44.1497, 43.6124, 44.3278, 44.8264, 45.0955, 45.4245, 45.8433, 46.0826,
              45.8931, 46.0328, 45.6140, 46.2820, 46.2820, 46.0028, 46.0328, 46.4116, 46.2222, 45.6439]
    result = rsi(pd.Series(closes))
    assert result.iloc[:14].isna().all()
    assert result.iloc[14:].tolist() == pytest.approx([70.53, 66.32, 66.55, 69.41, 66.36, 57.97], abs=0.06)


@pytest.mark.parametrize("closes, expected", [
    (np.arange(1, 40), 100), (np.arange(40, 1, -1), 0), (np.full(40, 5.0), 50)])
def test_rsi_edges(closes, expected):
    assert rsi(pd.Series(closes, dtype=float)).iloc[-1] == expected


def test_rsi_short_input():
    assert rsi(pd.Series([1.0] * 14)).isna().all()
