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
from .strategy import AlwaysLong, BarContext, ChurnEveryBar, Flat, Strategy

__all__ = [
    "AlwaysLong",
    "BacktestResult",
    "BarContext",
    "BarValidationError",
    "ChurnEveryBar",
    "CostModel",
    "Flat",
    "INSTRUMENTS",
    "Instrument",
    "LookAheadError",
    "Strategy",
    "Summary",
    "Trade",
    "assert_causal",
    "get_instrument",
    "load_csv",
    "max_drawdown",
    "resample",
    "rollovers_between",
    "run_backtest",
    "summarise",
    "swap_days_between",
    "validate_bars",
]
