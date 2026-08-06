"""Look-ahead detection.

Look-ahead bias is the defining failure of retail backtesting, and it rarely
looks like cheating -- it looks like ``rolling(20, center=True)``, or an
indicator normalised by the whole series' standard deviation, or a
``shift(-1)`` written when ``shift(1)`` was meant.

The check here is behavioural, not a code inspection. Take a cut point `k`,
**replace every bar from `k` onwards with different prices**, and re-run. The
positions held at bars `0..k` were decided using only bars `0..k-1`, so a causal
strategy must produce exactly the same ones. Any difference means information
from bar `k` or later reached a decision made before it existed.

The boundary is deliberate. Comparing up to and including bar `k` while
perturbing from `k` is what catches a one-step leak: the decision at bar `k-1`
is filled at bar `k`, and a ``shift(-1)`` strategy reads bar `k`'s close to make
it. Merely truncating the series would miss that entirely, because the leaked
value sits just inside the surviving data.

No finite test proves causality. This one catches every leak that changes
behaviour on real data, which is the only kind that inflates a backtest.
"""

from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

from .backtest import run_backtest
from .costs import CostModel
from .data import OHLC, validate_bars
from .instruments import Instrument
from .strategy import Strategy


class LookAheadError(AssertionError):
    """Raised when a strategy's past behaviour depends on future bars."""


def perturb_future(bars: pd.DataFrame, k: int, amplitude: float = 0.02) -> pd.DataFrame:
    """Return a copy of `bars` with every bar from `k` onwards priced differently.

    Each affected bar is scaled by a factor combining two components, because
    the two families of look-ahead respond to different things:

    * an **alternating** part, which reverses the bar-to-bar direction and so
      flips any signal reading the next bar's move;
    * a **level shift**, which moves the mean and dispersion of the series and
      so disturbs anything normalised against whole-sample statistics.

    An alternating term alone leaves the sample mean almost untouched, and a
    z-score peeker sails straight through it. Scaling whole bars keeps the
    within-bar OHLC relationships intact, so the result is still a valid frame.
    """
    if not 0 < k < len(bars):
        raise ValueError(f"cut point {k} out of range for {len(bars)} bars")
    out = bars.copy()
    tail = np.arange(len(bars) - k)
    alternating = np.where(tail % 2 == 0, 1.0, -1.0)
    factors = 1.0 + amplitude * (1.5 + alternating)
    for column in OHLC:
        out.iloc[k:, out.columns.get_loc(column)] = (
            bars[column].to_numpy()[k:] * factors
        )
    return validate_bars(out)


def assert_causal(
    strategy_factory: Callable[[], Strategy],
    bars: pd.DataFrame,
    instrument: Instrument,
    cut_points: tuple[float, ...] = (0.3, 0.5, 0.7, 0.9),
    costs: CostModel | None = None,
    amplitude: float = 0.02,
) -> None:
    """Assert that `strategy_factory`'s decisions do not depend on future bars.

    A factory is required rather than an instance because strategies may carry
    internal state; each run must start clean or the comparison is meaningless.

    Raises:
        LookAheadError: if any position before the cut changes when the bars
            after the cut change.
    """
    n = len(bars)
    if n < 20:
        raise ValueError("need at least 20 bars for a meaningful causality check")

    baseline = run_backtest(bars, instrument, strategy_factory(), costs=costs)
    baseline_positions = baseline.position.to_numpy()

    for fraction in cut_points:
        k = int(n * fraction)
        if not 0 < k < n:
            continue
        altered = run_backtest(
            perturb_future(bars, k, amplitude),
            instrument,
            strategy_factory(),
            costs=costs,
        )
        got = altered.position.to_numpy()[: k + 1]
        expected = baseline_positions[: k + 1]
        same = np.isclose(got, expected, rtol=0, atol=1e-9)
        if not same.all():
            first = int(np.argmax(~same))
            raise LookAheadError(
                f"{strategy_factory().name}: the position at bar {first} "
                f"({bars.index[first]}) changed from {expected[first]:g} to "
                f"{got[first]:g} when bars from index {k} onwards were altered. "
                "That decision was made before those bars existed, so something "
                "in prepare() or on_bar() is reading ahead."
            )
