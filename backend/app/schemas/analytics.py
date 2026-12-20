from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.review import Sentiment


class SentimentShare(BaseModel):
    sentiment: Sentiment
    count: int = Field(ge=0)
    share: float = Field(ge=0, le=1)


class ThemeStat(BaseModel):
    theme: str
    count: int = Field(ge=0)
    share: float = Field(ge=0, le=1)
    negative_share: float = Field(ge=0, le=1)


class AnalyticsSummary(BaseModel):
    product_id: int
    date_from: datetime
    date_to: datetime
    total_reviews: int = Field(ge=0)
    average_rating: float | None = None
    sentiments: list[SentimentShare]
    themes: list[ThemeStat]


class ReviewAnalysis(BaseModel):
    review_id: int
    sentiment: Sentiment
    confidence: float = Field(ge=0, le=1)
    themes: list[str]
    suspicious: bool = False
    analyzed_at: datetime
