from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.span import Span
from indic_itn.core.tokenizer import IndicTokenizer
from indic_itn.entities.base import BaseEntityHandler
from indic_itn.languages.base import BaseLanguage


class PercentageEntityHandler(BaseEntityHandler):
    """Handler for PERCENTAGE entity detection and rendering."""

    @property
    def entity_type(self) -> str:
        """Entity type string identifier."""
        return "percentage"

    def parse(
        self,
        span: Span,
        lang: BaseLanguage,
        config: PipelineConfig | None = None,
    ) -> str:
        """Parse spoken percentage into '%' or word notation (e.g. '25%' or '25 percent').

        Args:
            span: Detected percentage Span.
            lang: Language plugin instance.
            config: Optional PipelineConfig options.

        Returns:
            Formatted percentage string.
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

        pct_kw = lang.percentage_keywords
        indicators = set(pct_kw.get("indicators", []))

        split_idx = -1
        for idx, t in enumerate(tokens):
            if t.lower() in indicators or t in indicators:
                split_idx = idx
                break

        num_tokens = tokens[:split_idx] if split_idx != -1 else tokens

        if not num_tokens:
            val_str = "0"
        else:
            # Check if num_tokens contains a decimal indicator (e.g. 'point' / 'பாயிண்ட்')
            dec_kw = lang.decimal_keywords
            dec_indicators = set(dec_kw.get("indicators", []))
            dec_split_idx = -1
            for d_idx, dt in enumerate(num_tokens):
                if dt.lower() in dec_indicators or dt in dec_indicators:
                    dec_split_idx = d_idx
                    break

            if dec_split_idx != -1:
                left_tokens = num_tokens[:dec_split_idx]
                right_tokens = num_tokens[dec_split_idx + 1 :]
                int_part = lang.parse_number_tokens(left_tokens) if left_tokens else 0
                frac_parts = []
                for ft in right_tokens:
                    ft_val = lang.parse_word_to_int(ft)
                    if ft_val is not None:
                        frac_parts.append(str(ft_val))
                    elif ft.isdigit():
                        frac_parts.append(ft)
                frac_str = "".join(frac_parts) if frac_parts else "0"
                val_str = f"{int_part}.{frac_str}"
            else:
                asr_hundred_variants = {"अंडर", "हंडर", "हन्डर", "under"}
                if (
                    len(num_tokens) == 1
                    and num_tokens[0].lower() in asr_hundred_variants
                ):
                    val_str = "100"
                else:
                    val = lang.parse_number_tokens(num_tokens)
                    if int(val) == val:
                        val_str = str(int(val))
                    else:
                        val_str = str(val)

        format_policy = config.percentage_format if config else "symbol"
        sign = "-" if is_negative else ""
        if format_policy == "word":
            return f"{sign}{val_str.lstrip('-−–')} percent"
        return f"{sign}{val_str.lstrip('-−–')}%"
