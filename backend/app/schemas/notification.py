from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class NotificationChannel(str, Enum):
    EMAIL = "email"
    TELEGRAM = "telegram"


class NotificationRule(BaseModel):
    id: int
    user_id: int
    channel: NotificationChannel
    negative_reviews: bool = True
    rating_drop: bool = True
    price_change: bool = True
    enabled: bool = True


class NotificationRuleUpdate(BaseModel):
    negative_reviews: bool | None = None
    rating_drop: bool | None = None
    price_change: bool | None = None
    enabled: bool | None = None


class Notification(BaseModel):
    id: int
    user_id: int
    channel: NotificationChannel
    message: str
    sent_at: datetime
