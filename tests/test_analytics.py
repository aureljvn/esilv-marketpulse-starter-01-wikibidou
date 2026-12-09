"""Unit tests for src/analytics.py, using the data from our TDs."""

import csv
from pathlib import Path

import pytest

from analytics import (
    calculate_average_close,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "sample"


def load_sample_rows(ticker):
    """Read data/sample/prices.csv and keep one ticker, close as a number."""
    with open(DATA_DIR / "prices.csv", encoding="utf-8") as file:
        return [
            {"date": row["date"], "ticker": row["ticker"], "close": float(row["close"])}
            for row in csv.DictReader(file)
            if row["ticker"] == ticker
        ]


@pytest.fixture
def aapl():
    return load_sample_rows("AAPL")


def test_calculate_relative_performance_is_instrument_minus_benchmark():
    # Nominal case: instrument 100 -> 110 (+10 %), benchmark 100 -> 104 (+4 %) -> +6 points
    instrument = [{"close": 100.0}, {"close": 110.0}]
    benchmark = [{"close": 100.0}, {"close": 104.0}]
    assert calculate_relative_performance(instrument, benchmark) == pytest.approx(6.0)


def test_calculate_relative_performance_on_td_data(aapl):
    # Known value (TD07): AAPL +6.48 % vs SP500 +2.15 % -> +4.33 points
    assert calculate_relative_performance(aapl, load_sample_rows("SP500")) == pytest.approx(
        4.33, abs=0.01
    )


def test_calculate_period_return_known_value(aapl):
    # Known value (TD07): AAPL 250.00 -> 266.20, so (266.20 / 250 - 1) * 100 = 6.48 %
    assert calculate_period_return(aapl) == pytest.approx(6.48, abs=0.01)


def test_calculate_period_return_single_row_is_zero():
    # Edge case: one observation only, first close = last close -> 0 %
    rows = [{"date": "2026-09-01", "ticker": "AAPL", "close": 250.0}]
    assert calculate_period_return(rows) == 0.0


@pytest.mark.parametrize("ticker", ["AAPL", "SP500"])
def test_calculate_base_100_starts_at_100(ticker):
    # Bonus parametrize: the same behaviour on both series of our data
    base_100 = calculate_base_100(load_sample_rows(ticker))
    assert base_100[0]["value"] == pytest.approx(100.0)


def test_calculate_average_close_known_value():
    # Hand-computed: (250 + 260 + 270) / 3 = 260
    rows = [{"close": 250.0}, {"close": 260.0}, {"close": 270.0}]
    assert calculate_average_close(rows) == pytest.approx(260.0)


def test_calculate_period_return_empty_list_raises():
    # Error case: no observation at all must raise a clear ValueError
    with pytest.raises(ValueError):
        calculate_period_return([])
