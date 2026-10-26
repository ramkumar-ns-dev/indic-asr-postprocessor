from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.span import Span
from indic_itn.core.tokenizer import IndicTokenizer
from indic_itn.entities.base import BaseEntityHandler
from indic_itn.languages.base import BaseLanguage


class NumberEntityHandler(BaseEntityHandler):
    """Handler for general NUMBER entity parsing and digit rendering."""

    @property
    def entity_type(self) -> str:
        """Entity type string identifier."""
        return "number"

    def parse(
        self,
        span: Span,
        lang: BaseLanguage,
        config: PipelineConfig | None = None,
    ) -> str:
        """Parse spoken number words or native script digits to ASCII numeric string.

        Args:
            span: Detected general number Span.
            lang: Language plugin instance.
            config: Optional PipelineConfig options.

        Returns:
            ASCII numeric string (e.g. '2', '500', '10000', '20510000').
        """
        text = span.original_text.strip()
        is_negative = bool(span.metadata.get("is_negative"))

        # Convert native script digits to ASCII digits if present
        script_digits = lang.script_digits
        converted_digits = "".join(script_digits.get(c, c) for c in text)

        if converted_digits.isdigit():
            return f"-{converted_digits}" if is_negative else converted_digits

        tokenizer = IndicTokenizer(lang=lang.lang_code)
        tokens = [t.text for t in tokenizer.tokenize(text)]

        # Check for leading negative marker
        if tokens and lang.is_negative_token(tokens[0]):
            is_negative = True
            tokens = tokens[1:]
        elif is_negative and tokens and lang.is_negative_token(tokens[0]):
            tokens = tokens[1:]

        if not tokens:
            return "-0" if is_negative else "0"

        phone_kw = lang.phone_keywords
        double_tokens = set(phone_kw.get("double_tokens", []))
        triple_tokens = set(phone_kw.get("triple_tokens", []))
        digits_map = lang.digits_map
        multipliers_map = lang.multipliers_map

        # Check if the sequence is a series of single digits or double/triple modifiers
        is_digit_sequence = True
        has_modifier = False

        for t in tokens:
            t_lower = t.lower()
            if (
                t in double_tokens
                or t_lower in double_tokens
                or t in triple_tokens
                or t_lower in triple_tokens
            ):
                has_modifier = True
                continue
            if t in multipliers_map or t_lower in multipliers_map:
                is_digit_sequence = False
                break
            if (
                t in digits_map
                or t_lower in digits_map
                or (t.isdigit() and len(t) == 1)
            ):
                continue
            # If token is a tens or compound number (e.g. 20, 30), not single-digit sequence
            is_digit_sequence = False

        if is_digit_sequence and (has_modifier or len(tokens) >= 2):
            if (
                lang.lang_code == "te"
                and not has_modifier
                and len(tokens) >= 2
                and all(t.lower() == tokens[0].lower() for t in tokens)
            ):
                res = [str(lang.parse_word_to_int(t) or t) for t in tokens]
                joined = " ".join(res)
                return f"-{joined.lstrip('-−–')}" if is_negative else joined

            result_digits: list[str] = []
            repeat = 1
            for t in tokens:
                t_lower = t.lower()
                if t in double_tokens or t_lower in double_tokens:
                    repeat = 2
                    continue
                if t in triple_tokens or t_lower in triple_tokens:
                    repeat = 3
                    continue
                val = lang.parse_word_to_int(t)
                if val is not None:
                    result_digits.append(str(val) * repeat)
                elif t.isdigit():
                    result_digits.append(t * repeat)
                repeat = 1
            if result_digits:
                res_str = "".join(result_digits)
                return f"-{res_str.lstrip('-−–')}" if is_negative else res_str

        parsed_val = lang.parse_number_tokens(tokens)
        try:
            if int(parsed_val) == parsed_val:
                res_val = str(int(parsed_val))
            else:
                res_val = str(parsed_val)
        except (ValueError, TypeError):
            res_val = str(parsed_val)

        if is_negative:
            return f"-{res_val.lstrip('-−–')}"
        return res_val
