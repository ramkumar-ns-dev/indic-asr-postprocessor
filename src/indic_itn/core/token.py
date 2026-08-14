"""Token abstraction representing a single word or symbol token with offset tracking."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Token:
    """A token within source text.

    Attributes:
        text: Raw text string of the token.
        start_idx: Starting character index (inclusive).
        end_idx: Ending character index (exclusive).
        token_type: Optional token classification (e.g. 'word', 'digit', 'punct').
        language: Language code if known.
        normalized_value: Optional normalized string representation.
        confidence: Detection or parsing confidence (0.0 to 1.0).
        metadata: Key-value metadata dictionary.
    """

    text: str
    start_idx: int
    end_idx: int
    token_type: str = "word"
    language: str | None = None
    normalized_value: str | None = None
    is_numeric: bool = False
    confidence: float = 1.0
    metadata: dict[str, Any] = field(default_factory=dict, hash=False, compare=False)

    @property
    def value(self) -> str:
        """Alias for text for backward compatibility."""
        return self.text

    @property
    def start_offset(self) -> int:
        """Alias for start_idx for backward compatibility."""
        return self.start_idx

    @property
    def end_offset(self) -> int:
        """Alias for end_idx for backward compatibility."""
        return self.end_idx
