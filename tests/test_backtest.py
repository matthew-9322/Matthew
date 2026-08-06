"""Engine tests.

The important ones here are the controls: a strategy with no view must lose
exactly the costs, and a strategy that does nothing must be exactly flat. If
those two hold, the accounting is probably honest.
"""

import numpy as np
import pandas as pd
import pytest

from fxbot import (
    AlwaysLong,
    ChurnEveryBar,
    CostModel,
    Flat,
    Strategy,
    get_instrument,
    run_backtest,
    summarise,
    synthetic_bars,
)

EURUSD = get_instrument("EUR/USD")


def make_bars(closes, opens=None, start="2024-01-08 08:00", freq="1h"):
    """Build a valid frame from a price path, with highs/lows that bracket it."""
    closes = np.asarray(closes, dtype=float)
    opens = np.asarray(opens, dtype=float) if opens is not None else np.concatenate(
        [[closes[0]], closes[:-1]]
    )
    index = pd.date_range(start=start, periods=len(closes), freq=freq, tz="UTC")
    return pd.DataFrame(
        {
            "open": opens,
            "high": np.maximum(opens, closes) + 0.0002,
            "low": np.minimum(opens, closes) - 0.0002,
            "close": closes,
        },
        index=index,
    )


class TargetSequence(Strategy):
    """Returns a scripted target each bar, for testing execution mechanics."""

    name = "scripted"

    def __init__(self, targets):
        self.targets = targets

    def on_bar(self, ctx):
        return self.targets[ctx.i]


def test_doing_nothing_leaves_equity_exactly_flat():
    bars = synthetic_bars(200, seed=1)
    result = run_backtest(
        bars, EURUSD, Flat(), costs=CostModel(spread_pips=2.0), initial_equity=10_000
    )
    assert (result.equity == 10_000).all()
    assert (result.position == 0).all()
    assert result.trades == []
    assert result.total_costs == 0.0


def test_pnl_arithmetic_is_exact_without_costs():
    # Long 10,000 units filled at 1.1000, price closes at 1.1010 => +10 USD.
    bars = make_bars(closes=[1.1000, 1.1010, 1.1010], opens=[1.1000, 1.1000, 1.1010])
    result = run_backtest(
        bars, EURUSD, AlwaysLong(10_000), costs=CostModel(), initial_equity=10_000
    )
    # Bar 0: decision made, nothing filled yet.
    assert result.position.iloc[0] == 0
    assert result.equity.iloc[0] == pytest.approx(10_000)
    # Bar 1: filled at that bar's open, marked at its close.
    assert result.position.iloc[1] == 10_000
    assert result.equity.iloc[1] == pytest.approx(10_010)
    assert result.equity.iloc[2] == pytest.approx(10_010)


def test_orders_fill_at_the_next_bar_open_not_the_signal_bar():
    # A gap between close[0] and open[1] would be free money if the engine
    # filled at the signal bar's close. It must not.
    bars = make_bars(closes=[1.1000, 1.2000, 1.2000], opens=[1.1000, 1.2000, 1.2000])
    result = run_backtest(
        bars, EURUSD, AlwaysLong(10_000), costs=CostModel(), initial_equity=10_000
    )
    entry = result.trades
    assert result.position.iloc[0] == 0  # nothing held during the gap
    assert result.equity.iloc[1] == pytest.approx(10_000)  # gap not captured
    assert entry == []


def test_final_bar_signal_is_never_filled():
    bars = make_bars(closes=[1.1000] * 5)
    targets = [0, 0, 0, 0, 50_000]
    result = run_backtest(
        bars, EURUSD, TargetSequence(targets), costs=CostModel(), initial_equity=10_000
    )
    assert result.position.iloc[-1] == 0


def test_churning_loses_exactly_the_spread():
    # Flat prices, so every penny lost is a cost. Each flip trades 20,000 units
    # (10,000 out, 10,000 in) at half a pip each side = 1.0 USD per flip.
    bars = make_bars(closes=[1.1000] * 3, opens=[1.1000] * 3)
    result = run_backtest(
        bars,
        EURUSD,
        ChurnEveryBar(10_000),
        costs=CostModel(spread_pips=1.0),
        initial_equity=10_000,
    )
    assert result.equity.iloc[1] == pytest.approx(9_999.50)
    assert result.equity.iloc[2] == pytest.approx(9_998.50)
    assert result.total_spread_cost == pytest.approx(1.50)


def test_commission_is_charged_on_every_fill():
    bars = make_bars(closes=[1.1000] * 3, opens=[1.1000] * 3)
    result = run_backtest(
        bars,
        EURUSD,
        AlwaysLong(1_000_000),
        costs=CostModel(commission_per_million=60.0),
        initial_equity=10_000,
    )
    assert result.total_commission == pytest.approx(60.0)
    assert result.equity.iloc[-1] == pytest.approx(9_940.0)


def test_swap_is_charged_across_the_rollover():
    # Bars at 20:00 UTC on consecutive days straddle 22:00 UTC (17:00 EST).
    bars = make_bars(closes=[1.1000] * 3, start="2024-01-08 20:00", freq="1D")
    result = run_backtest(
        bars,
        EURUSD,
        AlwaysLong(100_000),
        costs=CostModel(swap_long_pips_per_day=-0.15),
        initial_equity=10_000,
    )
    # Held from bar 1 to bar 2, crossing one weekday rollover:
    # 100,000 * -0.15 pips * 0.0001 = -1.50 USD.
    assert result.total_swap == pytest.approx(-1.50)
    assert result.equity.iloc[-1] == pytest.approx(9_998.50)


def test_no_swap_without_a_position():
    bars = make_bars(closes=[1.1000] * 3, start="2024-01-08 20:00", freq="1D")
    result = run_backtest(
        bars, EURUSD, Flat(), costs=CostModel(swap_long_pips_per_day=-5.0)
    )
    assert result.total_swap == 0.0


def test_a_costless_random_walk_is_roughly_a_coin_flip():
    # No drift, no costs: the strategy should neither reliably make nor lose.
    outcomes = []
    for seed in range(30):
        bars = synthetic_bars(500, seed=seed)
        result = run_backtest(
            bars, EURUSD, AlwaysLong(10_000), costs=CostModel(), initial_equity=10_000
        )
        outcomes.append(result.final_equity > 10_000)
    assert 5 < sum(outcomes) < 25, "costless walk should not be systematically biased"


def test_costs_turn_a_fair_game_into_a_losing_one():
    # The control that matters: identical price path, costs switched on.
    bars = synthetic_bars(2_000, seed=7)
    costs = CostModel(
        spread_pips=1.0,
        commission_per_million=60.0,
        swap_long_pips_per_day=-0.15,
    )
    free = run_backtest(bars, EURUSD, ChurnEveryBar(10_000), costs=CostModel())
    charged = run_backtest(bars, EURUSD, ChurnEveryBar(10_000), costs=costs)
    assert charged.final_equity < free.final_equity
    assert charged.total_costs > 0
    # Churning 2,000 bars at ~1 USD a flip is a catastrophic, and correct, loss.
    assert charged.final_equity < 10_000 - 1_500


def test_short_positions_profit_when_price_falls():
    bars = make_bars(closes=[1.1000, 1.0990, 1.0990], opens=[1.1000, 1.1000, 1.0990])
    result = run_backtest(
        bars,
        EURUSD,
        TargetSequence([-10_000, -10_000, -10_000]),
        costs=CostModel(),
        initial_equity=10_000,
    )
    assert result.position.iloc[1] == -10_000
    assert result.equity.iloc[1] == pytest.approx(10_010)


def test_flipping_records_a_closed_trade_with_correct_pnl():
    bars = make_bars(
        closes=[1.1000, 1.1010, 1.1010, 1.1010],
        opens=[1.1000, 1.1000, 1.1010, 1.1010],
    )
    result = run_backtest(
        bars,
        EURUSD,
        TargetSequence([10_000, -10_000, -10_000, -10_000]),
        costs=CostModel(),
        initial_equity=10_000,
    )
    assert len(result.trades) == 1
    trade = result.trades[0]
    assert trade.units == 10_000
    assert trade.entry_price == pytest.approx(1.1000)
    assert trade.exit_price == pytest.approx(1.1010)
    assert trade.net_pnl == pytest.approx(10.0)
    assert result.position.iloc[2] == -10_000  # flipped, not just closed


def test_scaling_in_uses_a_weighted_average_entry():
    bars = make_bars(
        closes=[1.1000, 1.1000, 1.1020, 1.1020],
        opens=[1.1000, 1.1000, 1.1020, 1.1020],
    )
    result = run_backtest(
        bars,
        EURUSD,
        TargetSequence([10_000, 20_000, 0, 0]),
        costs=CostModel(),
        initial_equity=10_000,
    )
    # 10k at 1.1000 then 10k at 1.1020 => average 1.1010, closed at 1.1020.
    trade = result.trades[0]
    assert trade.units == pytest.approx(20_000)
    assert trade.entry_price == pytest.approx(1.1010)
    assert trade.net_pnl == pytest.approx(20_000 * 0.0010)


def test_mismatched_account_currency_must_be_explicit():
    bars = synthetic_bars(50, start_price=150.0)
    with pytest.raises(ValueError, match="quote_to_account"):
        run_backtest(bars, get_instrument("USD/JPY"), Flat(), account_ccy="USD")


def test_conversion_series_is_applied_to_pnl():
    bars = make_bars(closes=[150.00, 150.50, 150.50], opens=[150.00, 150.00, 150.50])
    usdjpy = get_instrument("USD/JPY")
    # 0.5 JPY per unit on 10,000 units = 5,000 JPY; at 0.0067 USD/JPY = 33.50 USD.
    rate = pd.Series(0.0067, index=bars.index)
    result = run_backtest(
        bars,
        usdjpy,
        AlwaysLong(10_000),
        costs=CostModel(),
        initial_equity=10_000,
        account_ccy="USD",
        quote_to_account=rate,
    )
    assert result.equity.iloc[1] == pytest.approx(10_000 + 5_000 * 0.0067)


def test_a_strategy_returning_nonsense_is_rejected():
    bars = make_bars(closes=[1.1000] * 5)

    class Broken(Strategy):
        name = "broken"

        def on_bar(self, ctx):
            return float("nan")

    with pytest.raises(ValueError, match="finite target position"):
        run_backtest(bars, EURUSD, Broken())


def test_summary_reports_sample_size_alongside_ratios():
    bars = synthetic_bars(2_000, seed=3)
    result = run_backtest(bars, EURUSD, AlwaysLong(10_000), costs=CostModel())
    stats = summarise(result)
    assert stats.years > 0
    assert 0.0 <= stats.max_drawdown <= 1.0
    assert "years" in str(stats)


def test_a_blown_account_stops_trading_instead_of_going_negative():
    # Churning a large position with a wide spread destroys the account. Once
    # equity hits the floor the position is liquidated and nothing trades again.
    bars = synthetic_bars(500, seed=5)
    result = run_backtest(
        bars,
        EURUSD,
        ChurnEveryBar(5_000_000),
        costs=CostModel(spread_pips=2.0),
        initial_equity=10_000,
    )
    assert result.ruined
    assert result.ruined_at is not None
    after_ruin = result.position.loc[result.ruined_at :]
    assert (after_ruin.iloc[1:] == 0).all(), "must not trade after ruin"
    stats = summarise(result)
    assert stats.max_drawdown <= 1.0
    assert stats.cagr == -1.0
    assert "BLEW UP" in str(stats)


def test_a_solvent_account_is_never_marked_ruined():
    bars = synthetic_bars(500, seed=5)
    result = run_backtest(
        bars, EURUSD, AlwaysLong(10_000), costs=CostModel(spread_pips=1.0)
    )
    assert not result.ruined
    assert result.ruined_at is None


def test_a_round_turn_is_charged_the_full_spread_once():
    bars = make_bars(closes=[1.1000] * 4, opens=[1.1000] * 4)
    result = run_backtest(
        bars,
        EURUSD,
        TargetSequence([10_000, 0, 0, 0]),
        costs=CostModel(spread_pips=1.0),
        initial_equity=10_000,
    )
    trade = result.trades[0]
    # In and out on 10,000 units at 1.0 pip = 1.00 USD, counted once.
    assert trade.spread_cost == pytest.approx(1.00)
    assert result.total_spread_cost == pytest.approx(1.00)


def test_a_flip_attributes_the_whole_accrued_swap_to_the_closed_trade():
    # Long across several rollovers, then flip short. All the carry accrued
    # while long belongs to the long trade, not half of it.
    bars = make_bars(closes=[1.1000] * 5, start="2024-01-08 20:00", freq="1D")
    result = run_backtest(
        bars,
        EURUSD,
        TargetSequence([100_000, 100_000, 100_000, -100_000, -100_000]),
        costs=CostModel(swap_long_pips_per_day=-0.15),
        initial_equity=10_000,
    )
    trade = result.trades[0]
    assert trade.units == pytest.approx(100_000)
    # Held from bar 1 to bar 4: rollovers on the 9th, 10th (Wed, x3) and 11th.
    assert trade.swap == pytest.approx(result.total_swap)
    assert trade.swap < 0


def test_costs_attributed_to_trades_reconcile_with_engine_totals():
    # Anything left unattributed must be sitting on a position still open.
    bars = synthetic_bars(3_000, seed=17)
    result = run_backtest(
        bars,
        EURUSD,
        ChurnEveryBar(1_000),
        costs=CostModel(spread_pips=0.8, commission_per_million=60.0),
        initial_equity=10_000,
    )
    attributed = sum(t.spread_cost for t in result.trades)
    open_position_spread = abs(result.position.iloc[-1]) * 0.8 * 0.0001 / 2
    assert attributed == pytest.approx(
        result.total_spread_cost - open_position_spread, abs=1e-6
    )
