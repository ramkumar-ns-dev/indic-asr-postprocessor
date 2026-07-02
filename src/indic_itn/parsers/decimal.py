"""Parser for decimal entities in Hindi."""

from indic_itn.base import Entity
from indic_itn.loader import load_hindi_resource
from indic_itn.parsers.base import BaseParser
from indic_itn.parsers.number import NumberParser
from indic_itn.tokenizer import HindiTokenizer


class DecimalParser(BaseParser):
    """Parser to format spoken decimal values into digit notation."""

    def __init__(self) -> None:
        """Initializes the DecimalParser by loading Hindi number dictionaries."""
        self._number_parser = NumberParser()
        self._decimal_indicators = {
            "दशमलव",
            "दशमलब",
            "पॉइंट",
            "पॉइन्ट",
            "point",
            "decimal",
        }

        numbers_res = load_hindi_resource("numbers")
        self._word_to_digit: dict[str, str] = {}
        for category in ["digits", "numbers", "tens"]:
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
        tokenizer = HindiTokenizer()
        tokens = [t.text for t in tokenizer.tokenize(entity.text)]

        # Find the decimal indicator token
        split_idx = -1
        for idx, t in enumerate(tokens):
            if t.lower() in self._decimal_indicators:
                split_idx = idx
                break

        if split_idx == -1:
            # Fallback: parse as a whole number if no decimal indicator is found
            return self._number_parser.parse(entity)

        left_tokens = tokens[:split_idx]
        right_tokens = tokens[split_idx + 1 :]

        # Parse integer part
        integer_str = "0"
        if left_tokens:
            left_str = " ".join(left_tokens)
            integer_str = self._number_parser.parse(
                Entity(left_str, "number", 0, len(left_str))
            )

        # Parse fractional part digit-by-digit
        fractional_parts = []
        for t in right_tokens:
            if t in self._word_to_digit:
                fractional_parts.append(self._word_to_digit[t])
            else:
                dev_digits = {
                    "०": "0",
                    "१": "1",
                    "२": "2",
                    "३": "3",
                    "४": "4",
                    "५": "5",
                    "६": "6",
                    "७": "7",
                    "८": "8",
                    "९": "9",
                }
                mapped_chars = []
                for c in t:
                    if c in dev_digits:
                        mapped_chars.append(dev_digits[c])
                    elif c.isdigit():
                        mapped_chars.append(c)
                if mapped_chars:
                    fractional_parts.append("".join(mapped_chars))

        fractional_str = "".join(fractional_parts) if fractional_parts else "0"

        return f"{integer_str}.{fractional_str}"
