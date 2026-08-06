"""What honest validation does to a strategy tuned on data with no edge.

Run: ``python examples/walk_forward.py``

The data is a driftless random walk -- there is nothing in it to find. The
parameter search will find something anyway. That is the entire lesson.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from fxbot import (
    CostModel,
    expected_max_sharpe_under_null,
    get_instrument,
    run_backtest,
    sharpe_standard_error,
    summarise,
    synthetic_bars,
    walk_forward,
)
from fxbot.strategy import Strategy

EURUSD = get_instrument("EUR/USD")
COSTS = CostModel(spread_pips=0.8, commission_per_million=60.0)

GRID = {"fast": [5, 10, 20, 40], "slow": [50, 100, 200]}


class MACross(Strategy):
    name = "ma-cross"

    def __init__(self, fast: int = 10, slow: int = 50, units: float = 10_000):
        self.fast, self.slow, self.units = fast, slow, units

    def prepare(self, bars: pd.DataFrame) -> pd.DataFrame:
        close = bars["close"]
        return pd.DataFrame(
            {
                "fast": close.rolling(self.fast).mean(),
                "slow": close.rolling(self.slow).mean(),
            },
            index=bars.index,
        )

    def on_bar(self, ctx) -> float:
        fast, slow = ctx.features["fast"], ctx.features["slow"]
        if pd.isna(fast) or pd.isna(slow):
            return 0.0
        return self.units if fast > slow else -self.units


def main() -> None:
    bars = synthetic_bars(24 * 365 * 3, freq="1h", seed=2024)
    years = (bars.index[-1] - bars.index[0]).days / 365.25
    print(f"{len(bars):,} bars of pure noise, {years:.1f} years. No edge exists here.\n")

    # --- 1. The mistake: search the whole sample, report the winner ----------
    best_score, best_params = -np.inf, {}
    for fast in GRID["fast"]:
        for slow in GRID["slow"]:
            stats = summarise(
                run_backtest(bars, EURUSD, MACross(fast, slow), costs=COSTS)
            )
            if stats.sharpe > best_score:
                best_score, best_params = stats.sharpe, {"fast": fast, "slow": slow}

    n_trials = len(GRID["fast"]) * len(GRID["slow"])
    luck = expected_max_sharpe_under_null(n_trials, years)
    print("=" * 66)
    print("1. Tuned and reported on the same data (what not to do)")
    print("=" * 66)
    print(f"  best parameters      {best_params}")
    print(f"  in-sample Sharpe     {best_score:.2f}")
    print(f"  luck threshold       {luck:.2f}   "
          f"(best of {n_trials} worthless strategies over {years:.1f}y)")
    print(
        f"  -> {'BEATS' if best_score > luck else 'does not beat'} what pure chance "
        "would have produced."
    )

    # --- 2. Walk-forward: tune on the past, score on the future --------------
    result = walk_forward(
        bars,
        EURUSD,
        MACross,
        param_grid=GRID,
        costs=COSTS,
        n_folds=5,
        warmup_bars=400,
    )
    print("\n" + "=" * 66)
    print("2. Walk-forward (what to do)")
    print("=" * 66)
    print(result.report())

    # --- 3. How much data would settle it? ----------------------------------
    print("\n" + "=" * 66)
    print("3. Sample size needed to distinguish a real edge from luck")
    print("=" * 66)
    print(f"  {'true Sharpe':>12}  {'years for 2-sigma':>18}")
    for true_sharpe in (0.5, 1.0, 1.5, 2.0):
        needed = (2.0 / true_sharpe) ** 2
        print(f"  {true_sharpe:>12.1f}  {needed:>18.1f}")
    print(
        f"\n  One year of data has a Sharpe error bar of "
        f"+/-{sharpe_standard_error(1.0):.2f}. A strategy that truly earns a\n"
        "  Sharpe of 0.5 needs about 16 years before you can tell it apart from\n"
        "  nothing. This is why 'it worked in backtest' is such a weak claim, and\n"
        "  why live results take so long to interpret."
    )


if __name__ == "__main__":
    main()
