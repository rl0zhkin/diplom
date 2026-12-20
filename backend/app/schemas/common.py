from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class Message(BaseModel):
    """Simple text response."""

    message: str


class ErrorResponse(BaseModel):
    """Unified error body."""

    detail: str = Field(description="Human-readable error description")


class Page(BaseModel, Generic[T]):
    """Paginated list."""

    items: list[T]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    size: int = Field(ge=1)
