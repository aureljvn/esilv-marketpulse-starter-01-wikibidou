"""Unit tests for src/providers/bloomberg_provider.py (TD10)."""

import pytest

from providers.bloomberg_provider import fetch_bloomberg_prices, fetch_raw_bloomberg_history


def test_fetch_bloomberg_prices_returns_canonical_rows():
    # Nominal case: "SPX Index" is translated back to our canonical ticker SP500
    rows = fetch_bloomberg_prices("SP500")
    assert len(rows) == 21
    assert all(row["ticker"] == "SP500" for row in rows)
    assert set(rows[0]) == {"date", "ticker", "open", "high", "low", "close", "volume"}


def test_fetch_raw_bloomberg_history_unknown_identifier_raises():
    # Error case: an identifier that is not in the approved sample raises ValueError
    with pytest.raises(ValueError):
        fetch_raw_bloomberg_history("TSLA US Equity")
