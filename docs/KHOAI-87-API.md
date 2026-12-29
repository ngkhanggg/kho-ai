# KHOAI-87 · Stock alerts API

For Hiên (KHOAI-88) and Tuấn (KHOAI-89) · PR 1 · [Jira](https://rmit-ngkhanggg.atlassian.net/browse/KHOAI-87)

Use the existing signed-in session and same-origin writes. The server selects the shop. All IDs are UUID strings. Missing or expired sessions return 401.

## Hiên · Inventory UI

- GET /api/v1/alerts returns 200 with the snapshot below. Use the server counts and display states across Inventory. Refresh after successful writes and acknowledgement. While alerts are visible, check for changes every second. Measure the two-second target from commit to visible update.
- PATCH /api/v1/alerts/{alert_id}/acknowledge takes no body. A successful first or repeated request returns 204 with no body. Refresh on 404 (unknown, resolved, suspended or outside this shop). Acknowledgement affects only the occurrence identified by alert_id.
- POST /api/v1/products and PATCH /api/v1/products/{product_id} accept reorder_threshold as a nonnegative integer or null. PATCH omission keeps the saved value. Null restores the default of 3. Zero suppresses early Low stock warnings. Product responses expose the saved value, including null. Alert rows expose the effective threshold. Invalid values return 422.

### Example response for December 2026

~~~json
{
  "counts": {
    "low_stock": 1,
    "overstock": 0,
    "unread": 1
  },
  "items": [
    {
      "alert_id": "7ba78264-152a-4fc5-83fa-76ee89ac82cb",
      "product_id": "c674814a-7145-4dac-b996-b4ecc280030c",
      "product_name": "Cotton T-Shirt",
      "quantity": 3,
      "reorder_threshold": 3,
      "forecast_period": "2027-01",
      "forecast_demand": "100",
      "forecast_quality": "VALID",
      "alert_type": "LOW_STOCK",
      "display_state": "LOW_STOCK",
      "reason_code": "AT_OR_BELOW_THRESHOLD",
      "acknowledged": false
    }
  ]
}
~~~

items includes active alerts and data gaps. Fully assessed Normal products and inactive products are omitted. An empty array means no alerts or gaps. Only rows with an alert_id contribute to counts. Acknowledged alerts remain visible. Use product_id as the row key. Show the forecast status even on Low stock rows. The forecast period is the next full calendar month in Vietnam. Demand is a decimal string in units or null.

| display_state | alert_type | reason_code |
| --- | --- | --- |
| OUT_OF_STOCK | LOW_STOCK | ZERO_STOCK |
| LOW_STOCK | LOW_STOCK | AT_OR_BELOW_THRESHOLD or LOW_STOCK_PRIORITY when both rules match |
| OVERSTOCK | OVERSTOCK | ABOVE_FORECAST_LIMIT |
| STOCK_UNKNOWN | null | MISSING_STOCK |
| OVERSTOCK_UNAVAILABLE | null | FORECAST_UNAVAILABLE |

Forecast quality is VALID, LIMITED_DATA (show “Limited data”) or UNAVAILABLE. Explain LOW_STOCK_PRIORITY with both threshold and demand. A gap has null alert_id, alert_type and acknowledged. A valid zero demand is usable. Compare against 120% of demand before rounding.

## Tuấn · Verification

Use [the fixtures](../backend/tests/fixtures/KHOAI-87-fixtures.json) for mock responses and classification cases. Use `response` for a single low item and `mock_snapshot` for a mixed list with an acknowledged item, a fallback and a forecast gap. Each quantity in `cases` is an independent input. Unless specified, use an active product and a matching valid forecast. The test suite also exercises the lifecycle below.

| ID | Action | Expected result |
| --- | --- | --- |
| L01 | Commit 4 → 3 with threshold 3 | One unread Low stock alert within 2 s in the open UI |
| L02 | Acknowledge twice at 3, reload, then sell down to 2 and 0 | Same ID, unread drops once, final label Out of stock |
| L03 | Recover to 4, then return to 3 | Clear, then new unread ID |
| L04 | Change 3 → 121 with demand 100 | One new unread Overstock occurrence |
| L05 | At 121 change demand 100 → 110 | Clear on refresh, stock unchanged |
| L06 | Archive an acknowledged item | Clear and exclude |
| L07 | Roll back stock change, refresh twice | No change or duplicate |
| L08 | Read and acknowledge from a second shop | Hidden from list, PATCH returns 404 |
| L09 | Threshold 0, demand 100, sell 3 → 2 → 1 → 0 | First alert at 0 within 2 s |
| L10 | Remove stock record, then restore same condition | Suspend, exclude from counts, restore same ID and acknowledgement |
| L11 | Lose demand during Overstock and restore it | Resolve, then new unread ID if still over limit |

For controlled local runs, set KHOAI_ALERT_FORECASTS to the absolute path of a JSON file inside the backend environment containing the forecasts array from the fixtures as the top-level JSON list. Substitute the test shop and product IDs, next month and current timestamps. Use a disposable test database. Refresh after each change. Omit the variable for unavailable forecasts. The two approved data-loss behaviors are covered by L10 and L11. The test adapter accepts an explicit expiry and fallback flag. Live publication and FR-23 verification with Khang belong to PR 2. Suggested order quantities are independent.
