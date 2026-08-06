"""Loading and validating OHLC bar data.

Every bar frame in this project obeys the same contract, and `validate_bars`
is the only thing that decides whether a frame qualifies:

* a timezone-aware UTC ``DatetimeIndex``, strictly increasing, no duplicates
* columns ``open, high, low, close`` (``volume`` optional), all finite
* ``low <= min(open, close)`` and ``high >= max(open, close)`` on every bar

Timestamps label the bar's **open**. A bar stamped 09:00 on an H1 frame covers
09:00:00 to 09:59:59. This matters: get it backwards and every backtest you run
is shifted by one bar in the optimistic direction.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

OHLC = ["open", "high", "low", "close"]


class BarValidationError(ValueError):
    """Raised when a bar frame violates the contract above."""


def validate_bars(bars: pd.DataFrame) -> pd.DataFrame:
    """Check the bar contract, returning the frame unchanged if it holds."""
    missing = [c for c in OHLC if c not in bars.columns]
    if missing:
        raise BarValidationError(f"missing columns: {missing}")

    if not isinstance(bars.index, pd.DatetimeIndex):
        raise BarValidationError("index must be a DatetimeIndex")
    if bars.index.tz is None:
        raise BarValidationError("index must be timezone-aware (use UTC)")
    if str(bars.index.tz) != "UTC":
        raise BarValidationError(f"index must be UTC, got {bars.index.tz}")
    if not bars.index.is_monotonic_increasing:
        raise BarValidationError("index must be strictly increasing")
    if bars.index.has_duplicates:
        dupes = bars.index[bars.index.duplicated()][:5].tolist()
        raise BarValidationError(f"duplicate timestamps, e.g. {dupes}")

    if not bars[OHLC].notna().all().all():
        raise BarValidationError("OHLC contains NaN")
    finite = bars[OHLC].map(lambda v: float(v) == float(v) and abs(float(v)) != float("inf"))
    if not finite.all().all():
        raise BarValidationError("OHLC contains non-finite values")
    if (bars[OHLC] <= 0).any().any():
        raise BarValidationError("OHLC contains non-positive prices")

    body_low = bars[["open", "close"]].min(axis=1)
    body_high = bars[["open", "close"]].max(axis=1)
    if (bars["low"] > body_low + 1e-12).any():
        bad = bars.index[bars["low"] > body_low + 1e-12][:3].tolist()
        raise BarValidationError(f"low above open/close, e.g. {bad}")
    if (bars["high"] < body_high - 1e-12).any():
        bad = bars.index[bars["high"] < body_high - 1e-12][:3].tolist()
        raise BarValidationError(f"high below open/close, e.g. {bad}")

    return bars


def load_csv(path: str | Path, timestamp_column: str = "timestamp") -> pd.DataFrame:
    """Load bars from CSV.

    Timestamps are parsed as UTC. If your source is broker-local time (many are
    -- MetaTrader exports are typically the broker's server time, often EET),
    convert it to UTC *before* saving, and record which it was. A silent
    two-hour offset will quietly move trades across the session boundary.
    """
    frame = pd.read_csv(path)
    if timestamp_column not in frame.columns:
        raise BarValidationError(
            f"no {timestamp_column!r} column; found {list(frame.columns)}"
        )
    frame[timestamp_column] = pd.to_datetime(frame[timestamp_column], utc=True)
    frame = frame.set_index(timestamp_column).sort_index()
    frame.index.name = "timestamp"
    frame.columns = [c.lower() for c in frame.columns]
    return validate_bars(frame)


def resample(bars: pd.DataFrame, rule: str) -> pd.DataFrame:
    """Resample bars to a coarser timeframe.

    Empty periods -- weekends, holidays, thin hours -- are dropped rather than
    forward-filled. A synthetic flat bar in a gap is a fake trading opportunity,
    and strategies find them.
    """
    validate_bars(bars)
    agg: dict[str, str] = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
    }
    if "volume" in bars.columns:
        agg["volume"] = "sum"
    out = bars.resample(rule, label="left", closed="left").agg(agg).dropna(subset=OHLC)
    return validate_bars(out)


def synthetic_bars(
    n: int,
    start: str = "2024-01-01",
    freq: str = "1h",
    start_price: float = 1.1000,
    annual_vol: float = 0.07,
    drift: float = 0.0,
    seed: int = 0,
) -> pd.DataFrame:
    """A driftless-by-default random walk, for testing the machinery only.

    This exists so tests and examples have data without a network call. It is
    not a market: it has no autocorrelation, no volatility clustering, no
    sessions. A strategy that profits here has found a bug, not an edge.
    """
    import numpy as np

    rng = np.random.default_rng(seed)
    index = pd.date_range(start=start, periods=n, freq=freq, tz="UTC")
    per_bar_vol = annual_vol / (365 * 24) ** 0.5
    steps = rng.normal(loc=drift, scale=per_bar_vol, size=n)
    closes = start_price * np.exp(np.cumsum(steps))
    opens = np.concatenate([[start_price], closes[:-1]])
    noise = np.abs(rng.normal(scale=per_bar_vol / 2, size=n)) * closes
    highs = np.maximum(opens, closes) + noise
    lows = np.minimum(opens, closes) - noise
    return validate_bars(
        pd.DataFrame(
            {"open": opens, "high": highs, "low": lows, "close": closes}, index=index
        )
    )
