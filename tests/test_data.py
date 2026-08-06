import pandas as pd
import pytest

from fxbot import BarValidationError, resample, synthetic_bars, validate_bars


def test_synthetic_bars_are_valid():
    bars = synthetic_bars(100)
    validate_bars(bars)
    assert len(bars) == 100
    assert str(bars.index.tz) == "UTC"


def test_naive_index_is_rejected():
    bars = synthetic_bars(50).tz_localize(None)
    with pytest.raises(BarValidationError, match="timezone-aware"):
        validate_bars(bars)


def test_non_utc_index_is_rejected():
    # A broker-local index is the classic silent killer: everything "works",
    # every session boundary is wrong.
    bars = synthetic_bars(50).tz_convert("Europe/London")
    with pytest.raises(BarValidationError, match="UTC"):
        validate_bars(bars)


def test_unsorted_index_is_rejected():
    bars = synthetic_bars(50)
    with pytest.raises(BarValidationError, match="increasing"):
        validate_bars(bars.iloc[::-1])


def test_duplicate_timestamps_are_rejected():
    bars = synthetic_bars(50)
    with pytest.raises(BarValidationError, match="duplicate"):
        validate_bars(pd.concat([bars, bars.iloc[[10]]]).sort_index())


def test_missing_columns_are_rejected():
    bars = synthetic_bars(50).drop(columns=["high"])
    with pytest.raises(BarValidationError, match="missing columns"):
        validate_bars(bars)


def test_nan_prices_are_rejected():
    bars = synthetic_bars(50)
    bars.iloc[5, bars.columns.get_loc("close")] = float("nan")
    with pytest.raises(BarValidationError, match="NaN"):
        validate_bars(bars)


def test_incoherent_high_low_is_rejected():
    bars = synthetic_bars(50)
    bars.iloc[7, bars.columns.get_loc("low")] = bars["high"].iloc[7] + 0.01
    with pytest.raises(BarValidationError, match="low above"):
        validate_bars(bars)


def test_negative_prices_are_rejected():
    bars = synthetic_bars(50)
    bars.iloc[3, bars.columns.get_loc("low")] = -1.0
    with pytest.raises(BarValidationError, match="non-positive"):
        validate_bars(bars)


def test_resample_aggregates_correctly():
    bars = synthetic_bars(48, freq="1h", start="2024-01-08")
    daily = resample(bars, "1D")
    assert len(daily) == 2
    assert daily["open"].iloc[0] == bars["open"].iloc[0]
    assert daily["close"].iloc[0] == bars["close"].iloc[23]
    assert daily["high"].iloc[0] == bars["high"].iloc[:24].max()
    assert daily["low"].iloc[0] == bars["low"].iloc[:24].min()


def test_resample_does_not_invent_bars_in_gaps():
    # Drop the middle of the series, as a weekend would.
    bars = synthetic_bars(72, freq="1h", start="2024-01-08")
    with_gap = pd.concat([bars.iloc[:12], bars.iloc[60:]])
    hourly = resample(with_gap, "1h")
    assert len(hourly) == len(with_gap)
    # Empty periods are dropped, not forward-filled into fake flat bars.
    assert not hourly.index.to_series().diff().eq(pd.Timedelta("1h")).all()
