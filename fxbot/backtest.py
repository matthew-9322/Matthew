"""Event-driven backtest engine.

The ordering inside each bar is the whole point, so it is written out here:

1. **Accrue swap** for the position that was held over the interval since the
   previous bar.
2. **Fill the pending order** at this bar's open, crossing the spread and
   paying commission. The order was decided on the *previous* bar's close.
3. **Mark to market** at this bar's close.
4. **Ask the strategy** for a target position, using only information up to and
   including this bar. Any change becomes the pending order for the next bar.

Because step 4 happens after step 2, a signal can never be filled at the price
that produced it. That single rule removes the most common way backtests lie.

The last bar's signal is deliberately never filled -- there is no bar after it.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .costs import CostModel, swap_days_between
from .data import validate_bars
from .instruments import Instrument
from .strategy import BarContext, Strategy


@dataclass
class Trade:
    """A closed round turn, in account currency."""

    entry_time: pd.Timestamp
    exit_time: pd.Timestamp
    units: float  # signed: positive was long
    entry_price: float
    exit_price: float
    gross_pnl: float
    commission: float
    swap: float

    @property
    def net_pnl(self) -> float:
        return self.gross_pnl - self.commission + self.swap

    @property
    def bars_held(self) -> pd.Timedelta:
        return self.exit_time - self.entry_time


@dataclass
class BacktestResult:
    equity: pd.Series  # account currency, marked at each bar close
    position: pd.Series  # units held after that bar's fill
    trades: list[Trade] = field(default_factory=list)
    total_commission: float = 0.0
    total_swap: float = 0.0
    total_spread_cost: float = 0.0
    initial_equity: float = 0.0
    ruined_at: pd.Timestamp | None = None  # when equity hit the floor, if it did

    @property
    def ruined(self) -> bool:
        return self.ruined_at is not None

    @property
    def final_equity(self) -> float:
        return float(self.equity.iloc[-1]) if len(self.equity) else self.initial_equity

    @property
    def total_costs(self) -> float:
        """All costs as a positive number (swap may be a credit, hence the sign)."""
        return self.total_commission + self.total_spread_cost - self.total_swap


class _Book:
    """Position accounting: weighted-average entry, scale in/out, and flips."""

    def __init__(self) -> None:
        self.units = 0.0
        self.avg_price = 0.0
        self.entry_time: pd.Timestamp | None = None
        self.swap_accrued = 0.0  # on the open position, account ccy
        self.commission_accrued = 0.0

    def apply(
        self, delta: float, price: float, when: pd.Timestamp
    ) -> tuple[float, float, float, pd.Timestamp | None]:
        """Apply a fill.

        Returns ``(realised_pnl_quote, closed_units, closed_entry_price,
        closed_entry_time)``. `closed_units` is the signed size that was closed,
        0.0 if this fill only added to the position.
        """
        if delta == 0:
            return 0.0, 0.0, 0.0, None

        if self.units == 0 or np.sign(delta) == np.sign(self.units):
            # Opening or adding: weighted-average the entry price.
            new_units = self.units + delta
            self.avg_price = (
                (self.avg_price * self.units + price * delta) / new_units
                if new_units != 0
                else 0.0
            )
            if self.units == 0:
                self.entry_time = when
            self.units = new_units
            return 0.0, 0.0, 0.0, None

        # Reducing, closing, or flipping.
        closing = min(abs(delta), abs(self.units))
        closed_units = closing * np.sign(self.units)
        realised = closed_units * (price - self.avg_price)
        entry_price = self.avg_price
        entry_time = self.entry_time

        remaining = self.units + delta
        if abs(delta) > abs(self.units):
            # Flip: the excess opens a new position at this price.
            self.units = remaining
            self.avg_price = price
            self.entry_time = when
        else:
            self.units = remaining
            if self.units == 0:
                self.avg_price = 0.0
                self.entry_time = None
        return realised, closed_units, entry_price, entry_time


def run_backtest(
    bars: pd.DataFrame,
    instrument: Instrument,
    strategy: Strategy,
    costs: CostModel | None = None,
    initial_equity: float = 10_000.0,
    account_ccy: str | None = None,
    quote_to_account: pd.Series | None = None,
    ruin_equity: float = 0.0,
) -> BacktestResult:
    """Run `strategy` over `bars`.

    Args:
        bars: OHLC frame meeting the `fxbot.data` contract. Prices are mids.
        instrument: What is being traded.
        strategy: The thing under test.
        costs: Spread/commission/swap. Defaults to zero cost, which is only
            ever useful for checking the arithmetic.
        initial_equity: Starting balance, in account currency.
        account_ccy: Defaults to the instrument's quote currency.
        quote_to_account: Rate multiplying quote-currency amounts to get account
            currency, aligned to `bars.index`. Required when the account
            currency differs from the quote currency -- there is no sane default
            for that conversion, and guessing it silently would misstate P&L.
        ruin_equity: Equity floor. When the mark-to-market falls to or below
            this, the position is liquidated at the next open and trading stops
            for good. Without it a blown account keeps trading on borrowed
            money and the result is meaningless -- ratios computed across a
            negative balance are not merely wrong, they are undefined. This is
            a crude stand-in for a margin call, not a margin model: a real
            broker closes you out intrabar, at a worse price, and sooner.
    """
    validate_bars(bars)
    costs = costs or CostModel()
    account_ccy = account_ccy or instrument.quote

    if quote_to_account is None:
        if account_ccy != instrument.quote:
            raise ValueError(
                f"account currency {account_ccy} differs from quote currency "
                f"{instrument.quote}; pass quote_to_account with the conversion "
                "rate for each bar"
            )
        fx = pd.Series(1.0, index=bars.index)
    else:
        fx = quote_to_account.reindex(bars.index)
        if fx.isna().any():
            raise ValueError("quote_to_account has gaps against the bar index")

    features = strategy.prepare(bars)
    if features is not None and not features.index.equals(bars.index):
        raise ValueError("prepare() must return a frame indexed like `bars`")

    n = len(bars)
    opens = bars["open"].to_numpy(dtype=float)
    highs = bars["high"].to_numpy(dtype=float)
    lows = bars["low"].to_numpy(dtype=float)
    closes = bars["close"].to_numpy(dtype=float)
    index = bars.index
    rates = fx.to_numpy(dtype=float)

    book = _Book()
    realised_cash = initial_equity  # account ccy, excludes open-position P&L
    pending_delta = 0.0
    equity_curve = np.empty(n, dtype=float)
    position_curve = np.empty(n, dtype=float)
    trades: list[Trade] = []
    total_commission = 0.0
    total_swap = 0.0
    total_spread = 0.0
    half_spread = costs.half_spread_price(instrument)
    ruined = False
    ruined_at: pd.Timestamp | None = None

    for i in range(n):
        rate = rates[i]

        # 1. Swap on the position held since the previous bar.
        if i > 0 and book.units != 0:
            days = swap_days_between(index[i - 1].to_pydatetime(), index[i].to_pydatetime())
            if days:
                swap_quote = costs.swap_for_days(instrument, book.units, days)
                swap_acct = swap_quote * rate
                realised_cash += swap_acct
                book.swap_accrued += swap_acct
                total_swap += swap_acct

        # 2. Fill the order decided on the previous bar's close.
        if pending_delta != 0:
            side = 1 if pending_delta > 0 else -1
            fill = costs.fill_price(instrument, opens[i], side)
            comm = costs.commission(pending_delta)
            realised_cash -= comm
            book.commission_accrued += comm
            total_commission += comm
            total_spread += abs(pending_delta) * half_spread * rate

            realised_quote, closed_units, entry_price, entry_time = book.apply(
                pending_delta, fill, index[i]
            )
            if closed_units != 0:
                realised_acct = realised_quote * rate
                realised_cash += realised_acct
                closed_fraction = abs(closed_units) / (
                    abs(closed_units) + abs(book.units) if book.units else abs(closed_units)
                )
                trades.append(
                    Trade(
                        entry_time=entry_time or index[i],
                        exit_time=index[i],
                        units=closed_units,
                        entry_price=entry_price,
                        exit_price=fill,
                        gross_pnl=realised_acct,
                        commission=comm,
                        swap=book.swap_accrued * closed_fraction,
                    )
                )
                book.swap_accrued -= book.swap_accrued * closed_fraction
                book.commission_accrued = 0.0
            pending_delta = 0.0

        # 3. Mark to market on this bar's close.
        unrealised = book.units * (closes[i] - book.avg_price) * rate if book.units else 0.0
        equity = realised_cash + unrealised
        equity_curve[i] = equity
        position_curve[i] = book.units

        # 3b. Margin call. Once ruined, liquidate and never trade again.
        if ruined:
            continue
        if equity <= ruin_equity:
            ruined = True
            ruined_at = index[i]
            pending_delta = -book.units
            continue

        # 4. Decide the next bar's order. Never filled on the final bar.
        if i < n - 1:
            ctx = BarContext(
                i=i,
                timestamp=index[i],
                instrument=instrument,
                open=opens[i],
                high=highs[i],
                low=lows[i],
                close=closes[i],
                features=None if features is None else features.iloc[i],
                position=book.units,
                equity=equity,
            )
            target = strategy.on_bar(ctx)
            if target is None or not np.isfinite(target):
                raise ValueError(
                    f"strategy returned {target!r} at bar {i} ({index[i]}); "
                    "on_bar must return a finite target position in units"
                )
            pending_delta = float(target) - book.units

    return BacktestResult(
        equity=pd.Series(equity_curve, index=index, name="equity"),
        position=pd.Series(position_curve, index=index, name="position"),
        trades=trades,
        total_commission=total_commission,
        total_swap=total_swap,
        total_spread_cost=total_spread,
        initial_equity=initial_equity,
        ruined_at=ruined_at,
    )
