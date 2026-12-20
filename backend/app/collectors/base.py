from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class RawProduct:
    external_id: str
    name: str
    url: str
    price: float | None = None
    rating: float | None = None


@dataclass(frozen=True)
class RawReview:
    external_id: str
    kind: str
    text: str
    rating: int | None
    published_at: str


class MarketplaceAdapter(ABC):
    """Base contract for a marketplace data source (FR-5, NFR-6)."""

    @abstractmethod
    async def fetch_product(self, url: str) -> RawProduct: ...

    @abstractmethod
    async def fetch_reviews(self, url: str, since: str | None = None) -> list[RawReview]: ...
