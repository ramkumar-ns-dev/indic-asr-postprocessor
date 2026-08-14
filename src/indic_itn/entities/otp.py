from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.span import Span
from indic_itn.core.tokenizer import IndicTokenizer
from indic_itn.entities.base import BaseEntityHandler
from indic_itn.languages.base import BaseLanguage


class OtpEntityHandler(BaseEntityHandler):
    """Handler for OTP entity parsing and digit rendering."""

    @property
    def entity_type(self) -> str:
        """Entity type string identifier."""
        return "otp"

    def parse(
        self,
        span: Span,
        lang: BaseLanguage,
        config: PipelineConfig | None = None,
    ) -> str:
        """Parse spoken OTP code into digit sequence (e.g. '654321').

        Args:
            span: Detected OTP Span.
            lang: Language plugin instance.
            config: Optional PipelineConfig options.

        Returns:
            Formatted digit sequence string.
        """
        text = span.original_text.strip()
        tokenizer = IndicTokenizer(lang=lang.lang_code)
        tokens = [t.text for t in tokenizer.tokenize(text)]

        digits_map = lang.digits_map
        numbers_map = lang.numbers_map
        script_digits = lang.script_digits
        phone_kw = lang.phone_keywords
        double_tokens = set(phone_kw.get("double_tokens", []))
        triple_tokens = set(phone_kw.get("triple_tokens", []))

        result_digits: list[str] = []
        repeat = 1

        for token in tokens:
            token_lower = token.lower()
            if token in double_tokens or token_lower in double_tokens:
                repeat = 2
                continue
            if token in triple_tokens or token_lower in triple_tokens:
                repeat = 3
                continue

            digit_str = ""
            if token in digits_map:
                digit_str = str(digits_map[token])
            elif token_lower in digits_map:
                digit_str = str(digits_map[token_lower])
            elif token in numbers_map:
                digit_str = str(numbers_map[token])
            elif token_lower in numbers_map:
                digit_str = str(numbers_map[token_lower])
            else:
                mapped_chars = []
                for c in token:
                    if c in script_digits:
                        mapped_chars.append(script_digits[c])
                    elif c.isdigit():
                        mapped_chars.append(c)
                if mapped_chars:
                    digit_str = "".join(mapped_chars)

            if digit_str:
                result_digits.append(digit_str * repeat)
                repeat = 1

        otp_str = "".join(result_digits)
        return otp_str if otp_str else text
