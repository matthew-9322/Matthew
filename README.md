# fxbot

Backtesting scaffolding for FX strategies.

This is the boring, load-bearing half of a trading system: bar validation, cost
accounting, next-bar execution, and look-ahead detection. It contains no
strategy worth trading, and deliberately so — the parts that decide whether a
backtest tells you the truth are the parts nobody enjoys writing, so they get
skipped, and the result is an equity curve that cannot be reproduced live.

## Install

```bash
pip install -r requirements.txt
pip install -e .          # or set PYTHONPATH to the repo root
python -m pytest tests/
python examples/run_backtest.py
```

## What it does

```python
from fxbot import CostModel, get_instrument, run_backtest, summarise, assert_causal

eurusd = get_instrument("EUR/USD")
costs = CostModel(
    spread_pips=0.8,
    commission_per_million=60.0,
    swap_long_pips_per_day=-0.15,
    swap_short_pips_per_day=0.02,
)

assert_causal(MyStrategy, bars, eurusd)      # do this first, every time
result = run_backtest(bars, eurusd, MyStrategy(), costs=costs)
print(summarise(result))
```

A strategy returns a **target position in units of the base currency** at each
bar close. The engine computes the delta and fills it at the **next** bar's
open, crossing the spread. Per bar, in order: accrue swap, fill the pending
order, mark to market, ask for a new target. Step four after step two is what
makes it impossible to trade on a price you have already seen.

## The four things it gets right

**Next-bar execution.** A signal computed on the 09:00 close is filled at the
10:00 open. The last bar's signal is never filled, because there is no bar
after it.

**Costs, all three of them.** Half the spread on entry and half on exit;
commission per million per side; and swap at 17:00 New York, with Saturday and
Sunday uncharged and Wednesday charged three times — five rollovers a week
totalling seven days of interest, which is what your statement should show.

**Look-ahead detection.** `assert_causal` re-prices every bar after a cut point
and checks that no earlier position changed. A causal strategy cannot notice.
It catches `shift(-1)`, centred rolling windows, and whole-sample
normalisation — see `tests/test_causality.py`, where each of those is written
out and caught.

**Ruin.** When equity hits the floor the position is liquidated and trading
stops. A backtest that keeps trading a negative balance produces ratios that
are not wrong so much as undefined.

## What it does not do

No live trading, no broker connection, no order management, no margin model
(the equity floor is a crude stand-in — a real broker closes you out intrabar,
at a worse price, and sooner), no slippage beyond the spread, and no modelling
of news gaps or weekend gaps beyond whatever is in your data. Fills are assumed
to happen at the open, in full, always. Add slippage before you believe any
result from a strategy that trades often.

It also contains no edge. `MovingAverageCross` in the example is there to be
seen failing, not to be traded.

## Run the example

`python examples/run_backtest.py` runs four backtests over two years of
synthetic random-walk data — data with no edge in it by construction:

1. A moving-average cross with zero costs
2. The same strategy with realistic costs
3. Churning every bar, which is pure cost
4. A strategy that peeks one bar ahead

Two things are worth staring at. Comparing 1 to 2 shows costs eating roughly
half the return from identical signals. And the strategy in 1–2 finishes
*profitable* — on data with no edge in it whatsoever. That is what two years
and a couple of hundred trades of noise looks like when it happens to break
your way, and it is the reason `years` and `n_trades` sit at the top of every
summary. A Sharpe ratio without a sample size beside it is not a result.

Number 4 shows what a one-bar leak does: Sharpe above 100 and a near-vertical
equity curve. If your own backtest ever looks like that, the harness is broken.
That shape is a bug report, not a discovery.

## Data contract

Bars need a UTC, strictly-increasing, duplicate-free `DatetimeIndex` and
`open, high, low, close` columns. Timestamps label the bar's **open**.

Convert broker-local timestamps to UTC before saving. MetaTrader exports are
usually the broker's server time — often EET — and a silent two-hour offset
moves every trade across the session boundary without failing anything.

## Layout

| File | Contents |
|---|---|
| `fxbot/instruments.py` | Pairs and pip sizes |
| `fxbot/costs.py` | Spread, commission, swap, rollover calendar |
| `fxbot/data.py` | Loading, validation, resampling, synthetic bars |
| `fxbot/strategy.py` | `Strategy` base class and control strategies |
| `fxbot/backtest.py` | The engine |
| `fxbot/causality.py` | Look-ahead detection |
| `fxbot/metrics.py` | Performance summary |

## Before trading anything real

Retail FX is a negative-sum game after costs. Brokers in the EU and UK are
required to publish the share of retail accounts that lose money, and it
generally sits between 70% and 80%. Backtest results — including good ones from
this repo — are not evidence against that base rate. Paper trade first, for
longer than feels necessary, and reconcile every fill and every swap charge
against your broker's statements before increasing size.
