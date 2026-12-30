from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.alert_forecasts import Forecast, load_forecasts, next_period
from app.models import InventoryItem, Product, StockAlert


class Assessment(BaseModel):
    product_id: UUID
    product_name: str
    quantity: int | None
    reorder_threshold: int
    forecast_period: str
    forecast_demand: Decimal | None
    forecast_quality: str
    alert_type: str | None
    display_state: str
    reason_code: str
    alert_id: UUID | None = None
    acknowledged: bool | None = None


def classify(quantity: int | None, threshold: int, demand: Decimal | None):
    if quantity is None:
        return None, "STOCK_UNKNOWN", "MISSING_STOCK"
    if quantity == 0:
        return "LOW_STOCK", "OUT_OF_STOCK", "ZERO_STOCK"
    over = demand is not None and quantity > demand * Decimal("1.20")
    if quantity <= threshold:
        reason = "LOW_STOCK_PRIORITY" if over else "AT_OR_BELOW_THRESHOLD"
        return "LOW_STOCK", "LOW_STOCK", reason
    if demand is None:
        return None, "OVERSTOCK_UNAVAILABLE", "FORECAST_UNAVAILABLE"
    if over:
        return "OVERSTOCK", "OVERSTOCK", "ABOVE_FORECAST_LIMIT"
    return None, "NORMAL", "WITHIN_LIMITS"


def assess(product: Product, quantity: int | None, period: str, forecast: Forecast | None):
    threshold = 3 if product.reorder_threshold is None else product.reorder_threshold
    demand = forecast.demand if forecast else None
    quality = "UNAVAILABLE"
    if forecast:
        quality = "LIMITED_DATA" if forecast.fallback else "VALID"
    alert_type, state, reason = classify(quantity, threshold, demand)
    return Assessment(
        product_id=product.product_id, product_name=product.product_name,
        quantity=quantity, reorder_threshold=threshold, forecast_period=period,
        forecast_demand=demand, forecast_quality=quality,
        alert_type=alert_type, display_state=state, reason_code=reason,
    )


def inventory_query(shop_id: UUID):
    return (
        select(Product, InventoryItem.stock_quantity, StockAlert)
        .outerjoin(InventoryItem, and_(
            InventoryItem.product_id == Product.product_id,
            InventoryItem.shop_id == Product.shop_id,
        ))
        .outerjoin(StockAlert, and_(
            StockAlert.product_id == Product.product_id,
            StockAlert.shop_id == Product.shop_id,
            StockAlert.resolved_at.is_(None),
        ))
        .where(Product.shop_id == shop_id)
        .execution_options(populate_existing=True)
    )


def with_occurrence(item: Assessment, current: StockAlert | None) -> Assessment:
    if current and item.alert_type:
        item.alert_id = current.alert_id
        item.acknowledged = current.acknowledged_at is not None
    return item


def sync_product(db: Session, shop_id: UUID, product_id: UUID) -> Assessment | None:
    # All writers serialize on the product before reading the latest occurrence.
    # Keep this in the caller's transaction so failed sales roll back alerts too.
    db.flush()
    locked = db.scalar(
        select(Product.product_id)
        .where(Product.shop_id == shop_id, Product.product_id == product_id)
        .with_for_update(key_share=True)
    )
    if locked is None:
        return None
    product, quantity, current = db.execute(
        inventory_query(shop_id).where(Product.product_id == product_id)
    ).one()
    now = datetime.now(timezone.utc)
    item = None
    if product.status == "ACTIVE":
        period = next_period(now)
        forecast = load_forecasts(db, shop_id, period, now, [product_id]).get(product_id)
        item = assess(product, quantity, period, forecast)
        if quantity is None:
            # Suspended occurrences retain their identity and acknowledgement.
            return item
    desired = item.alert_type if item else None
    if current and current.alert_type != desired:
        current.resolved_at = now
        db.flush()
        current = None
    if desired and current is None:
        current = StockAlert(shop_id=shop_id, product_id=product_id, alert_type=desired)
        db.add(current)
        db.flush()
    return with_occurrence(item, current) if item else None


def list_assessments(db: Session, shop_id: UUID) -> list[Assessment]:
    now = datetime.now(timezone.utc)
    period = next_period(now)
    forecasts = load_forecasts(db, shop_id, period, now)
    rows = db.execute(
        inventory_query(shop_id).where(Product.status == "ACTIVE").order_by(Product.product_id)
    ).all()
    items = []
    for product, quantity, current in rows:
        item = assess(product, quantity, period, forecasts.get(product.product_id))
        # Reconcile existing inventory, forecast expiry and controlled feed changes.
        # Ordinary refreshes need no locks or writes.
        if quantity is not None and item.alert_type != (current.alert_type if current else None):
            item = sync_product(db, shop_id, product.product_id)
        else:
            with_occurrence(item, current)
        if item and item.display_state != "NORMAL":
            items.append(item)
    return items
