from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.span import Span
from indic_itn.core.tokenizer import IndicTokenizer
from indic_itn.entities.base import BaseEntityHandler
from indic_itn.languages.base import BaseLanguage


class DecimalEntityHandler(BaseEntityHandler):
    """Handler for DECIMAL entity detection and digit rendering."""

    @property
    def entity_type(self) -> str:
        """Entity type string identifier."""
        return "decimal"

    def parse(
        self,
        span: Span,
        lang: BaseLanguage,
        config: PipelineConfig | None = None,
    ) -> str:
        """Parse spoken decimal values into digit notation (e.g. '3.14').

        Args:
            span: Detected decimal Span.
            lang: Language plugin instance.
            config: Optional PipelineConfig options.

        Returns:
            Formatted decimal string.
        """
        text = span.original_text.strip()
        is_negative = bool(span.metadata.get("is_negative"))

        tokenizer = IndicTokenizer(lang=lang.lang_code)
        tokens = [t.text for t in tokenizer.tokenize(text)]

        if tokens and lang.is_negative_token(tokens[0]):
            is_negative = True
            tokens = tokens[1:]
        elif is_negative and tokens and lang.is_negative_token(tokens[0]):
            tokens = tokens[1:]

        dec_kw = lang.decimal_keywords
        indicators = set(dec_kw.get("indicators", []))
        script_digits = lang.script_digits
        digits_map = lang.digits_map

        split_idx = -1
        for idx, t in enumerate(tokens):
            if t.lower() in indicators or t in indicators or t == ".":
                split_idx = idx
                break

        if split_idx == -1:
            val = lang.parse_number_tokens(tokens)
            val_str = str(val)
            return f"-{val_str.lstrip('-−–')}" if is_negative else val_str

        left_tokens = tokens[:split_idx]
        right_tokens = tokens[split_idx + 1 :]

        integer_val = lang.parse_number_tokens(left_tokens) if left_tokens else 0

        fractional_parts: list[str] = []
        for t in right_tokens:
            t_lower = t.lower()
            if t in digits_map:
                fractional_parts.append(str(digits_map[t]))
            elif t_lower in digits_map:
                fractional_parts.append(str(digits_map[t_lower]))
            else:
                parsed_val = lang.parse_word_to_int(t)
                if parsed_val is not None:
                    fractional_parts.append(str(parsed_val))
                else:
                    mapped_chars = []
                    for c in t:
                        if c in script_digits:
                            mapped_chars.append(script_digits[c])
                        elif c.isdigit():
                            mapped_chars.append(c)
                    if mapped_chars:
                        fractional_parts.append("".join(mapped_chars))

        fractional_str = "".join(fractional_parts) if fractional_parts else "0"
        res = f"{integer_val}.{fractional_str}"
        return f"-{res.lstrip('-−–')}" if is_negative else res
