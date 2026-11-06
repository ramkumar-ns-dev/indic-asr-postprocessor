"""Parser for OTP entities in Indic languages (Hindi, Telugu, etc.)."""

from indic_itn.base import Entity
from indic_itn.loader import load_resource
from indic_itn.parsers.base import BaseParser
from indic_itn.tokenizer import IndicTokenizer


class OtpParser(BaseParser):
    """Parser to format spoken OTP codes into digit sequences."""

    def __init__(self, lang: str = "hi") -> None:
        """Initializes OtpParser by loading language number dictionaries.

        Args:
            lang: Language code ("hi", "te", etc.). Defaults to "hi".
        """
        self.lang = lang
        self._tokenizer = IndicTokenizer(lang=lang)

        keywords_res = load_resource(lang, "keywords")
        self._script_digits: dict[str, str] = keywords_res.get("script_digits", {})

        numbers_res = load_resource(lang, "numbers")
        self._word_to_digit: dict[str, str] = {}
        for category in ["digits", "numbers", "tens", "hundreds"]:
            if category in numbers_res:
                for word, val in numbers_res[category].items():
                    self._word_to_digit[word] = str(val)

    @property
    def entity_type(self) -> str:
        """The entity type this parser handles.

        Returns:
            The string "otp".
        """
        return "otp"

    def parse(self, entity: Entity) -> str:
        """Parse spoken OTP codes to standard digits.

        Args:
            entity: The detected OTP Entity.

        Returns:
            The digit sequence representing the OTP.
        """
        tokens = [t.text for t in self._tokenizer.tokenize(entity.text)]

        result_digits: list[str] = []
        for token in tokens:
            digit_str = ""
            token_lower = token.lower()
            if token in self._word_to_digit:
                digit_str = self._word_to_digit[token]
            elif token_lower in self._word_to_digit:
                digit_str = self._word_to_digit[token_lower]
            else:
                mapped_chars = []
                for c in token:
                    if c in self._script_digits:
                        mapped_chars.append(self._script_digits[c])
                    elif c.isdigit():
                        mapped_chars.append(c)
                if mapped_chars:
                    digit_str = "".join(mapped_chars)

            if digit_str:
                result_digits.append(digit_str)

        return "".join(result_digits)


class HindiOtpParser(OtpParser):
    """Hindi-specific OTP parser."""

    def __init__(self) -> None:
        """Initializes HindiOtpParser."""
        super().__init__(lang="hi")


class TeluguOtpParser(OtpParser):
    """Telugu-specific OTP parser."""

    def __init__(self) -> None:
        """Initializes TeluguOtpParser."""
        super().__init__(lang="te")


class KannadaOtpParser(OtpParser):
    """Kannada-specific OTP parser."""

    def __init__(self) -> None:
        """Initializes KannadaOtpParser."""
        super().__init__(lang="kn")


class TamilOtpParser(OtpParser):
    """Tamil-specific OTP parser."""

    def __init__(self) -> None:
        """Initializes TamilOtpParser."""
        super().__init__(lang="ta")


class OdiaOtpParser(OtpParser):
    """Odia-specific OTP parser."""

    def __init__(self) -> None:
        """Initializes OdiaOtpParser."""
        super().__init__(lang="or")


class MarathiOtpParser(OtpParser):
    """Marathi-specific OTP parser."""

    def __init__(self) -> None:
        """Initializes MarathiOtpParser."""
        super().__init__(lang="mr")


class PunjabiOtpParser(OtpParser):
    """Punjabi-specific OTP parser."""

    def __init__(self) -> None:
        """Initializes PunjabiOtpParser."""
        super().__init__(lang="pa")
