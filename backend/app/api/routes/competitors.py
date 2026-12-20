from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.schemas import ComparisonRow, PricePoint, User

router = APIRouter()


@router.get("/comparison", response_model=list[ComparisonRow])
def comparison(
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    user: User = Depends(get_current_user),
) -> list[ComparisonRow]:
    """Compare prices, ratings, assortment and review counts with competitors (UC-5). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.get("/prices/{product_id}", response_model=list[PricePoint])
def price_history(
    product_id: int,
    user: User = Depends(get_current_user),
) -> list[PricePoint]:
    """Return price history of a product (UC-5). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")
