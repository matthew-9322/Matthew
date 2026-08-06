import datetime as dt

import pytest

from fxbot.costs import NY, CostModel, rollovers_between, swap_days_between
from fxbot.instruments import get_instrument

EURUSD = get_instrument("EUR/USD")
USDJPY = get_instrument("USD/JPY")


def utc(y, m, d, h=0, mi=0):
    return dt.datetime(y, m, d, h, mi, tzinfo=dt.timezone.utc)


def test_pip_sizes():
    assert EURUSD.pip_size == 0.0001
    assert USDJPY.pip_size == 0.01
    assert USDJPY.is_jpy_quoted


def test_fills_always_cross_the_spread_adversely():
    costs = CostModel(spread_pips=1.0)
    mid = 1.1000
    buy = costs.fill_price(EURUSD, mid, side=1)
    sell = costs.fill_price(EURUSD, mid, side=-1)
    assert buy == pytest.approx(1.10005)
    assert sell == pytest.approx(1.09995)
    assert buy > mid > sell
    # An immediate round turn must cost exactly the full quoted spread.
    assert (buy - sell) == pytest.approx(EURUSD.pips_to_price(1.0))


def test_zero_spread_fills_at_mid():
    costs = CostModel()
    assert costs.fill_price(EURUSD, 1.1000, 1) == 1.1000
    assert costs.fill_price(EURUSD, 1.1000, -1) == 1.1000


def test_commission_is_per_million_per_side():
    costs = CostModel(commission_per_million=60.0)
    assert costs.commission(1_000_000) == pytest.approx(60.0)
    assert costs.commission(-100_000) == pytest.approx(6.0)
    assert costs.commission(0) == 0.0


def test_negative_spread_is_rejected():
    with pytest.raises(ValueError):
        CostModel(spread_pips=-1.0)


def test_rollover_window_is_half_open():
    # 17:00 New York in January (EST, UTC-5) is 22:00 UTC.
    roll = utc(2024, 1, 8, 22)
    assert rollovers_between(utc(2024, 1, 8, 21), roll) == [roll]
    # A rollover exactly at the start belongs to the previous interval.
    assert rollovers_between(roll, utc(2024, 1, 8, 23)) == []


def test_rollover_shifts_with_daylight_saving():
    # July is EDT (UTC-4), so the boundary moves to 21:00 UTC.
    july = rollovers_between(utc(2024, 7, 10, 12), utc(2024, 7, 11, 12))
    assert len(july) == 1
    assert july[0].astimezone(NY).hour == 17
    assert july[0] == utc(2024, 7, 10, 21)


def test_naive_datetimes_are_rejected():
    with pytest.raises(ValueError):
        rollovers_between(dt.datetime(2024, 1, 8), dt.datetime(2024, 1, 9))


def test_single_weekday_rollover_is_one_day():
    # Monday 8 Jan 2024, 17:00 NY.
    assert swap_days_between(utc(2024, 1, 8, 12), utc(2024, 1, 9, 12)) == 1.0


def test_wednesday_rollover_is_charged_three_times():
    # Wednesday 10 Jan 2024, 17:00 NY -- carries the weekend at T+2 settlement.
    assert swap_days_between(utc(2024, 1, 10, 12), utc(2024, 1, 11, 12)) == 3.0


def test_weekend_rollovers_are_not_charged():
    # Saturday 13th and Sunday 14th: market shut, no carry.
    assert swap_days_between(utc(2024, 1, 13, 12), utc(2024, 1, 14, 12)) == 0.0
    assert swap_days_between(utc(2024, 1, 14, 12), utc(2024, 1, 15, 12)) == 0.0


def test_a_full_week_accrues_seven_days():
    # Mon 8th 12:00 UTC to Mon 15th 12:00 UTC: five charged rollovers,
    # one of them tripled, which is the seven calendar days of interest.
    assert swap_days_between(utc(2024, 1, 8, 12), utc(2024, 1, 15, 12)) == 7.0


def test_swap_is_a_cost_when_long_and_a_credit_when_short():
    costs = CostModel(
        swap_long_pips_per_day=-0.15, swap_short_pips_per_day=0.02
    )
    long_carry = costs.swap_for_days(EURUSD, units=10_000, days=1)
    short_carry = costs.swap_for_days(EURUSD, units=-10_000, days=1)
    assert long_carry == pytest.approx(-0.15)
    assert short_carry == pytest.approx(0.02)


def test_swap_scales_with_size_and_days():
    costs = CostModel(swap_long_pips_per_day=-0.15)
    one = costs.swap_for_days(EURUSD, 10_000, 1)
    assert costs.swap_for_days(EURUSD, 20_000, 1) == pytest.approx(2 * one)
    assert costs.swap_for_days(EURUSD, 10_000, 3) == pytest.approx(3 * one)
    assert costs.swap_for_days(EURUSD, 0, 5) == 0.0
