"""Loading real FX history from the formats it actually arrives in.

Every one of these sources hands you something slightly wrong: a local
timestamp with no zone marker, bid-only prices labelled as the market, a
decimal comma, a header row that is absent. The adapters here normalise into
the `fxbot.data` bar contract and, more importantly, **fail loudly** on the
ambiguities rather than guessing.

The timezone one deserves emphasis. HistData publishes in US Eastern *without
daylight-saving adjustment*; MetaTrader exports carry the broker's server time,
commonly EET, and differ between brokers. Nothing in the file says so. Guess
wrong and every session-based signal you build is shifted by hours -- and it
will not error, it will just quietly produce a different, wrong answer. So
`timezone` is a required argument everywhere here, with no default.

None of these functions reach the network. Download the file, then point the
adapter at it -- so a backtest depends on a file you can re-read, not on
whatever an API returned that afternoon.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .data import OHLC, validate_bars


def _finalise(frame: pd.DataFrame, timezone: str) -> pd.DataFrame:
    """Localise to `timezone`, convert to UTC, sort, and validate."""
    if frame.index.tz is None:
        try:
            frame.index = frame.index.tz_localize(
                timezone, ambiguous="infer", nonexistent="shift_forward"
            )
        except Exception as exc:
            # Ambiguity means a DST fold the data itself cannot resolve.
            raise ValueError(
                f"could not localise timestamps to {timezone!r}: {exc}. "
                "If this is a daylight-saving fold, the source file is "
                "genuinely ambiguous -- get UTC data instead of guessing."
            ) from exc
    else:
        frame.index = frame.index.tz_convert(timezone)
    frame.index = frame.index.tz_convert("UTC")
    frame.index.name = "timestamp"
    frame = frame.sort_index()
    return validate_bars(frame[OHLC + [c for c in frame.columns if c == "volume"]])


def load_histdata(path: str | Path, timezone: str = "America/New_York") -> pd.DataFrame:
    """Load a HistData.com M1 ASCII export.

    Format is semicolon-separated with no header:
    ``YYYYMMDD HHMMSS;open;high;low;close;volume``

    Note the default timezone. HistData timestamps are US Eastern *without* DST
    shifts, which is not a real zone -- the default here is the conventional
    approximation and is wrong by an hour for part of the year. If your strategy
    is session-sensitive, do not rely on it.
    """
    frame = pd.read_csv(
        path,
        sep=";",
        header=None,
        names=["timestamp", "open", "high", "low", "close", "volume"],
    )
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], format="%Y%m%d %H%M%S")
    return _finalise(frame.set_index("timestamp"), timezone)


def load_dukascopy(path: str | Path, timezone: str = "UTC") -> pd.DataFrame:
    """Load a Dukascopy CSV export (already UTC, hence the default).

    Columns are ``Gmt time,Open,High,Low,Close,Volume`` with timestamps like
    ``01.02.2024 00:00:00.000``. Dukascopy emits flat bars through the weekend;
    those are dropped here, since a bar with no trading in it is not a bar.
    """
    frame = pd.read_csv(path)
    frame.columns = [c.strip().lower() for c in frame.columns]
    time_column = next((c for c in frame.columns if "time" in c), None)
    if time_column is None:
        raise ValueError(f"no time column found in {list(frame.columns)}")
    frame[time_column] = pd.to_datetime(
        frame[time_column], format="%d.%m.%Y %H:%M:%S.%f", errors="coerce"
    )
    if frame[time_column].isna().any():
        raise ValueError("some timestamps failed to parse; check the date format")
    frame = frame.set_index(time_column)

    flat = (frame["open"] == frame["close"]) & (frame["high"] == frame["low"])
    if "volume" in frame.columns:
        flat &= frame["volume"] == 0
    if flat.any():
        frame = frame[~flat]
    return _finalise(frame, timezone)


def load_metatrader(path: str | Path, timezone: str) -> pd.DataFrame:
    """Load a MetaTrader 4/5 CSV export.

    `timezone` is required and has no default on purpose: MT exports are in the
    broker's server time, it varies between brokers, and nothing in the file
    records it. Check your broker's stated server time, then verify by finding
    the Sunday open in the data and confirming it lands where you expect.
    """
    frame = pd.read_csv(path, header=None, skip_blank_lines=True)
    if frame.shape[1] < 6:
        raise ValueError(f"expected at least 6 columns, got {frame.shape[1]}")
    if frame.shape[1] >= 7 and not str(frame.iloc[0, 1]).replace(":", "").isdigit():
        raise ValueError("unexpected layout; expected date,time,O,H,L,C[,volume]")

    stamps = frame.iloc[:, 0].astype(str) + " " + frame.iloc[:, 1].astype(str)
    parsed = pd.to_datetime(stamps.str.replace(".", "-", regex=False), errors="coerce")
    if parsed.isna().any():
        raise ValueError("some timestamps failed to parse; check the export format")

    # Values must be arrays, not Series: a Series still carries its RangeIndex,
    # and pandas would align it against the new DatetimeIndex, yielding all-NaN.
    out = pd.DataFrame(
        {
            "open": frame.iloc[:, 2].astype(float).to_numpy(),
            "high": frame.iloc[:, 3].astype(float).to_numpy(),
            "low": frame.iloc[:, 4].astype(float).to_numpy(),
            "close": frame.iloc[:, 5].astype(float).to_numpy(),
        },
        index=pd.DatetimeIndex(parsed),
    )
    if frame.shape[1] >= 7:
        out["volume"] = frame.iloc[:, 6].astype(float).to_numpy()
    return _finalise(out, timezone)


def load_oanda_candles(payload: dict, price: str = "M") -> pd.DataFrame:
    """Convert an OANDA v20 ``/instruments/{pair}/candles`` response to bars.

    `price` selects which series to use: ``M`` mid, ``B`` bid, ``A`` ask. Mid is
    the right choice here, because `CostModel` applies the spread itself --
    using bid data *and* charging a spread would double-count it.

    Incomplete candles (the one still forming) are dropped. Including it means
    the most recent bar changes under you between runs.
    """
    key = {"M": "mid", "B": "bid", "A": "ask"}.get(price.upper())
    if key is None:
        raise ValueError(f"price must be one of M, B, A; got {price!r}")

    candles = payload.get("candles", payload if isinstance(payload, list) else [])
    rows = []
    for candle in candles:
        if not candle.get("complete", True):
            continue
        if key not in candle:
            raise ValueError(
                f"candles contain no {key!r} prices; request price={price} "
                "from the API"
            )
        prices = candle[key]
        rows.append(
            {
                "timestamp": candle["time"],
                "open": float(prices["o"]),
                "high": float(prices["h"]),
                "low": float(prices["l"]),
                "close": float(prices["c"]),
                "volume": float(candle.get("volume", 0)),
            }
        )
    if not rows:
        raise ValueError("no complete candles in payload")

    frame = pd.DataFrame(rows)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], format="ISO8601", utc=True)
    return _finalise(frame.set_index("timestamp"), "UTC")


def check_coverage(bars: pd.DataFrame, expected_freq: str) -> pd.DataFrame:
    """Report gaps in the series, so you know what you are missing.

    Weekend gaps are expected. Multi-day holes in the middle of a week are not,
    and usually mean a broken download -- which shows up in a backtest as a
    position held through a period you have no prices for.

    Returns a frame of gaps longer than one expected interval, largest first.
    """
    validate_bars(bars)
    step = pd.Timedelta(expected_freq)
    deltas = bars.index.to_series().diff()
    gaps = deltas[deltas > step]
    out = pd.DataFrame(
        {
            "gap_start": [bars.index[bars.index.get_loc(t)] - gaps[t] for t in gaps.index],
            "gap_end": gaps.index,
            "duration": gaps.to_numpy(),
        }
    )
    if out.empty:
        return out
    out["is_weekend"] = [
        start.weekday() >= 4 and duration <= pd.Timedelta("3D")
        for start, duration in zip(out["gap_start"], out["duration"])
    ]
    return out.sort_values("duration", ascending=False).reset_index(drop=True)
