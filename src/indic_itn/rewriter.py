"""Implementation of the rewriter component for ITN."""

from indic_itn.base import BaseRewriter, Entity


class SimpleRewriter(BaseRewriter):
    """Rewriter that replaces entities with their normalized text."""

    def rewrite(self, text: str, entity_rewrites: dict[Entity, str]) -> str:
        """Replace raw entities in the input text with their normalized string values.

        Args:
            text: The original input text.
            entity_rewrites: A dictionary mapping each detected Entity to its
                normalized string representation.

        Returns:
            The normalized text.
        """
        if not entity_rewrites:
            return text

        # Sort entities by starting index to process replacements left-to-right
        sorted_entities = sorted(entity_rewrites.keys(), key=lambda e: e.start_idx)

        # Validate no overlaps
        last_end = 0
        for entity in sorted_entities:
            if entity.start_idx < last_end:
                msg = (
                    f"Overlapping entities detected at indices: "
                    f"[{entity.start_idx}, {entity.end_idx}] "
                    f"and previous end index {last_end}"
                )
                raise ValueError(msg)
            last_end = entity.end_idx

        # Perform replacements
        parts = []
        last_idx = 0
        for entity in sorted_entities:
            # Add text preceding the entity
            parts.append(text[last_idx : entity.start_idx])
            # Add the normalized replacement
            parts.append(entity_rewrites[entity])
            # Advance pointer
            last_idx = entity.end_idx

        # Add remaining text
        parts.append(text[last_idx:])

        return "".join(parts)
