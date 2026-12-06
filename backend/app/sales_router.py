from datetime import datetime, timezone
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.ports import SalesRepositoryProtocol
from app.repository import PostgreSalesRepository
from app.schema import SaleDetailResponse, SaleItemResponse, SaleSummaryResponse
from app.sessions import AccessSession, require_active_session

router = APIRouter(prefix="/api/v1/sales", tags=["Sales"])
def get_sales_repo(
    db: Annotated[Session, Depends(get_db)],
) -> SalesRepositoryProtocol:
    return PostgreSalesRepository(db)


def _normalize_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None or value.tzinfo.utcoffset(value) is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _validate_date_range(
    start_date: datetime | None, end_date: datetime | None
) -> tuple[datetime | None, datetime | None]:
    norm_start = _normalize_utc(start_date)
    norm_end = _normalize_utc(end_date)
    if norm_start is not None and norm_end is not None and norm_start > norm_end:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date cannot be after end_date.",
        )
    return norm_start, norm_end


@router.get("", response_model=list[SaleSummaryResponse])
def list_sales_history(
    session: Annotated[AccessSession, Depends(require_active_session)],
    repo: Annotated[SalesRepositoryProtocol, Depends(get_sales_repo)],
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    sort_order: Literal["asc", "desc"] = "desc",
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[SaleSummaryResponse]:
    norm_start, norm_end = _validate_date_range(start_date, end_date)
    sales = repo.list_sales(
        session.shop_id,
        start_date=norm_start,
        end_date=norm_end,
        sort_order=sort_order,
        limit=limit,
        offset=offset,
    )
    return [
        SaleSummaryResponse(
            sale_id=sale.sale_id,
            shop_id=sale.shop_id,
            sale_date=sale.sale_date,
            item_count=sale.item_count,
            total_amount=sale.total_amount,
            created_at=sale.created_at,
        )
        for sale in sales
    ]


@router.get("/{sale_id}", response_model=SaleDetailResponse)
def get_sale_detail(
    sale_id: int,
    session: Annotated[AccessSession, Depends(require_active_session)],
    repo: Annotated[SalesRepositoryProtocol, Depends(get_sales_repo)],
) -> SaleDetailResponse:
    sale = repo.get_sale_detail(session.shop_id, sale_id)
    if sale is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sale transaction not found.",
        )
    return SaleDetailResponse(
        sale_id=sale.sale_id,
        shop_id=sale.shop_id,
        sale_date=sale.sale_date,
        total_amount=sale.total_amount,
        created_at=sale.created_at,
        items=[
            SaleItemResponse(
                sale_item_id=item.sale_item_id,
                product_id=item.product_id,
                product_name=item.product_name,
                sku=item.sku,
                quantity=item.quantity,
                selling_price=item.selling_price,
                subtotal=item.subtotal,
            )
            for item in sale.items
        ],
    )
@router.get(
    "",
    response_model=list[SaleSummaryResponse],
    summary="List shop sales transactions",
    responses={
        400: {"description": "Invalid date range (start_date is after end_date)."},
        401: {"description": "Missing or invalid authentication session."},
    },
)
def list_sales_history(
    session: Annotated[AccessSession, Depends(require_active_session)],
    repo: Annotated[SalesRepositoryProtocol, Depends(get_sales_repo)],
    start_date: Annotated[
        datetime | None,
        Query(description="Filter sales on or after this UTC/ISO-8601 timestamp."),
    ] = None,
    end_date: Annotated[
        datetime | None,
        Query(description="Filter sales on or before this UTC/ISO-8601 timestamp."),
    ] = None,
    sort_order: Annotated[
        Literal["asc", "desc"],
        Query(description="Sort transactions chronologically by sale_date."),
    ] = "desc",
    limit: Annotated[
        int, Query(ge=1, le=200, description="Maximum number of records to return.")
    ] = 50,
    offset: Annotated[
        int, Query(ge=0, description="Number of records to skip for pagination.")
    ] = 0,
) -> list[SaleSummaryResponse]:
    """Retrieve a paginated list of recorded sales transactions for the active shop."""
    norm_start, norm_end = _validate_date_range(start_date, end_date)
    sales = repo.list_sales(
        session.shop_id,
        start_date=norm_start,
        end_date=norm_end,
        sort_order=sort_order,
        limit=limit,
        offset=offset,
    )
    return [
        SaleSummaryResponse(
            sale_id=sale.sale_id,
            shop_id=sale.shop_id,
            sale_date=sale.sale_date,
            item_count=sale.item_count,
            total_amount=sale.total_amount,
            created_at=sale.created_at,
        )
        for sale in sales
    ]


@router.get(
    "/{sale_id}",
    response_model=SaleDetailResponse,
    summary="Get sales transaction details",
    responses={
        401: {"description": "Missing or invalid authentication session."},
        404: {"description": "Sale transaction not found for the active shop."},
    },
)
def get_sale_detail(
    sale_id: int,
    session: Annotated[AccessSession, Depends(require_active_session)],
    repo: Annotated[SalesRepositoryProtocol, Depends(get_sales_repo)],
) -> SaleDetailResponse:
    """Retrieve a single sales transaction and all associated product line items."""
    sale = repo.get_sale_detail(session.shop_id, sale_id)
    if sale is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sale transaction not found.",
        )
    return SaleDetailResponse(
        sale_id=sale.sale_id,
        shop_id=sale.shop_id,
        sale_date=sale.sale_date,
        total_amount=sale.total_amount,
        created_at=sale.created_at,
        items=[
            SaleItemResponse(
                sale_item_id=item.sale_item_id,
                product_id=item.product_id,
                product_name=item.product_name,
                sku=item.sku,
                quantity=item.quantity,
                selling_price=item.selling_price,
                subtotal=item.subtotal,
            )
            for item in sale.items
        ],
    )