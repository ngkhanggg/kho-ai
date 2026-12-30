from decimal import Decimal

import pytest

from app.replenishment_recommendation import recommend, target_stock
from app.stock_alerts import classify

FACTOR = Decimal('0.20')


# KHOAI-68 examples
@pytest.mark.parametrize('demand, stock, safety, quantity', [
    (100, 0, 20, 120), (100, 2, 20, 118), (100, 50, 20, 70), (100, 119, 20, 1),
    (100, 120, 20, 0), (100, 121, 20, 0), (10.2, 0, 2, 12), (0, 2, 0, 0),
])
def test_documented_examples(demand, stock, safety, quantity):
    result = recommend(demand, stock, factor=FACTOR)
    assert (result.safety_stock, result.suggested_quantity) == (safety, quantity)


@pytest.mark.parametrize('demand', ['0.4', '0.6', '2.5', '10.2', '43.16', '99.99'])
def test_shown_numbers_add_up(demand):
    result = recommend(Decimal(demand), 1, factor=FACTOR)
    assert result.safety_stock >= 0
    assert result.suggested_quantity == max(0, result.forecast_demand + result.safety_stock - 1)


def test_missing_values_are_not_zero():
    no_stock = recommend(25, None, factor=FACTOR)
    assert (no_stock.suggested_quantity, no_stock.unavailable_reason) == (None, 'MISSING_STOCK')

    no_forecast = recommend(None, 12, factor=FACTOR)
    assert (no_forecast.forecast_demand, no_forecast.suggested_quantity) == (None, None)
    assert no_forecast.unavailable_reason == 'FORECAST_UNAVAILABLE'
    assert recommend(None, None, factor=FACTOR).unavailable_reason == 'MISSING_STOCK'


@pytest.mark.parametrize('demand', [-1, float('nan'), float('inf'), 'abc'])
def test_invalid_forecast_is_unavailable(demand):
    assert recommend(demand, 5, factor=FACTOR).unavailable_reason == 'FORECAST_UNAVAILABLE'


def test_limited_data_and_determinism():
    first = recommend(10, 0, factor=FACTOR, limited_data=True)
    assert first.forecast_quality == 'LIMITED_DATA'
    assert first == recommend(10, 0, factor=FACTOR, limited_data=True)


@pytest.mark.parametrize('demand', ['0.6', '4.02', '43.16', '99.9', '100', '1234.56'])
def test_following_a_suggestion_never_raises_overstock(demand):
    stocked = target_stock(Decimal(demand), FACTOR)
    assert classify(stocked, 0, Decimal(demand))[0] != 'OVERSTOCK'
