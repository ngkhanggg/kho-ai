import numpy as np
import pandas as pd

import pytest

import forecasting as fc


@pytest.fixture(scope='module')
def data():
    g = np.random.default_rng(0)
    days = pd.date_range('2018-10-01', '2020-05-31')
    frames = [pd.DataFrame({'date': days, 'sku': f'{i:010d}', 'quantity_sold': g.poisson(3, len(days)) + 1}) for i in range(40)]
    one = lambda sku, start, end: pd.DataFrame({'date': pd.date_range(start, end), 'sku': sku, 'quantity_sold': 2})
    frames += [one('NEW', '2020-03-01', '2020-04-30'), one('OLD', '2018-10-01', '2019-03-31')]
    daily = pd.concat(frames, ignore_index=True)
    skus = list(daily['sku'].unique()) + ['NEVER']
    return daily, pd.DataFrame({'sku': skus, 'category': 'top'})


@pytest.fixture(scope='module')
def result(data):
    return fc.all_forecasts(*data, '2020-04')


def test_one_valid_row_per_product(data, result):
    assert sorted(result['sku']) == sorted(data[1]['sku'])
    assert fc.check_forecasts(result) == []


def test_targets_next_month(result):
    assert set(result['forecast_month']) == {'2020-05'}


def test_statuses(result):
    r = result.set_index('sku')
    assert r.loc['0000000001', 'status'] == 'REGULAR'
    assert r.loc['NEW', 'status'] == 'FALLBACK'
    assert r.loc['NEW', 'predicted_quantity'] == 61        # (31 days + 30 days) * 2 / 2 months
    assert r.loc['OLD', 'reason'] == 'no_recent_sales'
    assert r.loc['NEVER', 'reason'] == 'no_sales_history'
    assert np.isnan(r.loc['NEVER', 'predicted_quantity'])


def test_future_sales_do_not_change_forecast(data, result):
    daily, products = data
    changed = daily.copy()
    changed.loc[changed['date'] > '2020-04-30', 'quantity_sold'] *= 100
    pd.testing.assert_frame_equal(fc.all_forecasts(changed, products, '2020-04'), result)


def test_incomplete_month_rejected(data):
    with pytest.raises(ValueError):
        fc.Panel(*data, '2020-06')


def test_invalid_sales_rejected(data):
    daily, products = data
    bad = daily.copy()
    bad.loc[0, 'quantity_sold'] = -1
    with pytest.raises(ValueError):
        fc.validate(bad, products)


def test_invalid_output_detected(result):
    bad = result.copy()
    bad.loc[0, 'predicted_quantity'] = -5
    assert 'negative quantity' in fc.check_forecasts(bad)


def test_score_by_hand():
    s = fc.score(pd.DataFrame({'actual': [10, 30], 'm': [8, 36]}), ['m'])
    assert s.loc['m', 'WAPE'] == pytest.approx(8 / 40)
    assert s.loc['m', 'Bias %'] == pytest.approx(10)


def test_holt_winters_on_flat_sales(data):
    daily, products = data
    flat = daily.assign(quantity_sold=daily['date'].dt.days_in_month)
    flat['quantity_sold'] = 2
    panel = fc.Panel(flat, products, '2020-04')
    r, p = fc.holt_winters_predict(panel, len(panel.months) - 1, 0.6, 0.2, 0)
    assert p[list(panel.skus[r]).index('0000000001')] == pytest.approx(60, abs=3)


def test_lightgbm_still_available(data):
    f = fc.regular_forecast(*data, '2020-04', method='LIGHTGBM')
    assert set(f['method']) == {'LIGHTGBM'}
