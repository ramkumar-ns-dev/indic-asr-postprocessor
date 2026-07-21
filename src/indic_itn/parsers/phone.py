"""Parser for phone number entities in Indic languages (Hindi, Telugu, etc.)."""

from indic_itn.base import Entity
from indic_itn.loader import load_resource
from indic_itn.parsers.base import BaseParser
from indic_itn.tokenizer import IndicTokenizer


class PhoneParser(BaseParser):
    """Parser to format spoken phone numbers into a standard numeric representation."""

    def __init__(self, lang: str = "hi") -> None:
        """Initializes PhoneParser by loading language number dictionaries.

        Args:
            lang: Language code ("hi", "te", etc.). Defaults to "hi".
        """
        self.lang = lang
        self._tokenizer = IndicTokenizer(lang=lang)

        keywords_res = load_resource(lang, "keywords")
        phone_kw = keywords_res.get("phone", {})
        self._plus_tokens = set(phone_kw.get("plus_tokens", []))
        self._double_tokens = set(phone_kw.get("double_tokens", []))
        self._triple_tokens = set(phone_kw.get("triple_tokens", []))
        self._script_digits: dict[str, str] = keywords_res.get("script_digits", {})

        numbers_res = load_resource(lang, "numbers")
        self._word_to_digit: dict[str, str] = {}
        for category in ["digits", "numbers", "tens"]:
            if category in numbers_res:
                for word, val in numbers_res[category].items():
                    self._word_to_digit[word] = str(val)

    @property
    def entity_type(self) -> str:
        """The entity type this parser handles.

        Returns:
            The string "phone".
        """
        return "phone"

    def parse(self, entity: Entity) -> str:
        """Parse spoken phone numbers to standardized digits.

        Args:
            entity: The detected phone number Entity.

        Returns:
            The formatted phone number string.
        """
        tokens = [t.text for t in self._tokenizer.tokenize(entity.text)]

        result_digits: list[str] = []
        plus_prefix = ""

        # Check for plus prefix
        if tokens and tokens[0] in self._plus_tokens:
            plus_prefix = "+"
            tokens = tokens[1:]

        repeat = 1
        for token in tokens:
            # Check for double/triple modifiers
            if token in self._double_tokens:
                repeat = 2
                continue
            if token in self._triple_tokens:
                repeat = 3
                continue

            digit_str = ""
            if token in self._word_to_digit:
                digit_str = self._word_to_digit[token]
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
                result_digits.append(digit_str * repeat)
                repeat = 1

        return plus_prefix + "".join(result_digits)


class HindiPhoneParser(PhoneParser):
    """Hindi-specific phone parser."""

    def __init__(self) -> None:
        """Initializes HindiPhoneParser."""
        super().__init__(lang="hi")


class TeluguPhoneParser(PhoneParser):
    """Telugu-specific phone parser."""

    def __init__(self) -> None:
        """Initializes TeluguPhoneParser."""
        super().__init__(lang="te")
