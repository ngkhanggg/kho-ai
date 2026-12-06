import uuid
from datetime import datetime
from typing import Annotated , Literal
from datetime import timezone
from pydantic import BaseModel

from fastapi import APIRouter, Depends, HTTPException, status , Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.ports import InventoryRepositoryProtocol , InventoryAdjustmentRecord
from app.repository import PostgreSalesRepository
from app.schema import (
    InventoryAdjustmentResponse,
    InventoryItemResponse,
    SalesRecordResponse,
    SalesRecordRequest,
    StockAdjustmentRequest,)
from app.sessions import AccessSession, require_active_session

router = APIRouter (prefix="/api/v1/sales", tags=["Sales"])

class SaleListItem(BaseModel):
    sale_id: uuid.UUID
    shop_id: uuid.UUID
    user_id: uuid.UUID | None = None
    user_name: str | None = None
    total_amount: float
    created_at: datetime

@router.post(
    "",
    response_model=SalesRecordResponse,
    status_code=status.HTTP_201_CREATED,
)
def record_sale(
    body: SalesRecordRequest,
    session: Annotated[AccessSession, Depends(require_active_session)],
    db: Annotated[Session, Depends(get_db)],
) -> SalesRecordResponse:
    try:
        return PostgreSalesRepository(db).record_sale(
            shop_id=session.shop_id,
            user_id=session.sub,
            items=body.items,
        )
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product or inventory not found",
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
