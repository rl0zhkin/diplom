from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_current_user
from app.repositories.store import store
from app.schemas import (
    Page,
    ProductOption,
    Review,
    ReviewAnalysis,
    ReviewFilterOptions,
    Sentiment,
    User,
)

router = APIRouter()

ALLOWED_SORT = {"published_at", "-published_at", "rating", "-rating", "id", "-id"}


@router.get("/options", response_model=ReviewFilterOptions)
def review_filter_options(user: User = Depends(get_current_user)) -> ReviewFilterOptions:
    """Return values for the review filter controls (UC-3)."""
    own = [p for p in store.products if p.own]
    competitors = [p for p in store.products if not p.own]
    ordered = sorted(own, key=lambda p: p.name) + sorted(competitors, key=lambda p: p.name)
    marketplace_by_id = {m.id: m.name for m in store.marketplaces}
    themes = sorted({theme for r in store.reviews for theme in r.themes} - {"спам", "вопрос"})
    return ReviewFilterOptions(
        products=[
            ProductOption(
                id=p.id,
                name=p.name,
                own=p.own,
                marketplace=marketplace_by_id[p.marketplace_id],
            )
            for p in ordered
        ],
        marketplaces=[m.name for m in store.marketplaces],
        themes=themes,
    )


@router.get("", response_model=Page[Review])
def list_reviews(
    product_id: int | None = None,
    competitor_id: int | None = Query(default=None, description="Competitor product id"),
    marketplace: str | None = None,
    kind: str | None = Query(default=None, description="review or question"),
    sentiment: Sentiment | None = None,
    theme: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    suspicious: bool | None = None,
    q: str | None = Query(default=None, description="Text search"),
    sort: str = Query(default="-published_at", description="Sort field: -published_at, published_at, -rating, rating"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    user: User = Depends(get_current_user),
) -> Page[Review]:
    """List reviews and questions with filters (UC-2, UC-3)."""
    if sort not in ALLOWED_SORT:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Недопустимое поле сортировки.")
    if date_from is not None and date_to is not None and _as_utc(date_from) > _as_utc(date_to):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Дата начала периода позже даты окончания.",
        )

    items = store.reviews

    if product_id is not None:
        items = [r for r in items if r.product_id == product_id]
    if competitor_id is not None:
        items = [r for r in items if r.product_id == competitor_id and r.competitor is not None]
    if marketplace:
        items = [r for r in items if r.marketplace == marketplace]
    if kind:
        items = [r for r in items if r.kind == kind]
    if sentiment is not None:
        items = [r for r in items if r.sentiment == sentiment]
    if theme:
        items = [r for r in items if theme in r.themes]
    if suspicious is not None:
        items = [r for r in items if r.suspicious == suspicious]
    if date_from is not None:
        start = _as_utc(date_from)
        items = [r for r in items if r.published_at >= start]
    if date_to is not None:
        end = _as_utc(date_to)
        items = [r for r in items if r.published_at <= end]
    if q and q.strip():
        needle = q.strip().lower()
        items = [
            r
            for r in items
            if needle in r.text.lower()
            or needle in (r.author or "").lower()
            or needle in r.product_name.lower()
        ]

    reverse = sort.startswith("-")
    field = sort.lstrip("-")
    if field == "published_at":
        items = sorted(items, key=lambda r: r.published_at, reverse=reverse)
    elif field == "rating":
        items = sorted(items, key=lambda r: (r.rating is not None, r.rating or 0), reverse=reverse)
    else:
        items = sorted(items, key=lambda r: r.id, reverse=reverse)

    total = len(items)
    start_idx = (page - 1) * size
    return Page(items=items[start_idx:start_idx + size], total=total, page=page, size=size)


@router.get("/{review_id}", response_model=Review)
def get_review(review_id: int, user: User = Depends(get_current_user)) -> Review:
    """Return one review or question (UC-2)."""
    review = store.review_by_id(review_id)
    if review is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Отзыв не найден.")
    return review


@router.get("/{review_id}/analysis", response_model=ReviewAnalysis)
def get_review_analysis(review_id: int, user: User = Depends(get_current_user)) -> ReviewAnalysis:
    """Return sentiment and themes of one review."""
    review = store.review_by_id(review_id)
    if review is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Отзыв не найден.")
    return store.review_analysis(review)


def _as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)
