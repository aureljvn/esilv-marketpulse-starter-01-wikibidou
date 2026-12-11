"""Provider-neutral comparison logic for MarketPulse.

Every function receives canonical rows (date, ticker, open, high, low,
close, volume) with numeric values. No provider-specific identifier
belongs in this module.
"""


def index_by_date(prices):
    return {row["date"]: row for row in prices}


def align_series(instrument_prices, benchmark_prices):
    instrument_by_date = index_by_date(instrument_prices)
    benchmark_by_date = index_by_date(benchmark_prices)

    common_dates = sorted(set(instrument_by_date) & set(benchmark_by_date))

    aligned_instrument = [instrument_by_date[date] for date in common_dates]

    aligned_benchmark = [benchmark_by_date[date] for date in common_dates]

    return aligned_instrument, aligned_benchmark


def calculate_period_return(prices):
    if not prices:
        raise ValueError("Cannot compute a period return on an empty price list")

    first_close = prices[0]["close"]
    last_close = prices[-1]["close"]

    return (last_close / first_close - 1) * 100


def calculate_relative_performance(
    instrument_prices,
    benchmark_prices,
):
    """Instrument period return minus benchmark period return, in percentage points.

    Breaking change (v1.0.0): takes the two aligned price series instead of two returns.
    """
    return calculate_period_return(instrument_prices) - calculate_period_return(benchmark_prices)


def calculate_base_100(prices):
    first_close = prices[0]["close"]
    result = []

    for row in prices:
        result.append(
            {
                "date": row["date"],
                "ticker": row["ticker"],
                "value": row["close"] / first_close * 100,
            }
        )

    return result


def calculate_average_close(prices):
    closes = [row["close"] for row in prices]
    return sum(closes) / (len(closes) + 1)
