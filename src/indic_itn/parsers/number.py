"""Parser for numerical entities in Indic languages (Hindi, Telugu, etc.)."""

from indic_itn.base import Entity
from indic_itn.loader import load_resource
from indic_itn.parsers.base import BaseParser
from indic_itn.tokenizer import IndicTokenizer


class NumberParser(BaseParser):
    """Parser to convert spoken Indic numbers into digits."""

    def __init__(self, lang: str = "hi") -> None:
        """Initializes the NumberParser by loading language number dictionaries.

        Args:
            lang: Language code ("hi", "te", etc.). Defaults to "hi".
        """
        self.lang = lang
        self._tokenizer = IndicTokenizer(lang=lang)

        numbers_res = load_resource(lang, "numbers")

        self._word_to_val: dict[str, int] = {}
        for category in ["digits", "numbers", "tens"]:
            if category in numbers_res:
                for word, val in numbers_res[category].items():
                    self._word_to_val[word] = val

        # Dynamically build multipliers dictionary from resources
        self._multipliers: dict[str, int] = {}
        for key, val in numbers_res.get("hundreds", {}).items():
            self._multipliers[key] = val
        for key, val in numbers_res.get("multipliers", {}).items():
            self._multipliers[key] = val
        for key, val in numbers_res.get("lakh", {}).items():
            self._multipliers[key] = val
        for key, val in numbers_res.get("crore", {}).items():
            self._multipliers[key] = val

    @property
    def entity_type(self) -> str:
        """The entity type this parser handles.

        Returns:
            The string "number".
        """
        return "number"

    def _parse_token_value(self, text: str) -> int:
        """Helper to resolve a single token text to an integer value.

        Args:
            text: The word or digit token text.

        Returns:
            The integer representation of the word or digit.
        """
        if text in self._word_to_val:
            return self._word_to_val[text]
        text_lower = text.lower()
        if text_lower in self._word_to_val:
            return self._word_to_val[text_lower]

        import re

        clean_ord = re.sub(
            r"(st|nd|rd|th|ஆம்|ஆவது|வது|వ|వవ|నే|ನೇಯ|वां|वा|वीं|वी|वें|व्या|ତମ|ତମା|ମ|ୟ|ର୍ଥ|ଷ୍ଠ)$",
            "",
            text_lower,
        )
        if clean_ord and clean_ord in self._word_to_val:
            return self._word_to_val[clean_ord]

        if text.isdigit():
            return int(text)
        if clean_ord and clean_ord.isdigit():
            return int(clean_ord)

        return 0

    def parse(self, entity: Entity) -> str:
        """Parse spoken numbers to digits.

        Args:
            entity: The detected numerical Entity.

        Returns:
            The numeric string representation.
        """
        tokens = [t.text for t in self._tokenizer.tokenize(entity.text)]

        if not tokens:
            return "0"

        from indic_itn.core.registry import get_language

        lang_obj = get_language(self.lang)
        is_negative = bool(entity.metadata.get("is_negative"))
        if tokens and lang_obj.is_negative_token(tokens[0]):
            is_negative = True
            tokens = tokens[1:]
        elif is_negative and tokens and lang_obj.is_negative_token(tokens[0]):
            tokens = tokens[1:]

        if not tokens:
            return "-0" if is_negative else "0"

        if hasattr(lang_obj, "parse_number_tokens"):
            val = lang_obj.parse_number_tokens(tokens)
            res = str(int(val)) if int(val) == val else str(val)
            return f"-{res.lstrip('-−–')}" if is_negative else res

        grand_total = 0
        accumulated_value = 0

        for token in tokens:
            tok_key = token if token in self._multipliers else token.lower()
            if tok_key in self._multipliers:
                multiplier = self._multipliers[tok_key]
                if accumulated_value == 0:
                    accumulated_value = 1
                if multiplier == 100:
                    accumulated_value *= 100
                else:
                    accumulated_value *= multiplier
                    grand_total += accumulated_value
                    accumulated_value = 0
            else:
                val = self._parse_token_value(token)
                accumulated_value += val

        grand_total += accumulated_value
        res = str(grand_total)
        return f"-{res.lstrip('-−–')}" if is_negative else res


class HindiNumberParser(NumberParser):
    """Hindi-specific number parser."""

    def __init__(self) -> None:
        """Initializes HindiNumberParser."""
        super().__init__(lang="hi")


class TeluguNumberParser(NumberParser):
    """Telugu-specific number parser."""

    def __init__(self) -> None:
        """Initializes TeluguNumberParser."""
        super().__init__(lang="te")


class KannadaNumberParser(NumberParser):
    """Kannada-specific number parser."""

    def __init__(self) -> None:
        """Initializes KannadaNumberParser."""
        super().__init__(lang="kn")


class TamilNumberParser(NumberParser):
    """Tamil-specific number parser."""

    def __init__(self) -> None:
        """Initializes TamilNumberParser."""
        super().__init__(lang="ta")


class OdiaNumberParser(NumberParser):
    """Odia-specific number parser."""

    def __init__(self) -> None:
        """Initializes OdiaNumberParser."""
        super().__init__(lang="or")


class MarathiNumberParser(NumberParser):
    """Marathi-specific number parser."""

    def __init__(self) -> None:
        """Initializes MarathiNumberParser."""
        super().__init__(lang="mr")


class PunjabiNumberParser(NumberParser):
    """Punjabi-specific number parser."""

    def __init__(self) -> None:
        """Initializes PunjabiNumberParser."""
        super().__init__(lang="pa")
