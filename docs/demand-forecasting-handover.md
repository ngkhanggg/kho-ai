# Demand Forecasting - Backend Integration Guide

- **Feature:** Demand Planning - Demand Forecasting
- **Related Epic:** [KHOAI-153](https://rmit-ngkhanggg.atlassian.net/jira/browse/KHOAI-153)
- **Branch:** `feat/demand-forecasting`
- **Prepared by:** Data Science Team
- **Audience:** Backend Developers

---

## 1. Overview

### 1.1 What does demand forecasting do?

Demand forecasting predicts how many units of each product a shop is expected to sell in the upcoming month.

For example, the system may predict that a shop will sell:

| Product | Forecast month | Expected sales |
|---|---|---:|
| Product A | January 2027 | 100 units |
| Product B | January 2027 | 45 units |
| Product C | January 2027 | 0 units |

These predictions help the application understand future demand rather than relying exclusively on current inventory or historical sales.

The forecasts are also used by other application features, particularly:
- Stock alerts.
- Replenishment recommendations.

### 1.2 What is the backend responsible for?

The Data Science team generates the forecasts. The backend is responsible for making those forecasts available to the application.

The backend must:

1. Retrieve forecasts when application features need them.
1. Handle missing, unavailable, and outdated forecasts.
1. Expose forecast information through the appropriate API endpoints.

**Important:** The backend does not need to implement or understand the forecasting models. It only needs to consume the forecast results.

---

## 2. What Data Science Provides

The Data Science team has implemented the forecasting pipeline in the `data-science` directory.

### 2.1 Relevant files

| File | Purpose |
|------|---------|
| `data-science/05_monthly_forecasting.ipynb` | Generates regular monthly forecasts |
| `data-science/06_short_history_fallback.ipynb` | Handles products with insufficient or no usable sales history |
| `data-science/07_forecast_evaluation.ipynb` | Evaluates forecasting performance |
| `data-science/08_shift_dates.ipynb` | Prepares historical dates for the demo timeline |
| `data-science/forecasting.py` | Contains shared forecasting and evaluation functionality |

### 2.2 Forecast output

The main deliverable consumed by the backend is an all-products forecast dataset.

The current publishing script uses this file by default: `data/processed/lgbm_regressor_all_forecasts.parquet`

The file contains the forecast result for each product.

The selected default forecasting method is LightGBM. An alternative Holt-Winters forecast is also generated, but the backend should consume the selected published artifact rather than combine model outputs.

---

## 3. Understanding Forecast Results

Every product receives a forecast record, even if the system cannot generate a reliable prediction.

There are three possible forecast statuses.

| Status | Meaning | Backend interpretation |
|--------|---------|------------------------|
| `REGULAR` | A normal forecast was successfully generated | Forecast is available |
| `FALLBACK` | A forecast was generated using limited historical information | Forecast is available but has limited quality |
| `UNAVAILABLE` | The system cannot generate a usable forecast | Forecast is unavailable |

### 3.1 Regular forecast

A product receives a regular forecast when sufficient recent sales information is available.

Example:

```json
{
  "sku": "0108775015",
  "forecast_month": "2027-01",
  "history_months": 12,
  "predicted_quantity": 100.5,
  "method": "LIGHTGBM",
  "status": "REGULAR",
  "reason": null
}
```

The backend should store and return this forecast as a normal available prediction.

### 3.2 Fallback forecast

Some products have too little sales history for the regular forecasting method.

Instead of excluding these products entirely, Data Science uses a simpler method based on their available monthly sales.

Example:

```json
{
  "sku": "0153115040",
  "forecast_month": "2027-01",
  "history_months": 2,
  "predicted_quantity": 17.5,
  "method": "MEAN_AVAILABLE",
  "status": "FALLBACK",
  "reason": "limited_history"
}
```

The backend should still make this forecast available to the application.

However, it must preserve its `FALLBACK` status so the application knows that the prediction was generated using limited historical information.

### 3.3 Unavailable forecast

A product may not have enough usable sales information to generate a forecast.

There are two reasons:

| Reason | Meaning |
|---|---|
| `no_sales_history` | The product has no recorded sales history |
| `no_recent_sales` | The product has historical sales but no sales in the recent three-month period |

Example:

```json
{
  "sku": "0123456789",
  "forecast_month": "2027-01",
  "history_months": 0,
  "predicted_quantity": null,
  "method": "NONE",
  "status": "UNAVAILABLE",
  "reason": "no_sales_history"
}
```

The backend must store unavailable forecasts with a NULL quantity.

**IMPORTANT: DO NOT replace unavailable forecasts with zero.**

There is an important distinction:

- `0` means the system successfully predicted zero sales.
- `NULL` means the system could not produce a usable prediction.

These two situations must remain distinguishable throughout the application.

---

## 4. Forecast Data Structure

The generated forecast dataset contains the following columns:

| Field | Type | Description |
|---|---|---|
| `sku` | String | Product SKU |
| `forecast_month` | String (`YYYY-MM`) | Month being predicted |
| `history_months` | Integer | Number of months with recorded sales |
| `predicted_quantity` | Float / nullable | Expected units sold |
| `method` | String | Forecasting method used |
| `status` | String | REGULAR, FALLBACK, or UNAVAILABLE |
| `reason` | String / nullable | Explanation for fallback or unavailable status |

---

## 5. Where Forecasts Are Stored

### 5.1 Existing database implementation

The backend already contains a forecast database model: `backend/app/models.py`

It also contains the corresponding migration: `backend/migrations/versions/9f2a6c1d4b7e_create_demand_forecasts.py`

The migration creates the: `demand_forecasts` table.

The backend should use this implementation rather than creating another forecast table.

### 5.2 Database fields

| Database field | Type | Description |
|----------------|------|-------------|
| `forecast_id` | UUID | Unique forecast record identifier |
| `shop_id` | UUID | Shop associated with the forecast |
| `product_id` | UUID | Product associated with the forecast |
| `forecast_month` | DATE | Target forecast month |
| `predicted_quantity` | NUMERIC(14,2) | Predicted sales quantity; nullable |
| `method` | VARCHAR(20) | Forecasting method |
| `status` | VARCHAR(12) | Forecast availability status |
| `reason` | VARCHAR(32) | Fallback or unavailable reason |
| `run_at` | TIMESTAMPTZ | Time the forecast was published |

### 5.3 How does SKU mapping work?

The Data Science dataset uses SKU, while the application database uses product UUID.

The backend must map: `(shop_id, sku) → product_id`

The existing persistence implementation performs this mapping using the products belonging to the selected shop.

This is important because forecasts must never be associated with the wrong shop or product.

Unknown SKUs are skipped and counted rather than inserted as invalid product references.

### 5.4 Existing database constraints

The current migration includes:

- A unique constraint on `(shop_id, product_id, forecast_month)`.
- Validation of allowed forecast statuses.
- A non-negative forecast quantity constraint.
- A requirement that unavailable forecasts have NULL quantities.

Consequently, there should only be one current forecast record for each product and forecast month within a shop.

---

## 6. How to Publish Forecasts

### 6.1 Existing publishing script

The backend already contains: `backend/scripts/seed_forecasts.py`

This script reads the generated Parquet dataset and saves its forecast records into PostgreSQL.

It handles:

1. Reading the forecast file.
2. Mapping SKUs to product UUIDs.
3. Validating forecast records.
4. Converting forecast months and quantities into database-compatible values.
5. Saving or updating the records.

### 6.2 Default command

Run from the backend directory:

```bash
python -m scripts.seed_forecasts
```

By default, the script reads: `data/processed/lgbm_regressor_all_forecasts.parquet`

To provide a different file:

```bash
python -m scripts.seed_forecasts path/to/forecast_file.parquet
```

To publish forecasts for a specific shop:

```bash
python -m scripts.seed_forecasts \
  path/to/forecast_file.parquet \
  --shop-id YOUR_SHOP_UUID
```

The script currently defaults to the demo shop if no shop ID is provided.

### 6.3 What happens when forecasts are published?

The publishing script uses an upsert operation.

This means:

- If a forecast record does not exist, it is inserted.
- If the same product and forecast month already exist, the existing record is updated.

For example, publishing January 2027 forecasts twice will update the January 2027 records rather than creating duplicate records.

The persistence function returns the number of saved records and the number of skipped unknown SKUs.

### 6.4 Publishing requirements

Before publishing, verify:

- The forecast file exists.
- The database migration has been applied.
- The target shop exists.
- The target products exist in the shop.
- Forecast statuses and quantities are valid.
- The forecast month is correct.
- There are no duplicate product-month records in the incoming dataset.

The publishing operation should run within a database transaction so an invalid batch does not leave partially published forecasts.

---

## 7. How to Retrieve Forecasts

### 7.1 Existing retrieval module

The backend already contains: `backend/app/forecast_store.py`

It provides the following function:

```python
get_forecasts(
    db,
    shop_id,
    month,
    product_ids=None,
)
```

This function retrieves forecasts for:

- A specific shop.
- A specific forecast month.
- Optionally, a list of product IDs.

The result is keyed by product UUID and contains the stored forecast information.

The module also provides:

```python
save_forecasts(db, shop_id, rows, run_at)
```

This function is responsible for saving forecast records.

### 7.2 Example usage

```python
forecasts = get_forecasts(
    db=db,
    shop_id=session.shop_id,
    month=target_month,
)
```

The backend can then retrieve an individual product's forecast:

```python
forecast = forecasts.get(product_id)
```

If no record exists for that product, the result is absent.

The backend must treat this as an unavailable forecast rather than assuming demand is zero.

### 7.3 Forecast quality mapping

The existing alert integration uses the following mapping:

| Stored status | Application quality |
|---|---|
| `REGULAR` | `VALID` |
| `FALLBACK` | `LIMITED_DATA` |
| `UNAVAILABLE` | `UNAVAILABLE` |

This allows other application components to consume forecast results without needing to understand the forecasting methods themselves.

---

## 8. Forecast Freshness and Expiration

Forecasts are generated for a particular target month. They should not be used indefinitely.

The existing stock-alert integration calculates the next calendar month using the shop timezone (currently UTC+07:00).

For example:

- Current planning month: December 2026
- Target forecast month: January 2027

The existing implementation considers a forecast valid until the end of its target month.

For a January 2027 forecast, its expiration is February 1, 2027 at 00:00 in UTC+07:00.

The current eligibility condition is: `run_at <= now < expires_at`

In practical terms:

- A forecast published in the future must not be used.
- An expired forecast must not be used.
- A forecast for the wrong month must not be used.

The existing stock-alert integration implements this behaviour in:

`backend/app/alert_forecasts.py`

Other application features should follow the same agreed forecast-period and freshness rules.

---

## 9. Existing Application Integration

The backend already integrates forecasts with the stock alert system.

Relevant files:

- `backend/app/stock_alerts.py`
- `backend/app/alert_forecasts.py`
- `backend/app/alert_router.py`

### 9.1 Existing API endpoint

The application currently exposes: `GET /api/v1/alerts`

This endpoint retrieves forecasts and uses them when assessing stock conditions.

Its general workflow is:

1. Identify the authenticated shop.
1. Calculate the next forecast month.
1. Retrieve published forecasts.
1. Retrieve products and current inventory.
1. Evaluate stock conditions.
1. Return the relevant stock alerts.

### 9.2 Existing alert response

The alert assessment includes information such as:

| Field | Description |
|---|---|
| `product_id` | Product UUID |
| `product_name` | Product name |
| `quantity` | Current inventory |
| `forecast_period` | Target forecast month |
| `forecast_demand` | Forecasted sales |
| `forecast_quality` | VALID, LIMITED_DATA, or UNAVAILABLE |
| `display_state` | Stock display state |
| `reason_code` | Explanation of the alert state |

### 9.3 Important API distinction

`GET /api/v1/alerts` is a stock-alert endpoint, not a general demand forecasting endpoint.

It does not necessarily return every product's forecast.

If the frontend requires a separate screen displaying forecasts for all products, the backend must implement a dedicated forecast retrieval endpoint or another agreed API response.

The endpoint should support:

- Authenticated shop-level access.
- Forecast month filtering.
- Product identification.
- Forecast quantity.
- Forecast method and status.
- Forecast quality and unavailable reason.

This endpoint is additional work only if required by the agreed frontend requirements.

---
