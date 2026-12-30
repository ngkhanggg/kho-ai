"""Suggested restock quantity.

Q = max(0, D + SS - I - O), with SS = factor x D.

The target D + SS is rounded down to a whole unit, so that following
a suggestion never raises an overstock alert. The safety stock shown
is target - demand shown, so the numbers on screen add up:

Suggested quantity = Demand + Safety stock - Current stock.
"""

import os
from dataclasses import dataclass
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal, InvalidOperation

DEFAULT_SAFETY_STOCK_FACTOR = Decimal('0.20')


@dataclass(frozen=True)
class Recommendation:
    current_stock: int | None
    forecast_demand: int | None
    safety_stock: int | None
    suggested_quantity: int | None  # 0 is a result; None means unavailable
    forecast_quality: str  # VALID, LIMITED_DATA or UNAVAILABLE
    unavailable_reason: str | None  # MISSING_STOCK or FORECAST_UNAVAILABLE


def _whole(value: Decimal, rounding: str) -> int:
    return int(value.to_integral_value(rounding=rounding))


def target_stock(demand: Decimal, factor: Decimal) -> int:
    """Units that cover forecast demand plus safety stock."""
    return _whole(demand * (1 + factor), ROUND_FLOOR)


def _valid_demand(demand) -> Decimal | None:
    if demand is None or isinstance(demand, bool):
        return None

    try:
        value = Decimal(str(demand))
    except InvalidOperation:
        return None

    return value if value.is_finite() and value >= 0 else None


def _units(name: str, value) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative whole number, got {value!r}")

    return value


def recommend(
    demand: Decimal | float | int | None,
    current_stock: int | None,
    factor: Decimal | None = None,
    limited_data: bool = False,
) -> Recommendation:
    """Pass demand=None for a missing or expired forecast, current_stock=None for no stock count."""
    factor = DEFAULT_SAFETY_STOCK_FACTOR if factor is None else factor

    if not factor.is_finite() or factor < 0:
        raise ValueError(f'Invalid safety stock factor: {factor}')

    stock = None if current_stock is None else _units('current_stock', current_stock)

    value = _valid_demand(demand)
    shown = safety = target = None
    quality = 'UNAVAILABLE'

    if value is not None:
        target = target_stock(value, factor)
        shown = min(_whole(value, ROUND_HALF_UP), target)
        safety = target - shown

        quality = 'LIMITED_DATA' if limited_data else 'VALID'

    if stock is None:
        reason = 'MISSING_STOCK'
    elif target is None:
        reason = 'FORECAST_UNAVAILABLE'
    else:
        reason = None

    suggested = None if reason else max(0, target - stock)

    return Recommendation(stock, shown, safety, suggested, quality, reason)
