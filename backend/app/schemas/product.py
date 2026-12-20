from datetime import date, datetime

from pydantic import BaseModel, Field

from app.schemas.analytics import SentimentShare, ThemeStat
from app.schemas.review import Review


class OwnProductSummary(BaseModel):
    id: int
    name: str
    marketplace: str
    url: str
    rating: float | None = Field(default=None, ge=1, le=5)
    reviews_count: int = Field(ge=0)
    questions_count: int = Field(ge=0)
    last_review_at: datetime | None = None


class ProductDynamicsPoint(BaseModel):
    period_start: date
    reviews_count: int = Field(ge=0)
    average_rating: float | None = Field(default=None, ge=1, le=5)


class ThemeExamples(BaseModel):
    theme: str
    reviews: list[Review]


class ProductAnalytics(BaseModel):
    product: OwnProductSummary
    date_from: datetime
    date_to: datetime
    total_reviews: int = Field(ge=0)
    average_rating: float | None = Field(default=None, ge=1, le=5)
    sentiments: list[SentimentShare]
    themes: list[ThemeStat]
    dynamics: list[ProductDynamicsPoint]
    examples: list[ThemeExamples]
