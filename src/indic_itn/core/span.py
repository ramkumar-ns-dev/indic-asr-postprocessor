"""Span and Entity domain classes for representing identified entity ranges."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Span:
    """A detected text span representing an entity candidate or confirmed entity.

    Attributes:
        start_idx: Character start position in original text (inclusive).
        end_idx: Character end position in original text (exclusive).
        original_text: Exact original substring from the input text.
        entity_type: Standardized entity category (e.g., 'phone', 'number', 'date').
        normalized_text: Transformed string after normalization.
        is_protected: Whether this span is protected from spoken-number parsing/modification.
        language: ISO language code ('hi', 'ta', 'te', 'kn', etc.).
        confidence: Entity detection score (0.0 to 1.0).
        metadata: Arbitrary entity metadata dictionary.
    """

    start_idx: int
    end_idx: int
    original_text: str
    entity_type: str
    normalized_text: str | None = None
    is_protected: bool = False
    language: str | None = None
    confidence: float = 1.0
    core_start: int | None = None
    core_end: int | None = None
    core_text: str | None = None
    prefix_context: str | None = None
    suffix_context: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict, hash=False, compare=False)

    @property
    def text(self) -> str:
        """Alias for original_text."""
        return self.original_text

    @property
    def protected(self) -> bool:
        """Alias for is_protected."""
        return self.is_protected

    @property
    def source_start(self) -> int:
        """Source character start position."""
        return self.start_idx

    @property
    def source_end(self) -> int:
        """Source character end position."""
        return self.end_idx

    @property
    def source_text(self) -> str:
        """Exact source string."""
        return self.original_text

    def to_entity(self) -> "Entity":
        """Convert Span to legacy Entity format."""
        return Entity(
            text=self.original_text,
            entity_type=self.entity_type,
            start_idx=self.start_idx,
            end_idx=self.end_idx,
            metadata=self.metadata,
        )


@dataclass(frozen=True)
class Entity:
    """Legacy Entity dataclass preserved for full backward compatibility."""

    text: str
    entity_type: str
    start_idx: int
    end_idx: int
    metadata: dict[str, Any] = field(default_factory=dict, hash=False, compare=False)

    def to_span(self, language: str | None = None, confidence: float = 1.0) -> Span:
        """Convert Entity to modern Span format."""
        return Span(
            start_idx=self.start_idx,
            end_idx=self.end_idx,
            original_text=self.text,
            entity_type=self.entity_type,
            language=language,
            confidence=confidence,
            metadata=self.metadata,
        )
