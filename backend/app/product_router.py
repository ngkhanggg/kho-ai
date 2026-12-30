from typing import Annotated
from uuid import UUID
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.sessions import AccessSession, require_active_session
from app.db import get_db
from app.repository import PostgreProductRepository, DuplicateProductSKUError

from app.schema import CreateProductRequest, UpdateProductRequest
from app.product_images import presign_product_image

router = APIRouter(prefix="/api/v1/products", tags=["products"])


class ProductListItem(BaseModel):
    product_id: UUID
    product_name: str
    sku: str
    product_category: str
    description: str | None
    unit_price: Decimal
    status: str
    reorder_threshold: int | None


class ProductDetailItem(ProductListItem):
    image_url: str | None = None


def to_item(product) -> ProductListItem:
    return ProductListItem(
        product_id=product.product_id,
        product_name=product.product_name,
        sku=product.sku,
        product_category=product.product_category,
        description=product.description,
        unit_price=product.unit_price,
        status=product.status,
        reorder_threshold=product.reorder_threshold,
    )


@router.get("")
def list_products(
    session: Annotated[AccessSession, Depends(require_active_session)],
    db: Annotated[Session, Depends(get_db)],
    include_inactive: bool = False,
) -> list[ProductListItem]:
    products = PostgreProductRepository(db).list_products(
        session.shop_id, include_inactive=include_inactive
    )
    return [to_item(p) for p in products]


@router.get("/{product_id}")
def get_product(
    product_id: UUID,
    session: Annotated[AccessSession, Depends(require_active_session)],
    db: Annotated[Session, Depends(get_db)],
) -> ProductDetailItem:
    product = PostgreProductRepository(db).get_product(session.shop_id, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return ProductDetailItem(
        **to_item(product).model_dump(),
        image_url=presign_product_image(product.image_object_key),
    )


@router.get("/{product_id}/image")
def get_product_image(
    product_id: UUID,
    session: Annotated[AccessSession, Depends(require_active_session)],
    db: Annotated[Session, Depends(get_db)],
) -> RedirectResponse:
    product = PostgreProductRepository(db).get_product(session.shop_id, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    image_url = presign_product_image(product.image_object_key)
    if image_url is None:
        raise HTTPException(status_code=404, detail="Product image unavailable")

    return RedirectResponse(image_url, headers={"Cache-Control": "no-store"})


@router.post("", status_code=status.HTTP_201_CREATED)
def create_product(
    payload: CreateProductRequest,
    session: Annotated[AccessSession, Depends(require_active_session)],
    db: Annotated[Session, Depends(get_db)],
) -> ProductListItem:
    try:
        product = PostgreProductRepository(db).create_product(
            shop_id=session.shop_id,
            product_name=payload.product_name,
            sku=payload.sku,
            product_category=payload.product_category,
            description=payload.description,
            unit_price=payload.unit_price,
            reorder_threshold=payload.reorder_threshold,
        )
    except DuplicateProductSKUError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return to_item(product)


@router.patch("/{product_id}")
def update_product(
    product_id: UUID,
    payload: UpdateProductRequest,
    session: Annotated[AccessSession, Depends(require_active_session)],
    db: Annotated[Session, Depends(get_db)],
) -> ProductListItem:
    try:
        product = PostgreProductRepository(db).update_product(
            shop_id=session.shop_id,
            product_id=product_id,
            product_name=payload.product_name,
            sku=payload.sku,
            product_category=payload.product_category,
            description=payload.description,
            unit_price=payload.unit_price,
            reorder_threshold=payload.reorder_threshold,
            update_threshold="reorder_threshold" in payload.model_fields_set,
            update_description="description" in payload.model_fields_set,
        )
    except DuplicateProductSKUError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    return to_item(product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_product(
    product_id: UUID,
    session: Annotated[AccessSession, Depends(require_active_session)],
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    deactivated = PostgreProductRepository(db).deactivate_product(
        shop_id=session.shop_id,
        product_id=product_id,
    )
    if not deactivated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
