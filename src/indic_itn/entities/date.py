from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.span import Span
from indic_itn.core.tokenizer import IndicTokenizer
from indic_itn.entities.base import BaseEntityHandler
from indic_itn.languages.base import BaseLanguage


class DateEntityHandler(BaseEntityHandler):
    """Handler for DATE entity detection and rendering."""

    @property
    def entity_type(self) -> str:
        """Entity type string identifier."""
        return "date"

    def parse(
        self,
        span: Span,
        lang: BaseLanguage,
        config: PipelineConfig | None = None,
    ) -> str:
        """Parse spoken date tokens into standard format.

        Args:
            span: Detected date Span.
            lang: Language plugin instance.
            config: Optional PipelineConfig options.

        Returns:
            Normalized date string (e.g., '25 दिसंबर 2025' or '15/08/1947').
        """
        text = span.original_text.strip()
        tokenizer = IndicTokenizer(lang=lang.lang_code)
        tokens = [t.text for t in tokenizer.tokenize(text)]

        date_kw = lang.date_keywords
        months = set(date_kw.get("months", {}).keys())
        date_words = set(w.lower() for w in date_kw.get("date_words", []))

        # Find month token index
        month_idx = -1
        for idx, t in enumerate(tokens):
            if t in months or t.lower() in months:
                month_idx = idx
                break

        if month_idx == -1:
            # Standalone weekday or numeric date formatting
            return text

        left_tokens = [t for t in tokens[:month_idx] if t.lower() not in date_words]
        right_tokens = [
            t for t in tokens[month_idx + 1 :] if t.lower() not in date_words
        ]
        month_word = tokens[month_idx]

        # Scenario 1: Day precedes month
        if left_tokens:
            day_val = lang.parse_number_tokens(left_tokens)
            if day_val == 0 and len(left_tokens) >= 1:
                day_val = lang.parse_ordinal_to_int(left_tokens[0]) or 0
            if right_tokens:
                year_val = lang.parse_number_tokens(right_tokens)
                return f"{day_val} {month_word} {year_val}"
            return f"{day_val} {month_word}"

        # Scenario 2: Day follows month
        if right_tokens:
            day_val = lang.parse_number_tokens(right_tokens)
            if day_val == 0 and len(right_tokens) >= 1:
                day_val = lang.parse_ordinal_to_int(right_tokens[0]) or 0
            return f"{month_word} {day_val}"

        return month_word
