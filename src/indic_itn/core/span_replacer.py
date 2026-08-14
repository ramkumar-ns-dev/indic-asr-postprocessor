"""Safe span replacement engine that preserves surrounding text and punctuation."""

from indic_itn.core.span import Span


class SpanReplacer:
    """Safe span replacer performing right-to-left substring substitutions."""

    def replace_spans(self, text: str, spans: list[Span]) -> str:
        """Replace spans in text with their normalized_text representation.

        Args:
            text: Original input text.
            spans: List of non-overlapping Span objects with normalized_text set.

        Returns:
            The normalized string preserving all surrounding text, spaces, and punctuation.
        """
        if not text or not spans:
            return text

        # Sort spans in ascending order of start_idx
        valid_spans = [s for s in spans if s.normalized_text is not None]
        sorted_spans = sorted(valid_spans, key=lambda s: s.start_idx)

        # Validate non-overlapping bounds
        last_end = 0
        for span in sorted_spans:
            if span.start_idx < last_end:
                msg = (
                    f"Overlapping spans detected: [{span.start_idx}, {span.end_idx}] "
                    f"overlaps with prior end {last_end}"
                )
                raise ValueError(msg)
            last_end = span.end_idx

        # Replace spans right-to-left to prevent character index shifting
        chars = list(text)
        for span in reversed(sorted_spans):
            replacement = (
                span.normalized_text
                if span.normalized_text is not None
                else span.original_text
            )
            chars[span.start_idx : span.end_idx] = list(replacement)

        return "".join(chars)
