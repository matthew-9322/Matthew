"""Transaction and carry costs.

Three things eat a retail FX account, and a backtest that omits any of them is
lying to you:

1. **Spread** -- you buy at the ask and sell at the bid. Bars are usually mid
   prices, so half the spread is added on entry and half on exit.
2. **Commission** -- some accounts are raw-spread plus commission, quoted per
   million units of base currency traded, per side.
3. **Swap / rollover** -- overnight carry, charged or credited at 17:00 New York
   time for every position held across that boundary. Spot FX settles T+2, so
   the Wednesday rollover carries three days of interest ("triple swap").

Swap here is expressed in *pips per day per unit of base currency*: negative
means you pay. Brokers quote it in various ways (points per lot, currency per
lot); convert to this convention when you configure a live pair, and check it
against your actual account statements rather than trusting a marketing page.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from zoneinfo import ZoneInfo

from .instruments import Instrument

NY = ZoneInfo("America/New_York")

#: The FX day rolls at 17:00 New York, which is when swap is applied.
ROLLOVER_HOUR = 17

#: Wednesday's rollover carries three days of interest because spot settles T+2.
TRIPLE_SWAP_WEEKDAY = 2  # Monday = 0


@dataclass(frozen=True)
class CostModel:
    """Costs for a single instrument.

    Attributes:
        spread_pips: Round-trip quoted spread, in pips. Half is charged on entry
            and half on exit, so a 1.2 pip spread costs 1.2 pips per round turn.
        commission_per_million: Commission in *account currency* per million
            units of base currency, charged per side.
        swap_long_pips_per_day: Carry for a long position, pips per day per unit.
            Negative = you pay.
        swap_short_pips_per_day: Carry for a short position.
    """

    spread_pips: float = 0.0
    commission_per_million: float = 0.0
    swap_long_pips_per_day: float = 0.0
    swap_short_pips_per_day: float = 0.0

    def __post_init__(self) -> None:
        if self.spread_pips < 0:
            raise ValueError("spread_pips must be >= 0")
        if self.commission_per_million < 0:
            raise ValueError("commission_per_million must be >= 0")

    def half_spread_price(self, instrument: Instrument) -> float:
        """Half the spread, as an absolute price offset."""
        return instrument.pips_to_price(self.spread_pips) / 2.0

    def fill_price(self, instrument: Instrument, mid: float, side: int) -> float:
        """Price actually paid/received when trading `side` (+1 buy, -1 sell).

        Buys cross to the ask, sells cross to the bid. Always adverse.
        """
        if side == 0:
            return mid
        return mid + side * self.half_spread_price(instrument)

    def commission(self, units_traded: float) -> float:
        """Commission in account currency for trading `units_traded` (absolute)."""
        return abs(units_traded) / 1_000_000.0 * self.commission_per_million

    def swap_for_days(
        self, instrument: Instrument, units: float, days: float
    ) -> float:
        """Carry in *quote* currency for holding `units` across `days` of rollover.

        Positive `units` is long. `days` counts rollover boundaries crossed,
        weighted 3x for Wednesday.
        """
        if units == 0 or days == 0:
            return 0.0
        rate = (
            self.swap_long_pips_per_day if units > 0 else self.swap_short_pips_per_day
        )
        return abs(units) * instrument.pips_to_price(rate) * days


def rollovers_between(start: dt.datetime, end: dt.datetime) -> list[dt.datetime]:
    """Rollover instants in ``(start, end]``, as timezone-aware UTC datetimes.

    Both bounds must be timezone-aware. A rollover exactly at `start` is not
    counted (it belongs to the previous bar); one exactly at `end` is.
    """
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("rollovers_between requires timezone-aware datetimes")
    if end <= start:
        return []

    out: list[dt.datetime] = []
    # Walk NY calendar days from the day before `start` to be safe against
    # UTC/NY date skew, and keep the ones that land in the half-open window.
    day = start.astimezone(NY).date() - dt.timedelta(days=1)
    last_day = end.astimezone(NY).date() + dt.timedelta(days=1)
    while day <= last_day:
        stamp = dt.datetime.combine(
            day, dt.time(hour=ROLLOVER_HOUR), tzinfo=NY
        ).astimezone(dt.timezone.utc)
        if start < stamp <= end:
            out.append(stamp)
        day += dt.timedelta(days=1)
    return out


def swap_day_schedule(index) -> "np.ndarray":
    """Swap-days accrued in each bar's interval, for a whole `DatetimeIndex`.

    Equivalent to calling `swap_days_between` on each consecutive pair (element
    0 is 0.0, having no predecessor), but computed once for the series instead
    of rebuilding the rollover calendar on every bar. The per-bar version is
    O(days) each call, which dominates the run time of a parameter search.
    """
    import numpy as np

    n = len(index)
    out = np.zeros(n, dtype=float)
    if n < 2:
        return out

    start = index[0].to_pydatetime()
    end = index[-1].to_pydatetime()
    stamps: list[dt.datetime] = []
    weights: list[float] = []
    day = start.astimezone(NY).date() - dt.timedelta(days=1)
    last_day = end.astimezone(NY).date() + dt.timedelta(days=1)
    while day <= last_day:
        weekday = day.weekday()
        if weekday < 5:  # Saturday and Sunday carry nothing
            stamps.append(
                dt.datetime.combine(day, dt.time(hour=ROLLOVER_HOUR), tzinfo=NY).astimezone(
                    dt.timezone.utc
                )
            )
            weights.append(3.0 if weekday == TRIPLE_SWAP_WEEKDAY else 1.0)
        day += dt.timedelta(days=1)

    if not stamps:
        return out

    import pandas as pd

    roll_index = pd.DatetimeIndex(stamps).tz_convert("UTC")
    cumulative = np.concatenate([[0.0], np.cumsum(weights)])
    # Rollovers are counted in (previous, current], matching swap_days_between.
    counts = np.searchsorted(roll_index.to_numpy(), index.to_numpy(), side="right")
    out[1:] = cumulative[counts[1:]] - cumulative[counts[:-1]]
    return out


def swap_days_between(start: dt.datetime, end: dt.datetime) -> float:
    """Number of swap-days accrued in ``(start, end]``, with triple Wednesdays.

    The weekday is taken in New York time, since that is where the boundary
    lives. Two conventions are baked in:

    * Saturday and Sunday rollovers do not exist -- the market is shut, so no
      carry is charged at those instants.
    * The Wednesday 17:00 NY rollover is charged three times, which is how the
      weekend's interest is collected given T+2 settlement.

    Together these give five charged rollovers per week totalling seven days,
    which is what a broker statement should show.
    """
    total = 0.0
    for stamp in rollovers_between(start, end):
        ny_weekday = stamp.astimezone(NY).weekday()
        if ny_weekday >= 5:  # Saturday, Sunday -- market closed
            continue
        total += 3.0 if ny_weekday == TRIPLE_SWAP_WEEKDAY else 1.0
    return total
