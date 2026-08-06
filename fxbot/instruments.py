"""Instrument definitions.

An FX instrument is quoted as BASE/QUOTE. A position is held in *units of the
base currency*; profit and loss accrues in the *quote* currency.

    EUR/USD, 10_000 units long, price moves 1.1000 -> 1.1010
    P&L = 10_000 * (1.1010 - 1.1000) = 10 USD

Pip size is the conventional smallest quoted increment for the pair: 0.0001 for
most pairs, 0.01 for JPY-quoted pairs. It is used for expressing spreads and
swap rates, not for rounding prices.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Instrument:
    symbol: str
    base: str
    quote: str
    pip_size: float

    @property
    def is_jpy_quoted(self) -> bool:
        return self.quote == "JPY"

    def pips_to_price(self, pips: float) -> float:
        """Convert a pip quantity into an absolute price difference."""
        return pips * self.pip_size

    def price_to_pips(self, price_delta: float) -> float:
        return price_delta / self.pip_size


def _pair(symbol: str) -> Instrument:
    base, quote = symbol.split("/")
    pip = 0.01 if quote == "JPY" else 0.0001
    return Instrument(symbol=symbol, base=base, quote=quote, pip_size=pip)


#: Common pairs. Add more as needed -- nothing here is special-cased elsewhere.
INSTRUMENTS: dict[str, Instrument] = {
    s: _pair(s)
    for s in (
        "EUR/USD",
        "GBP/USD",
        "AUD/USD",
        "NZD/USD",
        "USD/CAD",
        "USD/CHF",
        "USD/JPY",
        "EUR/JPY",
        "GBP/JPY",
        "EUR/GBP",
    )
}


def get_instrument(symbol: str) -> Instrument:
    """Look up a known instrument, or derive one from a BASE/QUOTE symbol."""
    if symbol in INSTRUMENTS:
        return INSTRUMENTS[symbol]
    if "/" not in symbol:
        raise KeyError(
            f"unknown instrument {symbol!r}; use BASE/QUOTE form, e.g. 'EUR/USD'"
        )
    return _pair(symbol)
