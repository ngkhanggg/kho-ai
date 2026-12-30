import numpy as np
import pandas as pd

from lightgbm import LGBMRegressor

ACTIVE_WINDOW = 3
MIN_HISTORY = 3
SEED = 42

PARAMS = dict(
    n_estimators=400,
    learning_rate=0.03,
    num_leaves=63,
    min_child_samples=100,
    subsample=0.9,
    subsample_freq=1,
    colsample_bytree=0.9,
    random_state=SEED,
    deterministic=True,
    force_col_wise=True,
    verbosity=-1
)


def validate(daily, products):
    if daily[['date', 'sku', 'quantity_sold']].isna().any().any():
        raise ValueError('Missing values in sales')
    if (daily['quantity_sold'] <= 0).any():
        raise ValueError('Non-positive quantities in sales')
    if daily.duplicated(['date', 'sku']).any():
        raise ValueError('Duplicate date-SKU rows')
    if products['sku'].duplicated().any():
        raise ValueError('Duplicate SKUs in products')
    if not set(daily['sku'].astype(str)) <= set(products['sku'].astype(str)):
        raise ValueError('Sales reference unknown products')


class Panel:
    def __init__(self, daily, products, as_of):
        as_of = pd.Period(as_of, 'M')

        if daily['date'].max() < as_of.end_time.normalize():
            raise ValueError(f"{as_of} is not a complete month in the data")

        month = daily['date'].dt.to_period('M')
        start = daily['date'].min()
        first_full = start.to_period('M') + (0 if start.day == 1 else 1)
        d = daily[(month >= first_full) & (month <= as_of)].copy()
        d['month'] = d['date'].dt.to_period('M')

        self.months = pd.period_range(first_full, as_of, freq='M')

        def wide(frame, agg):
            t = frame.pivot_table(
                index='sku',
                columns='month',
                values='quantity_sold',
                aggfunc=agg,
                fill_value=0
            )

            return t.reindex(columns=self.months, fill_value=0)

        sales = wide(d, 'sum')

        self.skus = sales.index
        self.sales = sales.to_numpy('float32')
        self.launched = np.maximum.accumulate(self.sales > 0, axis=1)
        self.S = np.where(self.launched, self.sales, np.nan)

        days_left = d['date'].dt.days_in_month - d['date'].dt.day
        align = lambda t: t.reindex(self.skus, fill_value=0).to_numpy('float32')

        self.last7 = align(wide(d[days_left < 7], 'sum'))
        self.last14 = align(wide(d[days_left < 14], 'sum'))
        self.ndays = align(wide(d, 'count'))

        cat = products.assign(sku=products['sku'].astype(str)).set_index('sku')['category']
        self.category = cat.reindex(self.skus).astype('category').cat.codes.to_numpy()

    def active(self, i):
        return np.flatnonzero(self.sales[:, max(0, i - ACTIVE_WINDOW + 1):i + 1].sum(axis=1) > 0)

    def history(self, r, i):
        return self.launched[r, :i + 1].sum(axis=1)

    def features(self, i):
        r, S = self.active(i), self.S

        X = {}
        for lag in (1, 2, 3, 6, 12):
            X[f'lag_{lag}'] = S[r, i - lag + 1] if i - lag + 1 >= 0 else np.full(len(r), np.nan)

        for w in (3, 6, 12):
            X[f'mean_{w}'] = np.nanmean(S[r, max(0, i - w + 1):i + 1], axis=1)

        X['last7'], X['last14'] = self.last7[r, i], self.last14[r, i]
        X['selling_days'] = self.ndays[r, i]
        X['age'] = self.history(r, i)
        X['category'] = self.category[r]
        X['target_month'] = np.full(len(r), (self.months[i] + 1).month)

        cur = pd.Series(self.sales[:, i]).groupby(self.category).sum()
        prev = pd.Series(self.sales[:, i - 1]).groupby(self.category).sum()
        X['category_trend'] = (cur / prev.clip(lower=1)).reindex(self.category[r]).to_numpy()

        return r, pd.DataFrame(X)


def lgbm_regressor_predict(panel, o, objective='mae', use_log=True):
    if o < 3:
        raise ValueError('Require at least 4 months of history to train')

    rows = [(i, *panel.features(i)) for i in range(2, o)]
    X = pd.concat([x for _, _, x in rows], ignore_index=True)
    y = np.concatenate([panel.sales[r, i + 1] for i, r, _ in rows])

    model = LGBMRegressor(objective=objective, **PARAMS)
    model.fit(X, np.log1p(y) if use_log else y, categorical_feature=['category'])

    r, X_pred = panel.features(o)
    p = model.predict(X_pred)

    return r, np.clip(np.expm1(p) if use_log else p, 0, None)


def holt_winters_predict(panel, o, alpha, beta, season_weight, phi=0.9):
    if o < 11:
        raise ValueError('Require at least 12 months to estimate seasonality')

    r = panel.active(o)

    totals = pd.DataFrame(panel.sales[:, o - 11:o + 1]).groupby(panel.category).sum()
    index = totals.div(totals.mean(axis=1).clip(lower=1e-9), axis=0)
    index = (1 + season_weight * (index - 1)).clip(0.2, 5)
    index = index.loc[panel.category[r]].to_numpy()

    season = lambda t: index[:, (t - (o - 11)) % 12]

    level = np.full(len(r), np.nan)
    trend = np.zeros(len(r))
    for t in range(o + 1):
        x = panel.S[r, t] / season(t)

        seen, first = ~np.isnan(x), np.isnan(level)
        new = np.where(first, x, alpha * x + (1 - alpha) * (level + phi * trend))
        new_trend = np.where(first, 0, beta * (new - level) + (1 - beta) * phi * trend)

        level = np.where(seen, new, level)
        trend = np.where(seen, new_trend, trend)

    return r, np.clip((level + phi * trend) * season(o + 1), 0, None)


def tune_holt_winters(daily, products, as_of, n_months=3):
    panel = Panel(daily, products, as_of)
    end = len(panel.months) - 1

    best = None
    best_error = np.inf

    for alpha in (0.3, 0.6, 0.9):
        for beta in (0.05, 0.2, 0.4):
            for weight in (0.25, 0.5, 0.75, 1.0):
                error = 0.0
                for o in range(end - n_months, end):
                    r, p = holt_winters_predict(panel, o, alpha, beta, weight)
                    keep = panel.history(r, o) >= MIN_HISTORY
                    error += np.abs(panel.sales[r, o + 1] - p)[keep].sum()
                if error < best_error:
                    best, best_error = dict(alpha=alpha, beta=beta, season_weight=weight), error
    return best


def regular_forecast(daily, products, as_of, method='HOLT_WINTERS'):
    """KHOAI-159: Next-month model forecast for SKUs with enough history."""

    panel = Panel(daily, products, as_of)
    o = len(panel.months) - 1

    if method == 'HOLT_WINTERS':
        r, p = holt_winters_predict(panel, o, **tune_holt_winters(daily, products, as_of))
    elif method == 'LIGHTGBM':
        r, p = lgbm_regressor_predict(panel, o)
    else:
        raise ValueError(f'Unknown method {method}')

    keep = panel.history(r, o) >= MIN_HISTORY

    return pd.DataFrame({
        'sku': panel.skus[r][keep],
        'forecast_month': str(panel.months[o] + 1),
        'predicted_quantity': p[keep].round(2), 'method': method,
        'status': 'REGULAR'
    })


def all_forecasts(daily, products, as_of, regular=None):
    """KHOAI-160: Exactly one row per product, with fallback and unavailable cases."""

    panel = Panel(daily, products, as_of)
    o = len(panel.months) - 1

    if regular is None:
        regular = regular_forecast(daily, products, as_of)

    every = pd.Index(products['sku'].astype(str), name='sku')
    r = np.arange(len(panel.skus))
    history = pd.Series(panel.history(r, o), index=panel.skus).reindex(every, fill_value=0)
    mean = pd.Series(np.nanmean(np.where(panel.launched.any(axis=1)[:, None], panel.S, 0), axis=1), index=panel.skus)

    out = pd.DataFrame(index=every)
    out['forecast_month'] = str(panel.months[o] + 1)
    out['history_months'] = history
    out['predicted_quantity'] = np.nan
    out['method'], out['status'] = 'NONE', 'UNAVAILABLE'
    out['reason'] = np.where(history == 0, 'no_sales_history', 'no_recent_sales')

    reg = regular.set_index('sku')
    out.loc[reg.index, ['predicted_quantity', 'method', 'status']] = reg[['predicted_quantity', 'method', 'status']]
    out.loc[reg.index, 'reason'] = ''

    short = out.index[(history >= 1) & (history < MIN_HISTORY)]
    out.loc[short, 'predicted_quantity'] = mean.reindex(short).round(2)
    out.loc[short, ['method', 'status', 'reason']] = ['MEAN_AVAILABLE', 'FALLBACK', 'limited_history']

    return out.reset_index()


def check_forecasts(f):
    """Return a list of validity problems (empty means valid)."""
    q, unavailable = f['predicted_quantity'], f['status'] == 'UNAVAILABLE'

    problems = {
        'Duplicate product-month rows': f.duplicated(['sku', 'forecast_month']).any(),
        'Unknown status': (~f['status'].isin(['REGULAR', 'FALLBACK', 'UNAVAILABLE'])).any(),
        'Missing or infinite quantity': (~np.isfinite(q[~unavailable])).any(),
        'Negative quantity': (q.dropna() < 0).any(),
        'Unavailable row with a quantity': q[unavailable].notna().any(),
    }

    return [name for name, bad in problems.items() if bad]


def backtest(daily, products, target_months, hw_params):
    """KHOAI-161: rolling one-month-ahead predictions with actuals."""

    out = []
    for target in pd.PeriodIndex(target_months, freq='M'):
        panel = Panel(daily, products, target)
        o = len(panel.months) - 2

        r, p = lgbm_regressor_predict(panel, o)
        _, hw = holt_winters_predict(panel, o, **hw_params)
        _, flat = holt_winters_predict(panel, o, **{**hw_params, 'season_weight': 0})

        year_ago = panel.S[r, o - 11] if o >= 11 else np.full(len(r), np.nan)
        last = panel.sales[r, o]
        out.append(pd.DataFrame({
            'sku': panel.skus[r], 'month': str(target), 'history_months': panel.history(r, o),
            'actual': panel.sales[r, o + 1], 'holt_winters': hw, 'lightgbm': p, 'holt_no_season': flat,
            'seasonal_naive': np.where(np.isnan(year_ago), last, year_ago), 'last_month': last,
            'mean_available': np.nanmean(panel.S[r, :o + 1], axis=1)}))

    return pd.concat(out, ignore_index=True)


def score(frame, models):
    a = frame['actual']
    return pd.DataFrame({
        m: {
            'WAPE': (frame[m] - a).abs().sum() / a.sum(),
            'MAE': (frame[m] - a).abs().mean(),
            'Bias %': (frame[m].sum() - a.sum()) / a.sum() * 100
        } for m in models
    }).T.sort_values('WAPE')
