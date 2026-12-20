from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class TrendDirection(str, Enum):
    UP = "up"
    DOWN = "down"
    STABLE = "stable"


class Trend(BaseModel):
    id: int
    product_id: int
    theme: str
    direction: TrendDirection
    change_percent: float | None = None
    detected_at: datetime


class Anomaly(BaseModel):
    id: int
    product_id: int
    type: str
    severity: str
    description: str
    detected_at: datetime
