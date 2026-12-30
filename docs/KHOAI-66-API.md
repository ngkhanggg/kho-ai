# KHOAI-66 · Recommendations API (proposed)

For the backend owner of Smart Order Recommendation (KHOAI-63) · [Jira](https://rmit-ngkhanggg.atlassian.net/browse/KHOAI-66)

**Status: proposed.** The endpoint does not exist yet. The recommendation page runs on mock data in this shape and must not be released until it uses the real endpoint.

## Open questions

1. **Where is safety stock stored?** No table has it today. It is separate from `reorder_threshold`, which drives stock alerts.
2. **Can demand be rounded up to a whole unit before the calculation?** Forecast demand is a decimal in the alerts API. Rounding it first means the numbers on screen add up to the suggestion, as acceptance criterion 7 requires.

## Endpoint

GET /api/v1/recommendations returns 200 with the snapshot below.

- Use the existing signed-in session. The server selects the shop. Missing or expired sessions return 401.
- Return every active product in one response, including products with missing data. The page paginates in the browser.
- Return an empty `items` array when the shop has no active products.
- Send `Cache-Control: no-store`, so values are current after a stock change.

### Example response

~~~json
{
  "forecast_period": "2027-01",
  "items": [
    {
      "product_id": "c674814a-7145-4dac-b996-b4ecc280030c",
      "product_name": "Cotton T-Shirt",
      "sku": "CTS-001",
      "current_stock": 18,
      "forecast_demand": 100,
      "safety_stock": 20,
      "suggested_quantity": 102,
      "forecast_quality": "VALID",
      "unavailable_reason": null
    },
    {
      "product_id": "0b0e3f0e-5d0c-4f0e-9a55-0a4f6f1c2d11",
      "product_name": "Wool Scarf",
      "sku": "WSC-006",
      "current_stock": null,
      "forecast_demand": 25,
      "safety_stock": 8,
      "suggested_quantity": null,
      "forecast_quality": "VALID",
      "unavailable_reason": "MISSING_STOCK"
    }
  ]
}
~~~

## Fields

| Field | Type | Rule |
| --- | --- | --- |
| forecast_period | YYYY-MM | Next full calendar month in Vietnam, as in the alerts API. Present even when items is empty |
| current_stock, forecast_demand, safety_stock | Nonnegative integer or null | Null means missing. Do not send 0 for a missing value |
| suggested_quantity | Nonnegative integer or null | max(0, forecast_demand + safety_stock − current_stock). Null if any input is null |
| forecast_quality | VALID, LIMITED_DATA or UNAVAILABLE | Same meaning as in the alerts API |
| unavailable_reason | See below, or null | Set exactly when suggested_quantity is null |

The server calculates `suggested_quantity`. The page displays it and never recalculates it.

If more than one input is missing, return the first reason that applies, in this order:

| unavailable_reason | Missing input | Label on the page |
| --- | --- | --- |
| MISSING_STOCK | current_stock | Stock count missing |
| FORECAST_UNAVAILABLE | forecast_demand | No forecast yet |
| MISSING_SAFETY_STOCK | safety_stock | Safety stock missing |

## Connecting the page

In `frontend/src/api/recommendationsApi.ts`, replace the mock call with `api.get<ApiRecommendationSnapshot>("/api/v1/recommendations", signal)` and delete `frontend/src/assets/recommendationsMock.ts`.
