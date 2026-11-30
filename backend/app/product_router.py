from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.sessions import AccessSession, require_active_session

router = APIRouter(prefix="/api/v1/products", tags=["products"])


@router.get("")
def list_products(
    session: Annotated[AccessSession, Depends(require_active_session)],
    ) -> None:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Not implemented yet",
    )
