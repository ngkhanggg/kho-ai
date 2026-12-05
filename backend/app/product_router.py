    from typing import Annotated
    from uuid import UUID

    from fastapi import APIRouter, Depends, HTTPException, Response, status
    from pydantic import BaseModel
    from sqlalchemy.orm import Session

    from app.sessions import AccessSession, require_active_session
    from app.db import get_db
    from app.repository import PostgreProductRepository, DuplicateProductSKUError

    from app.schema import CreateProductRequest, UpdateProductRequest

    router = APIRouter(prefix="/api/v1/products", tags=["products"])

    class ProductListItem(BaseModel):
        product_id: UUID
        product_name: str
        sku: str


    @router.get("")
    def list_products(
        session: Annotated[AccessSession, Depends(require_active_session)],
        db: Annotated[Session, Depends(get_db)],
    ) -> list[ProductListItem]:
        products = PostgreProductRepository(db).list_products(session.shop_id)
        return [
            ProductListItem(
                product_id=product.product_id,
                product_name=product.product_name,
                sku=product.sku,
            )
            for product in products
        ]

    @router.get("/{product_id}")
    def get_product(
        product_id: UUID,
        session: Annotated[AccessSession, Depends(require_active_session)],
        db: Annotated[Session, Depends(get_db)],
    ) -> ProductListItem:
        product = PostgreProductRepository(db).get_product(session.shop_id, product_id)
        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )

        return ProductListItem(
            product_id=product.product_id,
            product_name=product.product_name,
            sku=product.sku,
        )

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
                unit_price=payload.unit_price
            )
        except DuplicateProductSKUError as exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(exc),
            ) from exc

        return ProductListItem(
            product_id=product.product_id,
            product_name=product.product_name,
            sku=product.sku,
        )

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

        return ProductListItem(
            product_id=product.product_id,
            product_name=product.product_name,
            sku=product.sku,
        )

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
