from abc import ABC, abstractmethod

from app.schemas import Sentiment


class SentimentAnalyzer(ABC):
    """A3a. Sentiment classification of a review text (FR-11)."""

    @abstractmethod
    def predict(self, text: str) -> tuple[Sentiment, float]:
        """Return sentiment and confidence in [0, 1]."""
