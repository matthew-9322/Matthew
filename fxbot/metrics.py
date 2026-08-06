"""Performance statistics.

Read these with the sample size in mind. A Sharpe ratio computed over three
months of hourly bars has enormous standard error -- it is entirely routine for
a strategy with no edge whatsoever to print a Sharpe above 1 over a short
window. `summary()` reports `years` and `n_trades` alongside every ratio for
exactly this reason: the ratio without the sample size is not information.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .backtest import BacktestResult

SECONDS_PER_YEAR = 365.25 * 24 * 3600


@dataclass
class Summary:
    years: float
    n_trades: int
    ruined: bool
    initial_equity: float
    final_equity: float
    total_return: float
    cagr: float
    ann_volatility: float
    sharpe: float
    max_drawdown: float
    profit_factor: float
    win_rate: float
    avg_trade: float
    total_costs: float
    costs_as_pct_of_gross: float

    def __str__(self) -> str:
        pf = "inf" if np.isinf(self.profit_factor) else f"{self.profit_factor:.2f}"
        ruin = "\nACCOUNT BLEW UP -- trading stopped at the equity floor" if self.ruined else ""
        return (
            f"period          {self.years:.2f} years, {self.n_trades} trades{ruin}\n"
            f"equity          {self.initial_equity:,.2f} -> {self.final_equity:,.2f}"
            f"  ({self.total_return:+.2%})\n"
            f"CAGR            {self.cagr:+.2%}\n"
            f"volatility      {self.ann_volatility:.2%} annualised\n"
            f"Sharpe          {self.sharpe:.2f}\n"
            f"max drawdown    {self.max_drawdown:.2%}\n"
            f"profit factor   {pf}\n"
            f"win rate        {self.win_rate:.1%}\n"
            f"avg trade       {self.avg_trade:+,.2f}\n"
            f"total costs     {self.total_costs:,.2f}"
            f"  ({self.costs_as_pct_of_gross:.1%} of gross P&L)"
        )


def max_drawdown(equity: pd.Series) -> float:
    """Largest peak-to-trough decline, as a fraction in [0, 1].

    Capped at 1.0: losing the account is a 100% drawdown, and a larger number
    would only be an artefact of marking a balance that has gone negative.
    """
    if len(equity) == 0:
        return 0.0
    peak = equity.cummax()
    return float(min(1.0, (1.0 - equity / peak).max()))


def summarise(result: BacktestResult) -> Summary:
    equity = result.equity
    if len(equity) < 2:
        raise ValueError("need at least two equity points to summarise")

    span_seconds = (equity.index[-1] - equity.index[0]).total_seconds()
    years = span_seconds / SECONDS_PER_YEAR
    initial = result.initial_equity
    final = float(equity.iloc[-1])
    total_return = final / initial - 1.0

    returns = equity.pct_change().dropna()
    periods_per_year = (len(returns) / years) if years > 0 else 0.0
    ann_vol = (
        float(returns.std(ddof=1) * np.sqrt(periods_per_year))
        if len(returns) > 1 and periods_per_year > 0
        else 0.0
    )
    if final <= 0:
        cagr = -1.0  # the account is gone; there is no rate of return to quote
    elif years > 0 and initial > 0:
        cagr = (final / initial) ** (1.0 / years) - 1.0
    else:
        cagr = float("nan")
    sharpe = (cagr / ann_vol) if ann_vol > 0 and np.isfinite(cagr) else 0.0

    pnls = np.array([t.net_pnl for t in result.trades], dtype=float)
    wins = pnls[pnls > 0]
    losses = pnls[pnls < 0]
    gross_profit = float(wins.sum())
    gross_loss = float(-losses.sum())
    profit_factor = (
        gross_profit / gross_loss
        if gross_loss > 0
        else (float("inf") if gross_profit > 0 else 0.0)
    )
    gross_pnl_abs = gross_profit + gross_loss

    return Summary(
        years=years,
        n_trades=len(result.trades),
        ruined=result.ruined,
        initial_equity=initial,
        final_equity=final,
        total_return=total_return,
        cagr=cagr,
        ann_volatility=ann_vol,
        sharpe=sharpe,
        max_drawdown=max_drawdown(equity),
        profit_factor=profit_factor,
        win_rate=float(len(wins) / len(pnls)) if len(pnls) else 0.0,
        avg_trade=float(pnls.mean()) if len(pnls) else 0.0,
        total_costs=result.total_costs,
        costs_as_pct_of_gross=(
            result.total_costs / gross_pnl_abs if gross_pnl_abs > 0 else float("nan")
        ),
    )
