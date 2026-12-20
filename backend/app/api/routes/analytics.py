from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_current_user
from app.schemas import AnalyticsSummary, User

router = APIRouter()


@router.get("/summary", response_model=AnalyticsSummary)
def get_summary(
    product_id: int,
    date_from: datetime = Query(...),
    date_to: datetime = Query(...),
    user: User = Depends(get_current_user),
) -> AnalyticsSummary:
    """Sentiment shares and frequent themes for a product and period (UC-4). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")
