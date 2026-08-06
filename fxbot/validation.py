"""Walk-forward validation, and the arithmetic of how easily you fool yourself.

Fitting parameters and reporting the fitted result is not a test. Whatever you
tune -- window lengths, thresholds, session filters -- some combination will fit
the noise in your sample, and the more combinations you try the better that fit
gets. This module exists to separate "worked on data it was tuned on" from
"worked on data it had never seen".

The design:

* **Split chronologically.** Train on a window, test on the window immediately
  after it, then roll forward. Never shuffle -- random splits let a model train
  on Thursday to predict Wednesday.
* **Refit each fold.** Parameters are chosen on training data alone, then
  applied unchanged to the next test window. That is what live trading looks
  like: decide, then find out.
* **Stitch the test windows.** Their concatenated equity is the only result
  worth quoting. Everything in-sample is a fitting diagnostic.
* **Count the trials.** `expected_max_sharpe_under_null` says what the best
  Sharpe from a grid of *N* strategies with no edge whatsoever would look like.
  Compare against it before believing anything. Searching 100 parameter sets
  over two years of data, pure luck alone produces a best in-sample Sharpe near
  1.8 -- a number most people would trade.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Sequence

import numpy as np
import pandas as pd

from .backtest import BacktestResult, run_backtest
from .costs import CostModel
from .instruments import Instrument
from .metrics import Summary, summarise
from .strategy import Strategy

EULER_MASCHERONI = 0.5772156649015329


@dataclass(frozen=True)
class Fold:
    """One train/test split, as positional bar indices (half-open ends)."""

    train_start: int
    train_end: int
    test_start: int
    test_end: int

    def __post_init__(self) -> None:
        if not (self.train_start < self.train_end <= self.test_start < self.test_end):
            raise ValueError(
                "fold must satisfy train_start < train_end <= test_start < test_end; "
                f"got {self}"
            )

    @property
    def train_length(self) -> int:
        return self.train_end - self.train_start

    @property
    def test_length(self) -> int:
        return self.test_end - self.test_start


def make_folds(
    n_bars: int,
    n_folds: int = 5,
    test_fraction: float = 0.2,
    anchored: bool = False,
) -> list[Fold]:
    """Chronological folds covering the tail of the series.

    Args:
        n_bars: Length of the bar series.
        n_folds: How many train/test splits.
        test_fraction: Test window size, as a fraction of the per-fold span.
        anchored: If True the training window expands from bar 0 each fold
            (more data, but the oldest regime never drops out). If False it
            rolls at fixed length, which adapts to regime change but trains on
            less. Neither is obviously right; run both and distrust a strategy
            that only survives one.
    """
    if n_folds < 1:
        raise ValueError("need at least one fold")
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be in (0, 1)")

    test_len = int(n_bars * test_fraction / n_folds)
    if test_len < 2:
        raise ValueError(
            f"{n_bars} bars split {n_folds} ways gives test windows of "
            f"{test_len} bars; use fewer folds or more data"
        )

    total_test = test_len * n_folds
    first_train_end = n_bars - total_test
    if first_train_end < test_len:
        raise ValueError("not enough bars left for training; reduce n_folds")

    folds = []
    for i in range(n_folds):
        train_end = first_train_end + i * test_len
        train_start = 0 if anchored else max(0, train_end - first_train_end)
        folds.append(
            Fold(
                train_start=train_start,
                train_end=train_end,
                test_start=train_end,
                test_end=train_end + test_len,
            )
        )
    return folds


def expected_max_sharpe_under_null(n_trials: int, years: float) -> float:
    """Best annualised Sharpe you would expect from `n_trials` worthless strategies.

    A Sharpe estimate over `years` of data has a standard error of roughly
    ``sqrt(1/years)`` when the true Sharpe is zero. Take the maximum over
    `n_trials` independent draws and you get the number below -- the score to
    beat before a backtest is evidence of anything.

    Uses the standard approximation to the expected maximum of `n` standard
    normals (Bailey & Lopez de Prado's deflated-Sharpe construction). Trials are
    assumed independent, which they are not for a parameter grid -- neighbouring
    parameters are correlated -- so this *overstates* the threshold somewhat.
    Treat it as an order of magnitude, not a decision boundary.
    """
    if n_trials < 1:
        raise ValueError("n_trials must be >= 1")
    if years <= 0:
        raise ValueError("years must be positive")
    if n_trials == 1:
        return 0.0

    from statistics import NormalDist

    normal = NormalDist()
    expected_max = (1 - EULER_MASCHERONI) * normal.inv_cdf(
        1 - 1.0 / n_trials
    ) + EULER_MASCHERONI * normal.inv_cdf(1 - 1.0 / (n_trials * math.e))
    return expected_max * math.sqrt(1.0 / years)


def sharpe_standard_error(years: float, sharpe: float = 0.0) -> float:
    """Standard error of an annualised Sharpe estimated over `years` of data.

    Uses the usual asymptotic result, ``sqrt((1 + SR^2/2) / T)`` with `T` in
    years. The dominant term is ``1/sqrt(years)``, which is brutal at the sample
    sizes retail backtests actually run on: three months of data gives a
    standard error of 2.0, so a measured Sharpe of 2 is one standard error from
    zero. Two years gives 0.7.

    This is the error bar on a *single* strategy measured once. If you searched
    a parameter grid, `expected_max_sharpe_under_null` is the relevant
    comparison instead, and it is larger.
    """
    if years <= 0:
        raise ValueError("years must be positive")
    return math.sqrt((1.0 + 0.5 * sharpe**2) / years)


def expand_grid(param_grid: dict[str, Sequence[Any]]) -> list[dict[str, Any]]:
    """Every combination in a parameter grid, as a list of kwargs dicts."""
    if not param_grid:
        return [{}]
    keys = list(param_grid)
    return [dict(zip(keys, values)) for values in itertools.product(*param_grid.values())]


@dataclass
class FoldResult:
    fold: Fold
    params: dict[str, Any]
    train_score: float
    test_score: float
    test_summary: Summary
    test_equity: pd.Series
    test_trades: list = field(default_factory=list)


@dataclass
class WalkForwardResult:
    """Out-of-sample performance, plus the diagnostics that qualify it."""

    folds: list[FoldResult] = field(default_factory=list)
    oos_equity: pd.Series = field(default_factory=lambda: pd.Series(dtype=float))
    oos_summary: Summary | None = None
    n_trials_per_fold: int = 0
    initial_equity: float = 0.0

    @property
    def mean_train_score(self) -> float:
        return float(np.mean([f.train_score for f in self.folds])) if self.folds else 0.0

    @property
    def mean_test_score(self) -> float:
        return float(np.mean([f.test_score for f in self.folds])) if self.folds else 0.0

    @property
    def degradation(self) -> float:
        """In-sample score minus out-of-sample score, averaged over folds.

        Some positive degradation is normal. A lot of it means the search fitted
        noise. Degradation that swallows the entire in-sample score means the
        strategy has nothing.
        """
        return self.mean_train_score - self.mean_test_score

    @property
    def parameter_stability(self) -> dict[str, int]:
        """Distinct values each parameter took across folds.

        If the best window length is 20 on one fold and 95 on the next, the
        search is not finding a stable property of the market -- it is finding
        whichever value happened to fit that stretch of noise.
        """
        if not self.folds:
            return {}
        return {
            key: len({f.params.get(key) for f in self.folds})
            for key in self.folds[0].params
        }

    @property
    def luck_threshold(self) -> float:
        """Best in-sample score a grid of worthless strategies would have produced."""
        if not self.folds:
            return 0.0
        years = sum(
            (f.test_equity.index[-1] - f.test_equity.index[0]).total_seconds()
            for f in self.folds
        ) / (365.25 * 24 * 3600)
        train_years = years * self.folds[0].fold.train_length / max(
            1, self.folds[0].fold.test_length
        )
        return expected_max_sharpe_under_null(self.n_trials_per_fold, train_years)

    def report(self) -> str:
        lines = [
            f"Walk-forward: {len(self.folds)} folds, "
            f"{self.n_trials_per_fold} parameter sets tried per fold",
            "",
            f"{'fold':>4}  {'train':>8}  {'test':>8}  params",
        ]
        for i, f in enumerate(self.folds):
            params = ", ".join(f"{k}={v}" for k, v in f.params.items())
            lines.append(
                f"{i:>4}  {f.train_score:>8.2f}  {f.test_score:>8.2f}  {params}"
            )
        lines += [
            "",
            f"mean in-sample score      {self.mean_train_score:>8.2f}",
            f"mean out-of-sample score  {self.mean_test_score:>8.2f}",
            f"degradation               {self.degradation:>8.2f}",
            f"luck threshold            {self.luck_threshold:>8.2f}"
            "   (best in-sample score expected from no edge at all)",
            "",
            "parameter stability (distinct values chosen across folds):",
        ]
        for key, count in self.parameter_stability.items():
            verdict = "stable" if count == 1 else f"{count} different values"
            lines.append(f"  {key:<20} {verdict}")
        if self.oos_summary is not None:
            oos = self.oos_summary
            error = sharpe_standard_error(oos.years, oos.sharpe)
            lines += ["", "Stitched out-of-sample equity:", str(oos), ""]
            lines.append(
                f"out-of-sample Sharpe      {oos.sharpe:>8.2f}  +/- {error:.2f}"
                " (one standard error)"
            )
            if abs(oos.sharpe) < 2 * error:
                lines.append(
                    "  -> within two standard errors of zero: this result is "
                    "indistinguishable from no edge at all."
                )
            lines.append(
                f"  {oos.years:.2f} years out of sample. To separate a Sharpe of "
                f"{max(abs(oos.sharpe), 0.5):.1f} from luck you need roughly "
                f"{(2.0 / max(abs(oos.sharpe), 0.5)) ** 2:.1f} years."
            )
        return "\n".join(lines)


def walk_forward(
    bars: pd.DataFrame,
    instrument: Instrument,
    strategy_factory: Callable[..., Strategy],
    param_grid: dict[str, Sequence[Any]] | None = None,
    costs: CostModel | None = None,
    folds: Iterable[Fold] | None = None,
    n_folds: int = 5,
    initial_equity: float = 10_000.0,
    warmup_bars: int = 0,
    objective: Callable[[Summary], float] = lambda s: s.sharpe,
    anchored: bool = False,
) -> WalkForwardResult:
    """Fit on each training window, score on the untouched window after it.

    Args:
        strategy_factory: Called with a combination of `param_grid` values as
            keyword arguments; must return a fresh `Strategy` each time.
        param_grid: Values to search, e.g. ``{"fast": [10, 20], "slow": [50]}``.
            An empty grid just evaluates the default strategy out of sample.
        warmup_bars: Bars of history prepended to each test window so indicators
            are warm at its start. They are simulated but excluded from scoring.
            Without this every test window is scored partly on a strategy that
            has not yet formed an opinion, which understates it.
        objective: What the search maximises on the training window. Sharpe by
            default; use something drawdown-aware if that is what you care
            about, since the search optimises exactly what you ask for and
            nothing else.

    Returns:
        A `WalkForwardResult` whose `oos_equity` is the stitched out-of-sample
        curve -- the only number here worth quoting.
    """
    costs = costs or CostModel()
    combinations = expand_grid(dict(param_grid or {}))
    fold_list = list(folds) if folds is not None else make_folds(
        len(bars), n_folds=n_folds, anchored=anchored
    )

    results: list[FoldResult] = []
    running_equity = initial_equity
    oos_pieces: list[pd.Series] = []

    for fold in fold_list:
        train_bars = bars.iloc[fold.train_start : fold.train_end]

        best_params: dict[str, Any] = {}
        best_score = -np.inf
        for params in combinations:
            try:
                summary = summarise(
                    run_backtest(
                        train_bars,
                        instrument,
                        strategy_factory(**params),
                        costs=costs,
                        initial_equity=initial_equity,
                    )
                )
            except ValueError:
                continue
            score = objective(summary)
            if np.isfinite(score) and score > best_score:
                best_score, best_params = score, params

        if not np.isfinite(best_score):
            raise ValueError(
                f"no parameter set produced a usable score on fold {fold}; "
                "check the strategy and the objective"
            )

        # Score the test window, warmed up on bars the strategy already saw.
        run_start = max(0, fold.test_start - warmup_bars)
        test_bars = bars.iloc[run_start : fold.test_end]
        raw = run_backtest(
            test_bars,
            instrument,
            strategy_factory(**best_params),
            costs=costs,
            initial_equity=running_equity,
        )
        scored = raw.slice(bars.index[fold.test_start], bars.index[fold.test_end - 1])
        summary = summarise(scored)

        results.append(
            FoldResult(
                fold=fold,
                params=best_params,
                train_score=best_score,
                test_score=objective(summary),
                test_summary=summary,
                test_equity=scored.equity,
                test_trades=scored.trades,
            )
        )
        oos_pieces.append(scored.equity)
        running_equity = float(scored.equity.iloc[-1])

    stitched = pd.concat(oos_pieces)
    stitched = stitched[~stitched.index.duplicated(keep="first")].sort_index()
    oos_trades = [trade for fold_result in results for trade in fold_result.test_trades]
    oos_result = BacktestResult(
        equity=stitched,
        position=pd.Series(0.0, index=stitched.index),
        trades=oos_trades,
        total_commission=sum(t.commission for t in oos_trades),
        total_swap=sum(t.swap for t in oos_trades),
        total_spread_cost=sum(t.spread_cost for t in oos_trades),
        initial_equity=initial_equity,
    )

    return WalkForwardResult(
        folds=results,
        oos_equity=stitched,
        oos_summary=summarise(oos_result),
        n_trials_per_fold=len(combinations),
        initial_equity=initial_equity,
    )
