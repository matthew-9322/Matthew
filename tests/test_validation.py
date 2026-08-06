"""Walk-forward tests.

The load-bearing one is `test_grid_search_on_noise_does_not_survive_out_of_sample`:
searching parameters on data with no edge must look good in-sample and fall
apart out of sample. If it did not, the split would not be doing anything.
"""

import numpy as np
import pandas as pd
import pytest

from fxbot import CostModel, get_instrument, synthetic_bars
from fxbot.strategy import Strategy
from fxbot.validation import (
    Fold,
    sharpe_standard_error,
    expand_grid,
    expected_max_sharpe_under_null,
    make_folds,
    walk_forward,
)

EURUSD = get_instrument("EUR/USD")


class MACross(Strategy):
    name = "ma-cross"

    def __init__(self, fast: int = 10, slow: int = 50, units: float = 10_000):
        self.fast, self.slow, self.units = fast, slow, units

    def prepare(self, bars):
        close = bars["close"]
        return pd.DataFrame(
            {
                "fast": close.rolling(self.fast).mean(),
                "slow": close.rolling(self.slow).mean(),
            },
            index=bars.index,
        )

    def on_bar(self, ctx):
        fast, slow = ctx.features["fast"], ctx.features["slow"]
        if pd.isna(fast) or pd.isna(slow):
            return 0.0
        return self.units if fast > slow else -self.units


# --- fold construction -------------------------------------------------------


def test_folds_are_chronological_and_never_train_on_the_test_window():
    for fold in make_folds(2_000, n_folds=5):
        assert fold.train_end <= fold.test_start, "training must end before testing"
        assert fold.train_start < fold.train_end < fold.test_end


def test_test_windows_do_not_overlap_and_move_forward():
    folds = make_folds(2_000, n_folds=5)
    for earlier, later in zip(folds, folds[1:]):
        assert earlier.test_end <= later.test_start
        assert later.test_start > earlier.test_start


def test_anchored_folds_grow_and_rolling_folds_do_not():
    anchored = make_folds(2_000, n_folds=4, anchored=True)
    rolling = make_folds(2_000, n_folds=4, anchored=False)
    assert all(f.train_start == 0 for f in anchored)
    assert [f.train_length for f in anchored] == sorted(
        f.train_length for f in anchored
    )
    assert len({f.train_length for f in rolling}) == 1


def test_backwards_folds_are_rejected():
    with pytest.raises(ValueError, match="train_start < train_end"):
        Fold(train_start=100, train_end=50, test_start=200, test_end=300)
    with pytest.raises(ValueError, match="train_start < train_end"):
        Fold(train_start=0, train_end=100, test_start=50, test_end=150)


def test_too_little_data_is_refused_rather_than_split_uselessly():
    with pytest.raises(ValueError, match="use fewer folds or more data"):
        make_folds(50, n_folds=10)


# --- multiple testing --------------------------------------------------------


def test_luck_threshold_rises_with_the_number_of_trials():
    over_two_years = [expected_max_sharpe_under_null(n, 2.0) for n in (2, 10, 100, 1000)]
    assert over_two_years == sorted(over_two_years)
    assert expected_max_sharpe_under_null(1, 2.0) == 0.0


def test_luck_threshold_falls_as_the_sample_lengthens():
    assert expected_max_sharpe_under_null(100, 1.0) > expected_max_sharpe_under_null(
        100, 10.0
    )


def test_luck_threshold_is_high_enough_to_fool_people():
    # 100 parameter sets over two years: pure noise produces a best in-sample
    # Sharpe near 1.8, which most people would happily trade.
    assert 1.5 < expected_max_sharpe_under_null(100, 2.0) < 2.1


def test_grid_expansion_covers_every_combination():
    grid = expand_grid({"fast": [5, 10], "slow": [50, 100, 200]})
    assert len(grid) == 6
    assert {"fast": 10, "slow": 200} in grid
    assert expand_grid({}) == [{}]


# --- the point of the whole module -------------------------------------------


def test_grid_search_on_noise_does_not_survive_out_of_sample():
    """Searching parameters on data with no edge flatters itself in-sample.

    Asserted across many independent series rather than one, because that is
    the only form in which the claim is true. On any single run the test
    windows are short enough that their Sharpe is mostly noise, and
    out-of-sample beats in-sample perfectly often -- which is the same reason a
    single good backtest is not evidence of anything.
    """
    degradations = []
    for seed in range(12):
        bars = synthetic_bars(4_000, seed=1_000 + seed)
        result = walk_forward(
            bars,
            EURUSD,
            MACross,
            param_grid={"fast": [5, 20], "slow": [50, 100, 200]},
            costs=CostModel(spread_pips=0.8),
            n_folds=3,
            warmup_bars=200,
        )
        assert result.n_trials_per_fold == 6
        degradations.append(result.degradation)

    mean_degradation = float(np.mean(degradations))
    assert mean_degradation > 0, (
        "averaged over independent series, in-sample search should beat "
        f"out-of-sample; got {mean_degradation:.2f}"
    )
    # And it should not be unanimous -- if every run degraded, the test windows
    # would be long enough to be reliable, which at this size they are not.
    assert any(d < 0 for d in degradations)


def test_out_of_sample_equity_is_stitched_in_order():
    bars = synthetic_bars(8_000, seed=4)
    result = walk_forward(
        bars, EURUSD, MACross, param_grid={"fast": [10, 20]}, n_folds=3, warmup_bars=100
    )
    assert result.oos_equity.index.is_monotonic_increasing
    assert not result.oos_equity.index.has_duplicates
    # Each fold picks up where the previous one left off.
    for earlier, later in zip(result.folds, result.folds[1:]):
        assert earlier.test_equity.index[-1] < later.test_equity.index[0]


def test_scoring_excludes_the_warmup_prefix():
    bars = synthetic_bars(6_000, seed=8)
    result = walk_forward(
        bars, EURUSD, MACross, param_grid={"fast": [10]}, n_folds=3, warmup_bars=300
    )
    for fold_result in result.folds:
        fold = fold_result.fold
        assert fold_result.test_equity.index[0] == bars.index[fold.test_start]
        assert fold_result.test_equity.index[-1] == bars.index[fold.test_end - 1]


def test_parameter_instability_is_visible():
    bars = synthetic_bars(10_000, seed=21)
    result = walk_forward(
        bars,
        EURUSD,
        MACross,
        param_grid={"fast": [5, 10, 20, 40], "slow": [50, 100, 200]},
        n_folds=4,
        warmup_bars=200,
    )
    stability = result.parameter_stability
    assert set(stability) == {"fast", "slow"}
    # On noise the "best" parameters have no reason to agree across folds.
    assert max(stability.values()) > 1


def test_an_empty_grid_just_evaluates_the_defaults():
    bars = synthetic_bars(4_000, seed=2)
    result = walk_forward(bars, EURUSD, MACross, n_folds=2, warmup_bars=100)
    assert result.n_trials_per_fold == 1
    assert all(f.params == {} for f in result.folds)


def test_report_surfaces_the_diagnostics():
    bars = synthetic_bars(6_000, seed=13)
    result = walk_forward(
        bars, EURUSD, MACross, param_grid={"fast": [10, 20]}, n_folds=3, warmup_bars=100
    )
    text = result.report()
    for expected in ("out-of-sample", "degradation", "luck threshold", "stability"):
        assert expected in text


def test_a_custom_objective_is_what_gets_optimised():
    bars = synthetic_bars(6_000, seed=6)
    calls = []

    def fewest_drawdowns(summary):
        calls.append(summary)
        return -summary.max_drawdown

    result = walk_forward(
        bars,
        EURUSD,
        MACross,
        param_grid={"fast": [5, 20]},
        n_folds=2,
        warmup_bars=100,
        objective=fewest_drawdowns,
    )
    assert calls, "objective should have been consulted"
    assert all(f.train_score <= 0 for f in result.folds)


def test_sharpe_error_bar_shrinks_with_more_data():
    assert sharpe_standard_error(0.25) > sharpe_standard_error(2.0)
    assert sharpe_standard_error(0.25) == pytest.approx(2.0, abs=0.01)
    assert sharpe_standard_error(2.0) == pytest.approx(0.707, abs=0.01)


def test_sharpe_error_bar_matches_observed_spread_on_noise():
    """The theoretical error bar should predict the actual scatter.

    If it does not, the error bar is decorative. Here a short out-of-sample
    window on data with no edge should scatter by roughly 1/sqrt(years).
    """
    sharpes = []
    for seed in range(20):
        bars = synthetic_bars(6_000, seed=3_000 + seed)
        result = walk_forward(
            bars,
            EURUSD,
            MACross,
            param_grid={"fast": [5, 20], "slow": [50, 100]},
            costs=CostModel(spread_pips=0.8),
            n_folds=3,
            warmup_bars=200,
        )
        sharpes.append(result.oos_summary.sharpe)

    observed = float(np.std(sharpes))
    predicted = sharpe_standard_error(result.oos_summary.years)
    assert 0.5 * predicted < observed < 2.0 * predicted, (
        f"observed scatter {observed:.2f} should be near predicted {predicted:.2f}"
    )
    # And the headline: an out-of-sample Sharpe of 2 is unremarkable here.
    assert max(sharpes) > 2.0


def test_report_flags_a_result_that_is_indistinguishable_from_noise():
    bars = synthetic_bars(6_000, seed=77)
    result = walk_forward(
        bars, EURUSD, MACross, param_grid={"fast": [5, 20]}, n_folds=3, warmup_bars=200
    )
    text = result.report()
    assert "standard error" in text
    assert "years" in text


def test_out_of_sample_summary_reports_the_costs_actually_paid():
    bars = synthetic_bars(6_000, seed=31)
    result = walk_forward(
        bars,
        EURUSD,
        MACross,
        param_grid={"fast": [5, 20]},
        costs=CostModel(spread_pips=0.8, commission_per_million=60.0),
        n_folds=3,
        warmup_bars=200,
    )
    assert result.oos_summary.n_trades > 0
    assert result.oos_summary.total_costs > 0, "trades were made; costs cannot be zero"
    attributed = sum(
        t.spread_cost for f in result.folds for t in f.test_trades
    )
    assert attributed == pytest.approx(
        sum(f.test_summary.total_costs for f in result.folds)
        - sum(t.commission for f in result.folds for t in f.test_trades)
        + sum(t.swap for f in result.folds for t in f.test_trades),
        rel=1e-6,
    )
