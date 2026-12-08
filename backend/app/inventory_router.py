from datetime import datetime
from typing import Annotated , Literal
from datetime import timezone

from fastapi import APIRouter, Depends, HTTPException, status , Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.ports import InventoryRepositoryProtocol , InventoryAdjustmentRecord
from app.repository import PostgreInventoryRepository
from app.schema import (
    InventoryAdjustmentResponse,
    InventoryItemResponse,
    ProductId,
    StockAdjustmentRequest,)
from app.sessions import AccessSession, require_active_session

router = APIRouter (prefix="/api/v1/inventory", tags=["Inventory"])
def get_inventory_repo(
    db: Annotated[Session, Depends(get_db)],
) -> InventoryRepositoryProtocol:
    return PostgreInventoryRepository(db)

def _to_adjustment_response(
    entry: InventoryAdjustmentRecord,
) -> InventoryAdjustmentResponse:
    return InventoryAdjustmentResponse(
        adjustment_id=entry.adjustment_id,
        product_id=entry.product_id,
        shop_id=entry.shop_id,
        user_id=entry.user_id,
        user_name=entry.user_name,
        product_name=entry.product_name,
        sku=entry.sku,
        adjustment_type=entry.adjustment_type,
        previous_quantity=entry.previous_quantity,
        quantity_change=entry.quantity_change,
        new_quantity=entry.new_quantity,
        reason=entry.reason,
        created_at=entry.created_at,
    )
def _normalize_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None or value.tzinfo.utcoffset(value) is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)

def _validate_date_range(
    start_date: datetime | None, end_date: datetime | None
) -> tuple[datetime | None, datetime | None]:
    normalized_start = _normalize_utc(start_date)
    normalized_end = _normalize_utc(end_date)
    if (
        normalized_start is not None
        and normalized_end is not None
        and normalized_start > normalized_end
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date cannot be after end_date.",
        )
    return normalized_start, normalized_end
@router.get("", response_model=list[InventoryItemResponse])
def list_inventory(
    session: Annotated[AccessSession, Depends(require_active_session)],
    repo: Annotated[InventoryRepositoryProtocol, Depends(get_inventory_repo)]
) -> list[InventoryItemResponse]:
    items = repo.list_by_shop(session.shop_id)
    return[
        InventoryItemResponse(
            product_id=item.product_id,
            shop_id = item.shop_id,
            stock_quantity= item.stock_quantity,
            updated_at=item.updated_at
        )
        for item in items
    ]
@router.get("/adjustments", response_model=list[InventoryAdjustmentResponse])
def list_all_stock_adjustments(
    session: Annotated[AccessSession, Depends(require_active_session)],
    repo: Annotated[InventoryRepositoryProtocol, Depends(get_inventory_repo)],
    product_id: ProductId | None = None,
    adjustment_type: Literal["increase", "decrease", "set"] | None = None,
    search: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    sort_order: Literal["asc", "desc"] = "desc",
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[InventoryAdjustmentResponse]:
    _validate_date_range(start_date, end_date)
    history = repo.list_shop_adjustments(
        session.shop_id,
        product_id=product_id,
        adjustment_type=adjustment_type,
        search=search,
        start_date=start_date,
        end_date=end_date,
        sort_order=sort_order,
        limit=limit,
        offset=offset,
    )
    return [_to_adjustment_response(entry) for entry in history]

@router.get("/{product_id}", response_model=InventoryItemResponse)
def get_product_inventory(
        product_id: ProductId,
    session: Annotated[AccessSession, Depends(require_active_session)],
    repo: Annotated[InventoryRepositoryProtocol, Depends(get_inventory_repo)],
) -> InventoryItemResponse:
    item = repo.get_by_product(session.shop_id, product_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product inventory not found.",
        )
    return InventoryItemResponse(
        product_id=item.product_id,
        shop_id=item.shop_id,
        stock_quantity=item.stock_quantity,
        updated_at=item.updated_at,
    )


@router.post(
    "/{product_id}/adjustments",
    response_model=InventoryAdjustmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_stock_adjustment(
    product_id: ProductId,
    body: StockAdjustmentRequest,
    session: Annotated[AccessSession, Depends(require_active_session)],
    repo: Annotated[InventoryRepositoryProtocol, Depends(get_inventory_repo)],
) -> InventoryAdjustmentResponse:
    try:
        adjustment = repo.adjust_stock(
            shop_id=session.shop_id,
            product_id=product_id,
            user_id=session.sub,
            adjustment_type=body.adjustment_type,
            quantity=body.quantity,
            reason=body.reason,
        )
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product inventory not found.",
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    return _to_adjustment_response(adjustment)

@router.get(
    "/{product_id}/adjustments",
    response_model=list[InventoryAdjustmentResponse],
)
def list_stock_adjustments(
    product_id: ProductId,
    session: Annotated[AccessSession, Depends(require_active_session)],
    repo: Annotated[InventoryRepositoryProtocol, Depends(get_inventory_repo)],
    adjustment_type: Literal["increase", "decrease", "set"] | None = None,
    search: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    sort_order: Literal["asc", "desc"] = "desc",
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[InventoryAdjustmentResponse]:
    _validate_date_range(start_date, end_date)
    history = repo.list_adjustments(session.shop_id,
        product_id,
        adjustment_type=adjustment_type,
        search=search,
        start_date=start_date,
        end_date=end_date,
        sort_order=sort_order,
        limit=limit,
        offset=offset,)
    if history is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product inventory not found.",
        )
    return [_to_adjustment_response(entry) for entry in history]
