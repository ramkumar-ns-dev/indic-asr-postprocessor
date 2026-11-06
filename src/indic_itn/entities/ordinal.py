"""Ordinal entity handler and canonical renderer."""

from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.span import Span
from indic_itn.core.tokenizer import IndicTokenizer
from indic_itn.entities.base import BaseEntityHandler
from indic_itn.languages.base import ENGLISH_ORDINALS, BaseLanguage


class OrdinalEntityHandler(BaseEntityHandler):
    """Handler for ORDINAL entity detection and rendering."""

    @property
    def entity_type(self) -> str:
        """Entity type string identifier."""
        return "ordinal"

    def parse(
        self,
        span: Span,
        lang: BaseLanguage,
        config: PipelineConfig | None = None,
    ) -> str:
        """Parse ordinal expressions into standard numeric ordinal form.

        Args:
            span: Detected ordinal Span.
            lang: Language plugin instance.
            config: Optional PipelineConfig options.

        Returns:
            Formatted ordinal string (e.g. '25th' or '1st').
        """
        text = span.original_text.strip()
        tokenizer = IndicTokenizer(lang=lang.lang_code)
        tokens = [t.text for t in tokenizer.tokenize(text)]
        val = lang.parse_ordinal_to_int(text)
        if not val and tokens:
            val = lang.parse_number_tokens(tokens)
        if not val:
            return text

        is_english_tok = text.lower() in ENGLISH_ORDINALS or any(
            t.lower() in ENGLISH_ORDINALS for t in tokens
        )

        if (
            lang.lang_code in ("ta", "te", "kn", "hi", "or", "mr", "pa")
            and not is_english_tok
        ):
            return str(val)

        # Format ordinal suffix based on English or language default
        last_two = val % 100
        last_digit = val % 10
        if 11 <= last_two <= 13:
            suffix = "th"
        elif last_digit == 1:
            suffix = "st"
        elif last_digit == 2:
            suffix = "nd"
        elif last_digit == 3:
            suffix = "rd"
        else:
            suffix = "th"

        return f"{val}{suffix}"
