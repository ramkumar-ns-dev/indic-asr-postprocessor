"""Parser for OTP (One-Time Password) entities in Hindi."""

from indic_itn.base import Entity
from indic_itn.loader import load_hindi_resource
from indic_itn.parsers.base import BaseParser
from indic_itn.tokenizer import HindiTokenizer


class OtpParser(BaseParser):
    """Parser to format spoken OTP codes into digit sequences."""

    def __init__(self) -> None:
        """Initializes the OtpParser by loading Hindi number dictionaries."""
        numbers_res = load_hindi_resource("numbers")

        self._word_to_digit: dict[str, str] = {}
        for category in ["digits", "numbers", "tens"]:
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
        tokenizer = HindiTokenizer()
        tokens = [t.text for t in tokenizer.tokenize(entity.text)]

        result_digits: list[str] = []
        for token in tokens:
            digit_str = ""
            if token in self._word_to_digit:
                digit_str = self._word_to_digit[token]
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
                for c in token:
                    if c in dev_digits:
                        mapped_chars.append(dev_digits[c])
                    elif c.isdigit():
                        mapped_chars.append(c)
                if mapped_chars:
                    digit_str = "".join(mapped_chars)

            if digit_str:
                result_digits.append(digit_str)

        return "".join(result_digits)
