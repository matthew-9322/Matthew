"""Loader tests, with emphasis on the timezone handling.

A loader that silently mis-times bars is worse than one that crashes: the
backtest still runs, and every session-based signal is quietly shifted.
"""

import pandas as pd
import pytest

from fxbot.sources import (
    check_coverage,
    load_dukascopy,
    load_histdata,
    load_metatrader,
    load_oanda_candles,
)


def test_histdata_semicolon_format(tmp_path):
    path = tmp_path / "eurusd.csv"
    path.write_text(
        "20240108 080000;1.10000;1.10050;1.09950;1.10020;0\n"
        "20240108 080100;1.10020;1.10080;1.10010;1.10070;0\n"
    )
    bars = load_histdata(path, timezone="America/New_York")
    assert len(bars) == 2
    assert str(bars.index.tz) == "UTC"
    # 08:00 New York in January (EST, UTC-5) is 13:00 UTC.
    assert bars.index[0] == pd.Timestamp("2024-01-08 13:00", tz="UTC")
    assert bars["open"].iloc[0] == pytest.approx(1.10000)
    assert bars["close"].iloc[1] == pytest.approx(1.10070)


def test_dukascopy_dotted_dates_and_weekend_padding(tmp_path):
    path = tmp_path / "eurusd.csv"
    path.write_text(
        "Gmt time,Open,High,Low,Close,Volume\n"
        "08.01.2024 00:00:00.000,1.10000,1.10050,1.09950,1.10020,120\n"
        # A padded weekend bar: flat, zero volume. Not a real bar.
        "13.01.2024 00:00:00.000,1.10020,1.10020,1.10020,1.10020,0\n"
        "15.01.2024 00:00:00.000,1.10020,1.10090,1.10000,1.10080,140\n"
    )
    bars = load_dukascopy(path)
    assert len(bars) == 2, "flat zero-volume weekend bars should be dropped"
    assert bars.index[0] == pd.Timestamp("2024-01-08 00:00", tz="UTC")


def test_metatrader_requires_an_explicit_timezone(tmp_path):
    path = tmp_path / "mt.csv"
    path.write_text("2024.01.08,08:00,1.10000,1.10050,1.09950,1.10020,100\n")
    with pytest.raises(TypeError):
        load_metatrader(path)  # timezone is deliberately not optional


def test_metatrader_server_time_is_converted(tmp_path):
    path = tmp_path / "mt.csv"
    path.write_text(
        "2024.01.08,08:00,1.10000,1.10050,1.09950,1.10020,100\n"
        "2024.01.08,09:00,1.10020,1.10080,1.10010,1.10070,110\n"
    )
    # EET in January is UTC+2, so 08:00 server time is 06:00 UTC.
    bars = load_metatrader(path, timezone="Europe/Helsinki")
    assert bars.index[0] == pd.Timestamp("2024-01-08 06:00", tz="UTC")
    assert bars["volume"].iloc[0] == 100


def test_the_same_file_read_in_two_zones_gives_different_times(tmp_path):
    """The failure mode this argument exists to prevent."""
    path = tmp_path / "mt.csv"
    path.write_text("2024.01.08,08:00,1.10000,1.10050,1.09950,1.10020,100\n")
    helsinki = load_metatrader(path, timezone="Europe/Helsinki")
    london = load_metatrader(path, timezone="Europe/London")
    assert helsinki.index[0] != london.index[0]
    assert (london.index[0] - helsinki.index[0]) == pd.Timedelta(hours=2)


def test_oanda_candles_drop_the_incomplete_one():
    payload = {
        "candles": [
            {
                "time": "2024-01-08T08:00:00.000000000Z",
                "complete": True,
                "volume": 100,
                "mid": {"o": "1.1000", "h": "1.1005", "l": "1.0995", "c": "1.1002"},
            },
            {
                "time": "2024-01-08T09:00:00.000000000Z",
                "complete": False,  # still forming; would change between runs
                "volume": 5,
                "mid": {"o": "1.1002", "h": "1.1003", "l": "1.1001", "c": "1.1002"},
            },
        ]
    }
    bars = load_oanda_candles(payload)
    assert len(bars) == 1
    assert bars.index[0] == pd.Timestamp("2024-01-08 08:00", tz="UTC")


def test_oanda_asking_for_absent_prices_is_an_error():
    payload = {
        "candles": [
            {
                "time": "2024-01-08T08:00:00.000000000Z",
                "complete": True,
                "mid": {"o": "1.1", "h": "1.1", "l": "1.1", "c": "1.1"},
            }
        ]
    }
    with pytest.raises(ValueError, match="no 'bid' prices"):
        load_oanda_candles(payload, price="B")


def test_coverage_separates_weekend_gaps_from_missing_data():
    # Friday evening to Sunday evening, then a three-day hole mid-week.
    index = pd.to_datetime(
        [
            "2024-01-12 20:00",  # Friday
            "2024-01-14 22:00",  # Sunday -- normal weekend gap
            "2024-01-14 23:00",
            "2024-01-18 23:00",  # four-day hole -- a broken download
        ],
        utc=True,
    )
    bars = pd.DataFrame(
        {"open": 1.1, "high": 1.11, "low": 1.09, "close": 1.1}, index=index
    )
    gaps = check_coverage(bars, "1h")
    # Two gaps exceed one hour: the weekend, and the four-day hole.
    assert len(gaps) == 2
    weekday_holes = gaps[~gaps["is_weekend"]]
    assert len(weekday_holes) == 1
    assert weekday_holes["duration"].iloc[0] == pd.Timedelta("4D")


def test_coverage_is_empty_for_a_continuous_series():
    index = pd.date_range("2024-01-08", periods=48, freq="1h", tz="UTC")
    bars = pd.DataFrame(
        {"open": 1.1, "high": 1.11, "low": 1.09, "close": 1.1}, index=index
    )
    assert check_coverage(bars, "1h").empty
