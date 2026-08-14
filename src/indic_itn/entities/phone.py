from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.span import Span
from indic_itn.core.tokenizer import IndicTokenizer
from indic_itn.entities.base import BaseEntityHandler
from indic_itn.languages.base import BaseLanguage


class PhoneEntityHandler(BaseEntityHandler):
    """Handler for PHONE_NUMBER entity detection and digit normalization."""

    @property
    def entity_type(self) -> str:
        """Entity type string identifier."""
        return "phone"

    def parse(
        self,
        span: Span,
        lang: BaseLanguage,
        config: PipelineConfig | None = None,
    ) -> str:
        """Parse spoken phone number sequence into standard unformatted digits.

        Args:
            span: Detected phone number Span.
            lang: Language plugin instance.
            config: Optional PipelineConfig options.

        Returns:
            Formatted phone number string (e.g. '9876543210' or '+919876543210').
        """
        tokenizer = IndicTokenizer(lang=lang.lang_code)
        tokens = [t.text for t in tokenizer.tokenize(span.original_text)]

        if not tokens:
            return span.original_text

        phone_kw = lang.phone_keywords
        plus_tokens = set(phone_kw.get("plus_tokens", ["प्लस", "plus", "+", "ప్లస్"]))
        double_tokens = set(phone_kw.get("double_tokens", ["डबल", "double"]))
        triple_tokens = set(phone_kw.get("triple_tokens", ["ट्रिपल", "triple"]))
        script_digits = lang.script_digits
        digits_map = lang.digits_map
        numbers_map = lang.numbers_map
        multipliers_map = lang.multipliers_map

        result_digits: list[str] = []
        plus_prefix = ""

        # Handle plus prefix
        if tokens and (tokens[0] in plus_tokens or tokens[0].lower() in plus_tokens):
            plus_prefix = "+"
            tokens = tokens[1:]

        repeat = 1
        idx = 0
        n = len(tokens)

        while idx < n:
            token = tokens[idx]
            token_lower = token.lower()

            # Check for double / triple digit modifiers
            if token in double_tokens or token_lower in double_tokens:
                repeat = 2
                idx += 1
                continue
            if token in triple_tokens or token_lower in triple_tokens:
                repeat = 3
                idx += 1
                continue

            digit_str = ""

            # Check 2-token multiplier sequence (e.g. "आठ सौ" / "eight hundred")
            if idx + 1 < n:
                t_next = tokens[idx + 1]
                t_next_key = t_next if t_next in multipliers_map else t_next.lower()
                if t_next_key in multipliers_map:
                    val = lang.parse_word_to_int(token)
                    if val is not None and 1 <= val <= 9:
                        mult = multipliers_map[t_next_key]
                        calculated = val * mult
                        digit_str = str(calculated)
                        idx += 2

            if not digit_str:
                if token in digits_map:
                    digit_str = str(digits_map[token])
                elif token_lower in digits_map:
                    digit_str = str(digits_map[token_lower])
                elif token in numbers_map:
                    digit_str = str(numbers_map[token])
                elif token_lower in numbers_map:
                    digit_str = str(numbers_map[token_lower])
                else:
                    # Character by character digit extraction
                    mapped_chars = []
                    for c in token:
                        if c in script_digits:
                            mapped_chars.append(script_digits[c])
                        elif c.isdigit():
                            mapped_chars.append(c)
                    if mapped_chars:
                        digit_str = "".join(mapped_chars)
                idx += 1

            if digit_str:
                result_digits.append(digit_str * repeat)
                repeat = 1

        phone_num = "".join(result_digits)
        # If output clean digits, assemble
        if phone_num:
            return plus_prefix + phone_num
        return span.original_text
