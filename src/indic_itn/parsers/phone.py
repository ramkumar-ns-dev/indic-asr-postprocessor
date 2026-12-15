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
        for category in ["digits", "numbers", "tens", "hundreds"]:
            if category in numbers_res:
                for word, val in numbers_res[category].items():
                    self._word_to_digit[word] = str(val)

        from indic_itn.parsers.number import NumberParser

        self._number_parser = NumberParser(lang=lang)
        self._multipliers_keys = set(numbers_res.get("hundreds", {}).keys()) | set(
            numbers_res.get("multipliers", {}).keys()
        )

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
        if tokens and (
            tokens[0] in self._plus_tokens or tokens[0].lower() in self._plus_tokens
        ):
            plus_prefix = "+"
            tokens = tokens[1:]

        repeat = 1
        idx = 0
        n = len(tokens)
        while idx < n:
            token = tokens[idx]
            token_lower = token.lower()

            # Check for double/triple modifiers
            if token in self._double_tokens or token_lower in self._double_tokens:
                repeat = 2
                idx += 1
                continue
            if token in self._triple_tokens or token_lower in self._triple_tokens:
                repeat = 3
                idx += 1
                continue

            digit_str = ""
            # Check 2-token multiplier sequence (e.g. "आठ सौ", "eight hundred", "ఎనిమిది వందల")
            if idx + 1 < n:
                t_next = tokens[idx + 1]
                if (
                    t_next in self._multipliers_keys
                    or t_next.lower() in self._multipliers_keys
                ):
                    sub_val = self._number_parser._parse_token_value(token)
                    if 1 <= sub_val <= 9:
                        sub_phrase = f"{token} {t_next}"
                        val = self._number_parser.parse(
                            Entity(sub_phrase, "number", 0, len(sub_phrase))
                        )
                        if val != "0":
                            digit_str = val
                            idx += 2

            if not digit_str:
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
                idx += 1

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


class KannadaPhoneParser(PhoneParser):
    """Kannada-specific phone parser."""

    def __init__(self) -> None:
        """Initializes KannadaPhoneParser."""
        super().__init__(lang="kn")


class TamilPhoneParser(PhoneParser):
    """Tamil-specific phone parser."""

    def __init__(self) -> None:
        """Initializes TamilPhoneParser."""
        super().__init__(lang="ta")


class OdiaPhoneParser(PhoneParser):
    """Odia-specific phone parser."""

    def __init__(self) -> None:
        """Initializes OdiaPhoneParser."""
        super().__init__(lang="or")


class MarathiPhoneParser(PhoneParser):
    """Marathi-specific phone parser."""

    def __init__(self) -> None:
        """Initializes MarathiPhoneParser."""
        super().__init__(lang="mr")


class PunjabiPhoneParser(PhoneParser):
    """Punjabi-specific phone parser."""

    def __init__(self) -> None:
        """Initializes PunjabiPhoneParser."""
        super().__init__(lang="pa")
