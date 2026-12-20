from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class Sentiment(str, Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class Review(BaseModel):
    id: int
    product_id: int
    external_id: str
    kind: str = Field(description="review or question")
    author: str | None = None
    text: str
    rating: int | None = Field(default=None, ge=1, le=5)
    published_at: datetime
    sentiment: Sentiment | None = None
    themes: list[str] = Field(default_factory=list)
    suspicious: bool = False
    product_name: str
    marketplace: str
    competitor: str | None = Field(default=None, description="Competitor product name, if the review is not about an own product")


class ProductOption(BaseModel):
    id: int
    name: str
    own: bool
    marketplace: str


class ReviewFilterOptions(BaseModel):
    products: list[ProductOption]
    marketplaces: list[str]
    themes: list[str]
