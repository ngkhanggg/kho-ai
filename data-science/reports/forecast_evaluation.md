# Forecast evaluation (KHOAI-161)

Test months: 2020-05 to 2020-08, rolling one month ahead.
Population: 3+ months of history and a sale in the previous 3 months (69.8% of units sold by recently active products).

| Model | WAPE | MAE | Bias % |
|---|---|---|---|
| lightgbm | 0.504 | 12.93 | -21.2 |
| last_month | 0.696 | 17.84 | 20.7 |
| holt_no_season | 0.740 | 18.98 | 22.2 |
| holt_winters | 0.742 | 19.03 | 24.0 |
| seasonal_naive | 1.849 | 47.43 | 135.0 |

Holt-Winters, target of 10% below seasonal naive: MET (59.9%).
LightGBM against Holt-Winters: 32.1% lower WAPE.
Holt-Winters settings: {'alpha': 0.9, 'beta': 0.2, 'season_weight': 0.25}. Seasonality is estimated per category.