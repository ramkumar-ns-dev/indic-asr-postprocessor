"""Core domain classes and base interfaces for the ITN pipeline."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Token:
    """A single token within the input text.

    Attributes:
        text: The text content of the token.
        start_idx: The starting character index (inclusive) in the source text.
        end_idx: The ending character index (exclusive) in the source text.
    """

    text: str
    start_idx: int
    end_idx: int

    @property
    def value(self) -> str:
        """Alias for text."""
        return self.text

    @property
    def start_offset(self) -> int:
        """Alias for start_idx."""
        return self.start_idx

    @property
    def end_offset(self) -> int:
        """Alias for end_idx."""
        return self.end_idx


@dataclass(frozen=True)
class Entity:
    """A detected entity that requires normalization.

    Attributes:
        text: The raw spoken text representing the entity.
        entity_type: The type of entity (e.g., "number", "date", "currency").
        start_idx: The starting character index (inclusive) in the source text.
        end_idx: The ending character index (exclusive) in the source text.
        metadata: Optional dictionary containing additional structured details
            about the detected entity.
    """

    text: str
    entity_type: str
    start_idx: int
    end_idx: int
    metadata: dict[str, Any] = field(default_factory=dict, hash=False, compare=False)


class BaseTokenizer(ABC):
    """Abstract base class for all tokenizers in the ITN pipeline."""

    @abstractmethod
    def tokenize(self, text: str) -> list[Token]:
        """Split input text into a list of Token objects.

        Args:
            text: The raw input text.

        Returns:
            A list of Token objects with their corresponding indices.
        """
        pass


class BaseEntityDetector(ABC):
    """Abstract base class for detecting normalizeable entities in tokenized text."""

    @abstractmethod
    def detect(self, tokens: list[Token]) -> list[Entity]:
        """Detect entities from the list of tokens.

        Args:
            tokens: A list of input Token objects.

        Returns:
            A list of detected Entity objects.
        """
        pass


class BaseRewriter(ABC):
    """Abstract base class for rewriting the input text with normalized values."""

    @abstractmethod
    def rewrite(self, text: str, entity_rewrites: dict[Entity, str]) -> str:
        """Replace raw entities in the input text with their normalized string values.

        Args:
            text: The original input text.
            entity_rewrites: A dictionary mapping each detected Entity to its
                normalized string representation.

        Returns:
            The final normalized text.
        """
        pass
