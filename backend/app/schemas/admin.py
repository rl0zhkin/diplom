from datetime import datetime

from pydantic import BaseModel, Field


class Marketplace(BaseModel):
    id: int
    name: str
    base_url: str
    active: bool = True


class MarketplaceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    base_url: str = Field(min_length=1, max_length=256)
    active: bool = True


class Product(BaseModel):
    id: int
    marketplace_id: int
    external_id: str
    name: str
    url: str
    own: bool = Field(description="True for the seller own product, False for a competitor")
    active: bool = True


class ProductCreate(BaseModel):
    marketplace_id: int
    external_id: str | None = None
    name: str = Field(min_length=1, max_length=256)
    url: str = Field(min_length=1, max_length=512)
    own: bool = True
    active: bool = True


class MonitoringRule(BaseModel):
    id: int
    product_id: int
    interval_minutes: int = Field(ge=5)
    enabled: bool = True
    last_run_at: datetime | None = None


class MonitoringRuleUpdate(BaseModel):
    interval_minutes: int | None = Field(default=None, ge=5)
    enabled: bool | None = None
