"""Parser for decimal entities in Indic languages (Hindi, Telugu, etc.)."""

from indic_itn.base import Entity
from indic_itn.loader import load_resource
from indic_itn.parsers.base import BaseParser
from indic_itn.parsers.number import NumberParser
from indic_itn.tokenizer import IndicTokenizer


class DecimalParser(BaseParser):
    """Parser to format spoken decimal values into digit notation."""

    def __init__(self, lang: str = "hi") -> None:
        """Initializes DecimalParser by loading language number dictionaries.

        Args:
            lang: Language code ("hi", "te", etc.). Defaults to "hi".
        """
        self.lang = lang
        self._tokenizer = IndicTokenizer(lang=lang)
        self._number_parser = NumberParser(lang=lang)

        keywords_res = load_resource(lang, "keywords")
        dec_kw = keywords_res.get("decimal", {})
        self._decimal_indicators = set(dec_kw.get("indicators", []))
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
            The string "decimal".
        """
        return "decimal"

    def parse(self, entity: Entity) -> str:
        """Parse spoken decimal values to digit notation.

        Args:
            entity: The detected decimal Entity.

        Returns:
            The formatted decimal string.
        """
        tokens = [t.text for t in self._tokenizer.tokenize(entity.text)]

        from indic_itn.core.registry import get_language

        lang_obj = get_language(self.lang)
        is_negative = bool(entity.metadata.get("is_negative"))
        if tokens and lang_obj.is_negative_token(tokens[0]):
            is_negative = True
            tokens = tokens[1:]
        elif is_negative and tokens and lang_obj.is_negative_token(tokens[0]):
            tokens = tokens[1:]

        # Find the decimal indicator token
        split_idx = -1
        for idx, t in enumerate(tokens):
            if t.lower() in self._decimal_indicators or t == ".":
                split_idx = idx
                break

        if split_idx == -1:
            # Fallback: parse as a whole number if no decimal indicator is found
            res = self._number_parser.parse(entity)
            return f"-{res.lstrip('-−–')}" if is_negative else res

        left_tokens = tokens[:split_idx]
        right_tokens = tokens[split_idx + 1 :]

        # Parse integer part
        integer_str = "0"
        if left_tokens:
            left_str = " ".join(left_tokens)
            integer_str = self._number_parser.parse(
                Entity(left_str, "number", 0, len(left_str))
            ).lstrip("-−–")

        # Parse fractional part digit-by-digit
        fractional_parts = []
        for t in right_tokens:
            t_lower = t.lower()
            if t in self._word_to_digit:
                fractional_parts.append(self._word_to_digit[t])
            elif t_lower in self._word_to_digit:
                fractional_parts.append(self._word_to_digit[t_lower])
            else:
                mapped_chars = []
                for c in t:
                    if c in self._script_digits:
                        mapped_chars.append(self._script_digits[c])
                    elif c.isdigit():
                        mapped_chars.append(c)
                if mapped_chars:
                    fractional_parts.append("".join(mapped_chars))

        fractional_str = "".join(fractional_parts) if fractional_parts else "0"
        res = f"{integer_str}.{fractional_str}"
        return f"-{res.lstrip('-−–')}" if is_negative else res


class HindiDecimalParser(DecimalParser):
    """Hindi-specific decimal parser."""

    def __init__(self) -> None:
        """Initializes HindiDecimalParser."""
        super().__init__(lang="hi")


class TeluguDecimalParser(DecimalParser):
    """Telugu-specific decimal parser."""

    def __init__(self) -> None:
        """Initializes TeluguDecimalParser."""
        super().__init__(lang="te")


class KannadaDecimalParser(DecimalParser):
    """Kannada-specific decimal parser."""

    def __init__(self) -> None:
        """Initializes KannadaDecimalParser."""
        super().__init__(lang="kn")


class TamilDecimalParser(DecimalParser):
    """Tamil-specific decimal parser."""

    def __init__(self) -> None:
        """Initializes TamilDecimalParser."""
        super().__init__(lang="ta")


class OdiaDecimalParser(DecimalParser):
    """Odia-specific decimal parser."""

    def __init__(self) -> None:
        """Initializes OdiaDecimalParser."""
        super().__init__(lang="or")


class MarathiDecimalParser(DecimalParser):
    """Marathi-specific decimal parser."""

    def __init__(self) -> None:
        """Initializes MarathiDecimalParser."""
        super().__init__(lang="mr")


class PunjabiDecimalParser(DecimalParser):
    """Punjabi-specific decimal parser."""

    def __init__(self) -> None:
        """Initializes PunjabiDecimalParser."""
        super().__init__(lang="pa")
