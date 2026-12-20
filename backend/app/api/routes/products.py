from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.repositories.store import store
from app.schemas import OwnProductSummary, ProductAnalytics, User

router = APIRouter()


@router.get("", response_model=list[OwnProductSummary])
def list_own_products(user: User = Depends(get_current_user)) -> list[OwnProductSummary]:
    """List the seller own products (UC-13)."""
    return [store.product_summary(p) for p in store.own_products()]


@router.get("/{product_id}/analytics", response_model=ProductAnalytics)
def get_product_analytics(
    product_id: int,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    user: User = Depends(get_current_user),
) -> ProductAnalytics:
    """Detailed analytics of one own product for a period (UC-14)."""
    product = store.product_by_id(product_id)
    if product is None or not product.own:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Товар не найден.")

    end = _as_utc(date_to) if date_to is not None else datetime.now(timezone.utc)
    start = _as_utc(date_from) if date_from is not None else end - timedelta(days=89)
    if date_from is not None and date_to is not None and start > end:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Дата начала периода позже даты окончания.",
        )
    review_start = _as_utc(date_from) if date_from is not None else None
    review_end = _as_utc(date_to) if date_to is not None else None
    return store.product_analytics(product, start, end, review_start, review_end)


def _as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)
