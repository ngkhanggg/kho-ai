from datetime import datetime, timezone
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import StockAlert
from app.sessions import AccessSession, require_active_session
from app.stock_alerts import Assessment, list_assessments, sync_product

router = APIRouter(prefix="/api/v1/alerts", tags=["Alerts"])


class Counts(BaseModel):
    low_stock: int
    overstock: int
    unread: int


class AlertSnapshot(BaseModel):
    counts: Counts
    items: list[Assessment]


@router.get("")
def list_alerts(
    session: Annotated[AccessSession, Depends(require_active_session)],
    db: Annotated[Session, Depends(get_db)],
    response: Response,
) -> AlertSnapshot:
    response.headers["Cache-Control"] = "no-store"
    with db.begin():
        items = list_assessments(db, session.shop_id)
        counts = Counts(
            low_stock=sum(item.alert_type == "LOW_STOCK" for item in items),
            overstock=sum(item.alert_type == "OVERSTOCK" for item in items),
            unread=sum(item.acknowledged is False for item in items),
        )
        return AlertSnapshot(counts=counts, items=items)


@router.patch("/{alert_id}/acknowledge", status_code=204)
def acknowledge(
    alert_id: UUID,
    session: Annotated[AccessSession, Depends(require_active_session)],
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    with db.begin():
        alert = db.scalar(select(StockAlert).where(
            StockAlert.shop_id == session.shop_id,
            StockAlert.alert_id == alert_id,
            StockAlert.resolved_at.is_(None),
        ))
        if alert:
            item = sync_product(db, session.shop_id, alert.product_id)
            if item and item.alert_id == alert_id:
                if alert.acknowledged_at is None:
                    alert.acknowledged_at = datetime.now(timezone.utc)
                return Response(status_code=204)
    raise HTTPException(status_code=404, detail="Alert not found")
