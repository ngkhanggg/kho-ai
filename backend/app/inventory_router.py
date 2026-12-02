import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from app.db import get_db
from app.ports import InventoryRepositoryProtocol
from app.schema import (
    InventoryAdjustmentResponse,
    InventoryItemResponse,
    StockAdjustmentRequest,
)
from sqlalchemy.orm import Session
from app.repository import PostgreInventoryRepository
from app.sessions import AccessSession, require_active_session

router = APIRouter (prefix="/api/v1/inventory", tags=["Inventory"])
def get_inventory_repo(
    db: Annotated[Session, Depends(get_db)],
) -> InventoryRepositoryProtocol:
    return PostgreInventoryRepository(db)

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

@router.get("/{product_id}", response_model=InventoryItemResponse)
def get_product_inventory(
        product_id: uuid.UUID,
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
    product_id: uuid.UUID,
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

    return InventoryAdjustmentResponse(
        adjustment_id=adjustment.adjustment_id,
        product_id=adjustment.product_id,
        shop_id=adjustment.shop_id,
        user_id=adjustment.user_id,
        adjustment_type=adjustment.adjustment_type,
        previous_quantity=adjustment.previous_quantity,
        quantity_change=adjustment.quantity_change,
        new_quantity=adjustment.new_quantity,
        reason=adjustment.reason,
        created_at=adjustment.created_at,
    )
@router.get(
    "/{product_id}/adjustments",
    response_model=list[InventoryAdjustmentResponse],
)
def list_stock_adjustments(
    product_id: uuid.UUID,
    session: Annotated[AccessSession, Depends(require_active_session)],
    repo: Annotated[InventoryRepositoryProtocol, Depends(get_inventory_repo)],
) -> list[InventoryAdjustmentResponse]:
    history = repo.list_adjustments(session.shop_id, product_id)
    if history is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product inventory not found.",
        )
    return [
        InventoryAdjustmentResponse(
            adjustment_id=entry.adjustment_id,
            product_id=entry.product_id,
            shop_id=entry.shop_id,
            user_id=entry.user_id,
            adjustment_type=entry.adjustment_type,
            previous_quantity=entry.previous_quantity,
            quantity_change=entry.quantity_change,
            new_quantity=entry.new_quantity,
            reason=entry.reason,
            created_at=entry.created_at,
        )
        for entry in history
    ]
