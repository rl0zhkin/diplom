from abc import ABC, abstractmethod


class ThemeExtractor(ABC):
    """A3b. Key themes and problems extraction (FR-12)."""

    @abstractmethod
    def extract(self, text: str) -> list[str]:
        """Return theme names, for example: price, quality, delivery, packaging, size."""
