"""The detector has to fire on real look-ahead and stay quiet otherwise.

Both halves matter. A leak detector that never fires is worthless, and one that
fires on honest strategies gets switched off.
"""

import pandas as pd
import pytest

from fxbot import (
    AlwaysLong,
    ChurnEveryBar,
    Flat,
    LookAheadError,
    Strategy,
    assert_causal,
    get_instrument,
    synthetic_bars,
)

EURUSD = get_instrument("EUR/USD")
BARS = synthetic_bars(600, seed=11)


class Momentum(Strategy):
    """Honest: compares the last two closes, both already in the past."""

    name = "momentum"

    def prepare(self, bars):
        return pd.DataFrame({"ret": bars["close"].pct_change()}, index=bars.index)

    def on_bar(self, ctx):
        ret = ctx.features["ret"]
        if pd.isna(ret):
            return 0.0
        return 10_000.0 if ret > 0 else -10_000.0


class RollingMean(Strategy):
    """Honest: a trailing window, which by construction cannot see forward."""

    name = "rolling-mean"

    def prepare(self, bars):
        return pd.DataFrame(
            {"sma": bars["close"].rolling(20).mean()}, index=bars.index
        )

    def on_bar(self, ctx):
        sma = ctx.features["sma"]
        if pd.isna(sma):
            return 0.0
        return 10_000.0 if ctx.close > sma else 0.0


class NextBarPeeker(Strategy):
    """Cheats by one bar -- the classic shift(-1), and nearly invisible in code."""

    name = "next-bar-peeker"

    def prepare(self, bars):
        return pd.DataFrame({"next": bars["close"].shift(-1)}, index=bars.index)

    def on_bar(self, ctx):
        nxt = ctx.features["next"]
        if pd.isna(nxt):
            return 0.0
        return 10_000.0 if nxt > ctx.close else -10_000.0


class WholeSeriesPeeker(Strategy):
    """Cheats globally by normalising against statistics of the entire sample."""

    name = "whole-series-peeker"

    def prepare(self, bars):
        return pd.DataFrame(
            {"z": (bars["close"] - bars["close"].mean()) / bars["close"].std()},
            index=bars.index,
        )

    def on_bar(self, ctx):
        return -10_000.0 if ctx.features["z"] > 0 else 10_000.0


class CentredWindowPeeker(Strategy):
    """Cheats subtly: a centred rolling window straddles the current bar."""

    name = "centred-window-peeker"

    def prepare(self, bars):
        return pd.DataFrame(
            {"smooth": bars["close"].rolling(21, center=True).mean()},
            index=bars.index,
        )

    def on_bar(self, ctx):
        smooth = ctx.features["smooth"]
        if pd.isna(smooth):
            return 0.0
        return 10_000.0 if ctx.close > smooth else -10_000.0


@pytest.mark.parametrize("factory", [Flat, AlwaysLong, ChurnEveryBar, Momentum, RollingMean])
def test_honest_strategies_pass(factory):
    assert_causal(factory, BARS, EURUSD)


@pytest.mark.parametrize(
    "factory", [NextBarPeeker, WholeSeriesPeeker, CentredWindowPeeker]
)
def test_peeking_strategies_are_caught(factory):
    with pytest.raises(LookAheadError, match="reading ahead"):
        assert_causal(factory, BARS, EURUSD)


def test_the_peeker_looks_spectacular_which_is_the_whole_problem():
    """A one-bar leak turns a random walk into a money printer. That is the tell.

    If a backtest shows this kind of curve, the strategy is not good -- the
    harness is broken. Worth seeing once so it is recognisable later.
    """
    from fxbot import CostModel, run_backtest, summarise

    costs = CostModel(spread_pips=1.0)
    honest = run_backtest(BARS, EURUSD, Momentum(), costs=costs)
    cheating = run_backtest(BARS, EURUSD, NextBarPeeker(), costs=costs)

    assert cheating.final_equity > honest.final_equity
    assert summarise(cheating).sharpe > 5.0  # implausible by construction
    assert summarise(honest).sharpe < summarise(cheating).sharpe


def test_detector_needs_enough_data_to_be_meaningful():
    with pytest.raises(ValueError, match="at least 20 bars"):
        assert_causal(Flat, BARS.iloc[:10], EURUSD)
