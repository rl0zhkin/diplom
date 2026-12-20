from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_current_user
from app.schemas import Page, Review, ReviewAnalysis, Sentiment, User

router = APIRouter()


@router.get("", response_model=Page[Review])
def list_reviews(
    product_id: int | None = None,
    competitor_id: int | None = None,
    sentiment: Sentiment | None = None,
    theme: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    q: str | None = Query(default=None, description="Text search"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    user: User = Depends(get_current_user),
) -> Page[Review]:
    """List reviews and questions with filters (UC-2, UC-3). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")


@router.get("/{review_id}/analysis", response_model=ReviewAnalysis)
def get_review_analysis(
    review_id: int,
    user: User = Depends(get_current_user),
) -> ReviewAnalysis:
    """Return sentiment and themes of one review (UC-4). TODO: implement."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")
