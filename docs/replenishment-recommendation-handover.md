# Replenishment Recommendation - Backend Integration Guide

- **Feature:** Smart Order Recommendation / Demand Planning
- **Related Tasks:**
    - [KHOAI-67](https://rmit-ngkhanggg.atlassian.net/jira/browse/KHOAI-67)
    - [KHOAI-68](https://rmit-ngkhanggg.atlassian.net/jira/browse/KHOAI-68)
    - [KHOAI-69](https://rmit-ngkhanggg.atlassian.net/jira/browse/KHOAI-69)
- **Branch:** `feat/replenishment-recommendation`
- **Prepared by:** Data Science Team
- **Audience:** Backend Developers

---

## 1. Overview

### 1.1 What does replenishment recommendation do?

Demand forecasting tells the application how many units of a product a shop is expected to sell in the upcoming month.

However, knowing expected sales alone is not enough to determine how many units the shop should order.

The application must also consider:

- How many units are currently in stock.
- How much additional stock should be kept as a safety buffer.
- How many units are already on order, if purchase order tracking is available.

The replenishment recommendation calculation combines these values to determine how many units the shop should restock.

### Example

Suppose the system has the following information:

| Information | Quantity |
|---|---:|
| Forecast demand | 100 |
| Safety stock | 20 |
| Current stock | 50 |
| Outstanding orders | 0 |

The application recommends:

`100 + 20 - 50 - 0 = 70 units`

The shop should therefore consider ordering 70 additional units.

### 1.2 What does the backend need to do?

The Data Science team has implemented the calculation independently of the database.

The backend is responsible for:

1. Retrieving the relevant product information.
2. Retrieving current inventory.
3. Retrieving the corresponding demand forecast.
4. Passing the information into the calculation.
5. Returning the result through an API.

**Important:** The backend should import and use the existing calculation. It should not implement the formula again in a separate service.

---

## 2. What Data Science Provides

### 2.1 Main implementation

The calculation module is: `backend/app/replenishment_recommendation.py`

It provides the following function:

```python
recommend(
    demand,
    current_stock,
    factor=None,
    limited_data=False,
)
```

### 2.2 Unit tests

The corresponding unit tests verify:

- Normal replenishment calculations.
- Zero-stock and sufficient-stock scenarios.
- Fractional forecast quantities.
- Missing forecasts.
- Missing inventory.
- Invalid input values.
- Safety stock configuration.
- Limited-quality forecasts.
- Deterministic calculation results.
- Prevention of overstock alerts caused by the recommendation.

The backend team should reuse these tests when integrating the calculation.

---

## 3. Understanding the Calculation

The calculation follows:

$$
Q = \max(0,D+SS-I-O)
$$

Where:

| Symbol | Meaning |
|---|---|
| $Q$ | Suggested replenishment quantity |
| $D$ | Forecast demand |
| $SS$ | Safety stock |
| $I$ | Current stock |
| $O$ | Outstanding purchase order quantity |

### 3.1 Safety stock

Safety stock is additional inventory kept as a buffer in case actual demand is higher than expected.

The current implementation uses a default safety stock factor of 20%.

$$
SS = D \times 0.20
$$

For example:

- Forecast demand: 100 units.
- Safety stock factor: 20%.
- Safety stock: 20 units.

The system therefore aims to maintain 120 units in total.

### 3.2 Whole-unit calculation

Inventory quantities must be whole numbers.

The implementation calculates the target stock using:

$$
T = \lfloor D(1+f) \rfloor
$$

Where $f$ is the safety stock factor.

It then calculates:

$$
Q = \max(0,T-I-O)
$$

For example:

| Information | Value |
|---|---:|
| Forecast demand | 10.2 |
| Safety stock factor | 20% |
| Exact target stock | 12.24 |
| Rounded target stock | 12 |
| Current stock | 0 |
| Suggested quantity | 12 |

The calculation rounds the combined target stock down to a whole unit. This is the current agreed implementation policy.

### 3.3 Important behaviour

The suggested quantity can never be negative.

If the shop already has sufficient stock, the recommendation is zero.

For example:

- Forecast demand: 100.
- Safety stock: 20.
- Current stock: 130.
- Suggested quantity: 0.

The system does not recommend additional inventory when the target stock has already been reached.

---

## 4. Required Inputs

The calculation requires forecast demand and current inventory.

The backend must retrieve these values from the appropriate sources.

| Input | Description | Existing source |
|---|---|---|
| `shop_id` | Identifies the authenticated shop | User session |
| `product_id` | Identifies the product | `products.product_id` |
| Product status | Determines whether product is active | `products.status` |
| `demand` | Expected sales for the upcoming month | Published forecast |
| `current_stock` | Current inventory quantity | `inventory_items.stock_quantity` |
| `on_order` | Quantity already ordered but not yet received | 0 for MVP |
| `limited_data` | Indicates whether the forecast uses limited historical information | Forecast status |

### 4.1 Shop identification

The backend must obtain the shop ID from the authenticated session:

```python
session.shop_id
```

Do not trust a client-provided shop ID.

All inventory and forecast queries must be restricted to the authenticated shop.

### 4.2 Product information

The backend should retrieve active products from the existing `products` table.

Only products with: `status = ACTIVE` should receive replenishment recommendations.

### 4.3 Current inventory

Use the existing: `inventory_items` table.

The relevant field is: `stock_quantity`

The existing inventory repository provides:

```python
get_by_product(shop_id, product_id)
```

This should be reused to retrieve inventory for an individual product.

There is an important distinction:

| Inventory situation | Meaning |
|---|---|
| `stock_quantity = 0` | Valid inventory record with zero units |
| No inventory record | Inventory information is missing |

A missing inventory record must not be treated as zero stock.

When no inventory record exists, pass:

```python
current_stock=None
```

The calculation will return an unavailable recommendation.

### 4.4 Forecast demand

The backend must retrieve the forecast corresponding to:

- The authenticated shop.
- The relevant product.
- The upcoming planning month.

The forecast quantity represents expected units sold during that month.

The backend should use the existing forecast retrieval implementation described in the Demand Forecasting Backend Integration Guide.

### 4.5 Forecast quality

The forecasting system has three statuses:

| Forecast status | Replenishment input |
|---|---|
| `REGULAR` | `limited_data=False` |
| `FALLBACK` | `limited_data=True` |
| `UNAVAILABLE` | `demand=None` |

A fallback forecast can still produce a recommendation.

However, the resulting recommendation must be marked as limited quality.

An unavailable forecast must not produce a fabricated recommendation.

### 4.6 Outstanding purchase orders

Purchase order tracking is not implemented in the current MVP.

Therefore, the backend must use:

```python
on_order = 0
```

The calculation already supports a positive `on_order` value, allowing future purchase order integration without modifying the core formula.

---

## 5. How to Use the Calculation

### 5.1 Import the function

The backend should import:

```python
from app.replenishment import recommend
```

### 5.2 Execute the calculation

Example:

```python
result = recommend(
    demand=100,
    current_stock=50,
    on_order=0,
    limited_data=False,
)
```

The result will contain:

```python
Recommendation(
    current_stock=50,
    forecast_demand=100,
    safety_stock=20,
    suggested_quantity=70,
    forecast_quality="VALID",
    unavailable_reason=None,
)
```

### 5.3 Understanding the returned fields

| Field | Description |
|---|---|
| `current_stock` | Current inventory quantity |
| `forecast_demand` | Forecast demand displayed as a whole-unit quantity |
| `safety_stock` | Additional buffer stock |
| `suggested_quantity` | Number of units recommended for replenishment |
| `forecast_quality` | Quality of the forecast used |
| `unavailable_reason` | Why a recommendation could not be generated |

The returned object is a Python dataclass.

The backend should convert it into the application's API response schema before returning it to the frontend.

### 5.4 Safety stock configuration

The default safety stock factor is 20%.

It can be configured through:

```env
KHOAI_SAFETY_STOCK_FACTOR=0.20
```

If the environment variable is not set, the default factor is used.

This is an application-level configuration. The frontend should not be allowed to override it through individual API requests.

---

## 6. Handling Missing or Invalid Data

The calculation distinguishes between missing information and valid zero values.

### 6.1 Missing inventory

If no inventory record exists, the calculation returns:

```python
Recommendation(
    current_stock=None,
    forecast_demand=100,
    safety_stock=20,
    suggested_quantity=None,
    forecast_quality="VALID",
    unavailable_reason="MISSING_STOCK",
)
```

The backend should expose the unavailable reason to the frontend.

### 6.2 Missing forecast

If no valid forecast exists:

```python
result = recommend(
    demand=None,
    current_stock=50,
)
```

The calculation returns:

```python
Recommendation(
    current_stock=50,
    forecast_demand=None,
    safety_stock=None,
    suggested_quantity=None,
    forecast_quality="UNAVAILABLE",
    unavailable_reason="FORECAST_UNAVAILABLE",
)
```

### 6.3 Limited-quality forecast

If the forecast was generated using limited historical data:

```python
result = recommend(
    demand=100,
    current_stock=50,
    limited_data=True,
)
```

The calculation can still produce:

- Suggested quantity: 70.
- Forecast quality: `LIMITED_DATA`.

The backend must preserve this quality status.

### 6.4 Handling invalid inputs

| Condition | Expected behaviour |
|---|---|
| Missing forecast | Recommendation unavailable |
| Negative forecast demand | Recommendation unavailable |
| NaN or infinite demand | Recommendation unavailable |
| Missing inventory record | Recommendation unavailable |
| Zero inventory | Valid input |
| Zero forecast demand | Valid input |
| Negative inventory quantity | Reject as invalid input |
| Negative on-order quantity | Reject as invalid input |
| Invalid safety stock factor | Reject as invalid configuration |

The backend should validate database records and handle exceptions appropriately rather than returning misleading recommendation values.

### 6.5 Important distinction: zero versus unavailable

This is one of the most important integration requirements.

| Result | Meaning |
|---|---|
| `suggested_quantity = 70` | Recommend ordering 70 units |
| `suggested_quantity = 0` | No additional order is required |
| `suggested_quantity = null` | A recommendation cannot be generated |

Never convert an unavailable recommendation into zero.

---

## 7. Backend Integration Flow

The backend should follow this sequence when generating replenishment recommendations.

1. Authenticate the user.
2. Retrieve the authenticated shop ID.
3. Retrieve active products belonging to that shop.
4. Retrieve current inventory for each product.
5. Retrieve the published forecast for each product.
6. Validate the forecast month and quality.
7. Pass the required values into `recommend()`.
8. Convert the returned result into the API response.
9. Return the recommendations to the frontend.

### Example integration

The following is illustrative pseudocode. It demonstrates the intended integration, not a new existing backend service.

```python
from app.replenishment import recommend

result = recommend(
    demand=forecast.predicted_quantity,
    current_stock=inventory.stock_quantity,
    on_order=0,
    limited_data=forecast.status == "FALLBACK",
)
```

The backend must handle missing inventory and missing forecasts before accessing their fields.

For example, if the inventory record does not exist, pass `current_stock=None`. If the forecast is unavailable, pass `demand=None`.

The calculation should remain independent of database access.

---

## 8. Proposed API Response

The following response structure is recommended for the backend API.

The exact endpoint and response schema should follow the project's existing API conventions.

### 8.1 Successful recommendation

```json
{
  "product_id": "550e8400-e29b-41d4-a716-446655440001",
  "forecast_month": "2027-01",
  "current_stock": 50,
  "forecast_demand": 100,
  "safety_stock": 20,
  "suggested_quantity": 70,
  "forecast_quality": "VALID",
  "unavailable_reason": null
}
```

### 8.2 No replenishment required

```json
{
  "product_id": "550e8400-e29b-41d4-a716-446655440001",
  "forecast_month": "2027-01",
  "current_stock": 130,
  "forecast_demand": 100,
  "safety_stock": 20,
  "suggested_quantity": 0,
  "forecast_quality": "VALID",
  "unavailable_reason": null
}
```

### 8.3 Limited-quality recommendation

```json
{
  "product_id": "550e8400-e29b-41d4-a716-446655440001",
  "forecast_month": "2027-01",
  "current_stock": 50,
  "forecast_demand": 100,
  "safety_stock": 20,
  "suggested_quantity": 70,
  "forecast_quality": "LIMITED_DATA",
  "unavailable_reason": null
}
```

### 8.4 Unavailable recommendation

```json
{
  "product_id": "550e8400-e29b-41d4-a716-446655440001",
  "forecast_month": "2027-01",
  "current_stock": null,
  "forecast_demand": 100,
  "safety_stock": 20,
  "suggested_quantity": null,
  "forecast_quality": "VALID",
  "unavailable_reason": "MISSING_STOCK"
}
```

These are proposed API response examples, not existing API endpoints or schemas.

The backend should preserve the field meanings even if it adapts the response structure.

---

## 9. Testing Requirements

The calculation already has unit tests. The backend must verify that the function works correctly when integrated with actual database records and API requests.

### 9.1 Run the calculation tests

From the backend directory:

```bash
pytest -v tests/test_replenishment_recommendation.py
```

### 9.2 Required calculation scenarios

| Scenario | Forecast demand | Current stock | Expected suggestion |
|---|---:|---:|---:|
| No stock | 100 | 0 | 120 |
| Low stock | 100 | 2 | 118 |
| Partial stock | 100 | 50 | 70 |
| Almost sufficient | 100 | 119 | 1 |
| Exactly sufficient | 100 | 120 | 0 |
| Overstock | 100 | 121 | 0 |
| Fractional demand | 10.2 | 0 | 12 |
| Zero demand | 0 | 2 | 0 |

These examples use the default 20% safety stock factor and no outstanding purchase orders.

### 9.3 Required integration scenarios

| Scenario | Expected behaviour |
|---|---|
| Active product with valid forecast and inventory | Recommendation is generated |
| Active product with fallback forecast | Recommendation generated with LIMITED_DATA |
| Product with unavailable forecast | Recommendation unavailable |
| Product with missing inventory | MISSING_STOCK |
| Product with zero inventory | Calculation proceeds normally |
| Product with sufficient inventory | Suggested quantity is zero |
| Inactive product | Excluded |
| Product belonging to another shop | Access rejected or excluded |
| Positive outstanding purchase quantity | Quantity is deducted from the recommendation |

### 9.4 API testing

Verify that:

- The API returns the expected fields.
- The forecast month is correct.
- The safety stock and suggested quantity match the calculation.
- Zero and unavailable recommendations are distinguishable.
- Forecast quality is preserved.
- Missing-data reasons are returned correctly.
- Shop-level access restrictions are enforced.

---
