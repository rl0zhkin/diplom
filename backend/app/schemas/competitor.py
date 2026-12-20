from datetime import datetime

from pydantic import BaseModel


class ComparisonRow(BaseModel):
    competitor_id: int
    product_id: int
    competitor_name: str
    price: float | None = None
    rating: float | None = None
    reviews_count: int | None = None
    in_stock: bool | None = None


class PricePoint(BaseModel):
    product_id: int
    price: float
    captured_at: datetime
