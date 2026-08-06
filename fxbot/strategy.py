"""Strategy interface.

A strategy answers one question, once per bar: *how many units of the base
currency do I want to hold?* It returns a target position, not an order. The
engine works out the delta, applies costs, and fills it at the **next** bar's
open -- so a decision made on the close of 09:00 is filled at 10:00, which is
the earliest a real system could act on it.

Two hooks:

``prepare(bars)``
    Optional, called once with the whole frame. Vectorise your indicators here.
    Everything you compute **must** be backward-looking -- rolling windows,
    ``shift(+n)``, ``expanding``. A ``shift(-1)``, a centred window, or a
    ``max()`` over the full series is look-ahead, and it will produce a
    beautiful equity curve that cannot be traded. Verify with
    ``fxbot.causality.assert_causal``.

``on_bar(ctx)``
    Called per bar with everything known as of that bar's close. Return target
    units: positive long, negative short, zero flat.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from .instruments import Instrument


@dataclass(frozen=True)
class BarContext:
    """What a strategy knows at the close of bar `i`."""

    i: int
    timestamp: pd.Timestamp
    instrument: Instrument
    open: float
    high: float
    low: float
    close: float
    features: Any  # row of the prepare() frame, or None
    position: float  # units currently held
    equity: float  # account currency, marked to this bar's close


class Strategy:
    """Base class. Subclass and override `on_bar`."""

    name: str = "unnamed"

    def prepare(self, bars: pd.DataFrame) -> pd.DataFrame | None:
        """Precompute features. Return a frame indexed like `bars`, or None."""
        return None

    def on_bar(self, ctx: BarContext) -> float:
        raise NotImplementedError

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"<{type(self).__name__} {self.name}>"


class AlwaysLong(Strategy):
    """Hold a fixed long position forever.

    Used as a control: against a driftless random walk this must lose roughly
    the spread plus carry, and nothing else. If it does not, the engine is
    wrong.
    """

    name = "always-long"

    def __init__(self, units: float = 10_000) -> None:
        self.units = units

    def on_bar(self, ctx: BarContext) -> float:
        return self.units


class Flat(Strategy):
    """Never trade. Equity must be exactly flat -- the null test."""

    name = "flat"

    def on_bar(self, ctx: BarContext) -> float:
        return 0.0


class ChurnEveryBar(Strategy):
    """Flip long/short every bar.

    A pure cost machine: it has no view at all, so its P&L should be almost
    exactly minus the spread and commission on every flip. This is the sanity
    check that costs are actually being charged -- a surprising number of
    backtest engines quietly do not charge them.
    """

    name = "churn"

    def __init__(self, units: float = 10_000) -> None:
        self.units = units

    def on_bar(self, ctx: BarContext) -> float:
        return self.units if ctx.i % 2 == 0 else -self.units
