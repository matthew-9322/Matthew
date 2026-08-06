"""Demonstrates the controls this scaffolding exists to provide.

Run: ``python examples/run_backtest.py``

Nothing here is a trading strategy. The point is to show what honest accounting
does to a strategy with no edge, and what a look-ahead leak does to one that
also has no edge -- so the difference is recognisable in your own results.
"""

from __future__ import annotations

import pandas as pd

from fxbot import (
    ChurnEveryBar,
    CostModel,
    LookAheadError,
    Strategy,
    assert_causal,
    get_instrument,
    run_backtest,
    summarise,
    synthetic_bars,
)

EURUSD = get_instrument("EUR/USD")

# Roughly a retail raw-spread account on EUR/USD. Replace these with numbers
# read off your own broker's statements -- not their marketing page.
COSTS = CostModel(
    spread_pips=0.8,
    commission_per_million=60.0,
    swap_long_pips_per_day=-0.15,
    swap_short_pips_per_day=0.02,
)


class MovingAverageCross(Strategy):
    """A textbook fast/slow crossover. Included because it is the strategy
    everyone writes first, and seeing it fail honestly is worth more than
    reading that it will."""

    name = "ma-cross"

    def __init__(self, fast: int = 20, slow: int = 100, units: float = 10_000):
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


class TomorrowsClose(Strategy):
    """Deliberately broken: reads the next bar. Shown for its equity curve."""

    name = "tomorrows-close"

    def prepare(self, bars: pd.DataFrame) -> pd.DataFrame:
        return pd.DataFrame({"next": bars["close"].shift(-1)}, index=bars.index)

    def on_bar(self, ctx) -> float:
        nxt = ctx.features["next"]
        if pd.isna(nxt):
            return 0.0
        return 10_000.0 if nxt > ctx.close else -10_000.0


def report(title: str, strategy: Strategy, bars: pd.DataFrame, costs: CostModel):
    result = run_backtest(bars, EURUSD, strategy, costs=costs, initial_equity=10_000)
    print(f"\n{'=' * 62}\n{title}\n{'=' * 62}")
    print(summarise(result))
    return result


def main() -> None:
    # Two years of hourly bars from a driftless random walk. There is no edge
    # in this data to find -- that is exactly why it is a good control.
    bars = synthetic_bars(24 * 365 * 2, freq="1h", seed=42)
    print(f"{len(bars):,} bars, {bars.index[0].date()} to {bars.index[-1].date()}")

    report("1. Moving average cross, zero costs", MovingAverageCross(), bars, CostModel())
    report("2. The same strategy, real costs", MovingAverageCross(), bars, COSTS)
    report("3. Churning every bar (pure cost)", ChurnEveryBar(10_000), bars, COSTS)
    report("4. Peeking one bar ahead (broken)", TomorrowsClose(), bars, COSTS)

    print(f"\n{'=' * 62}\nLook-ahead check\n{'=' * 62}")
    for factory in (MovingAverageCross, TomorrowsClose):
        try:
            assert_causal(factory, bars.iloc[:2_000], EURUSD)
            print(f"  PASS  {factory().name}")
        except LookAheadError as exc:
            print(f"  FAIL  {exc}")

    print(
        "\nCompare 1 with 2: the same signals, and the costs decide the outcome.\n"
        "Compare 2 with 4: if your backtest ever looks like 4, you have a bug,\n"
        "not an edge. Run assert_causal before you believe any result."
    )


if __name__ == "__main__":
    main()
