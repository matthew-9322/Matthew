"""fxbot -- backtesting scaffolding for FX strategies.

Deliberately unopinionated about *what* to trade. It provides the parts that
are easy to get subtly wrong and that silently flatter results when you do:
bar validation, spread/commission/swap accounting, next-bar execution, and a
look-ahead detector.

    from fxbot import get_instrument, CostModel, run_backtest, summarise

    eurusd = get_instrument("EUR/USD")
    costs = CostModel(spread_pips=0.8, commission_per_million=60,
                      swap_long_pips_per_day=-0.15,
                      swap_short_pips_per_day=0.02)
    result = run_backtest(bars, eurusd, MyStrategy(), costs=costs)
    print(summarise(result))
"""

from .backtest import BacktestResult, Trade, run_backtest
from .causality import LookAheadError, assert_causal
from .costs import CostModel, rollovers_between, swap_days_between
from .data import (
    BarValidationError,
    load_csv,
    resample,
    synthetic_bars,
    validate_bars,
)
from .instruments import INSTRUMENTS, Instrument, get_instrument
from .metrics import Summary, max_drawdown, summarise
from .sources import (
    check_coverage,
    load_dukascopy,
    load_histdata,
    load_metatrader,
    load_oanda_candles,
)
from .strategy import AlwaysLong, BarContext, ChurnEveryBar, Flat, Strategy
from .validation import (
    Fold,
    FoldResult,
    WalkForwardResult,
    expand_grid,
    expected_max_sharpe_under_null,
    make_folds,
    sharpe_standard_error,
    walk_forward,
)

__all__ = [
    "AlwaysLong",
    "assert_causal",
    "BacktestResult",
    "BarContext",
    "BarValidationError",
    "check_coverage",
    "ChurnEveryBar",
    "CostModel",
    "expand_grid",
    "expected_max_sharpe_under_null",
    "Flat",
    "Fold",
    "FoldResult",
    "get_instrument",
    "Instrument",
    "INSTRUMENTS",
    "load_csv",
    "load_dukascopy",
    "load_histdata",
    "load_metatrader",
    "load_oanda_candles",
    "LookAheadError",
    "make_folds",
    "max_drawdown",
    "resample",
    "rollovers_between",
    "run_backtest",
    "sharpe_standard_error",
    "Strategy",
    "summarise",
    "Summary",
    "swap_days_between",
    "Trade",
    "validate_bars",
    "walk_forward",
    "WalkForwardResult",
]
