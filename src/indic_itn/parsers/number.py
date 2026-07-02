"""Parser for numerical entities in Hindi."""

from indic_itn.base import Entity
from indic_itn.loader import load_hindi_resource
from indic_itn.parsers.base import BaseParser
from indic_itn.tokenizer import HindiTokenizer


class NumberParser(BaseParser):
    """Parser to convert spoken Hindi numbers into digits."""

    def __init__(self) -> None:
        """Initializes the NumberParser by loading Hindi number dictionaries."""
        numbers_res = load_hindi_resource("numbers")
        ordinals_res = load_hindi_resource("ordinals")

        self._word_to_val: dict[str, int] = {}
        for category in ["digits", "numbers", "tens"]:
            for word, val in numbers_res[category].items():
                self._word_to_val[word] = val

        for word, val in ordinals_res["ordinals"].items():
            self._word_to_val[word] = val

        self._multipliers: dict[str, int] = {
            "सौ": 100,
            "सैकड़ा": 100,
            "सैकड़ा": 100,
            "हज़ार": 1000,
            "हजार": 1000,
            "के": 1000,
            "लाख": 100000,
            "करोड़": 10000000,
            "करोड": 10000000,
            "करौड़": 10000000,
        }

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
        if text.isdigit():
            return int(text)
        return 0

    def parse(self, entity: Entity) -> str:
        """Parse spoken Hindi numbers to digits.

        Args:
            entity: The detected numerical Entity.

        Returns:
            The numeric string representation.
        """
        tokenizer = HindiTokenizer()
        tokens = [t.text for t in tokenizer.tokenize(entity.text)]

        if not tokens:
            return "0"

        grand_total = 0
        accumulated_value = 0

        for token in tokens:
            if token in self._multipliers:
                multiplier = self._multipliers[token]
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
        return str(grand_total)
