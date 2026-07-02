"""Parser for currency entities in Hindi."""

from indic_itn.base import Entity
from indic_itn.parsers.base import BaseParser
from indic_itn.parsers.number import NumberParser
from indic_itn.tokenizer import HindiTokenizer


class CurrencyParser(BaseParser):
    """Parser to format spoken currency values into standard currency notation."""

    def __init__(self) -> None:
        """Initializes the CurrencyParser with an internal NumberParser."""
        self._number_parser = NumberParser()
        self._rupee_words = {
            "रुपया",
            "रुपये",
            "रुपए",
            "रु",
            "रू",
            "rupees",
            "rupee",
            "rs",
        }
        self._paise_words = {"पैसे", "पैसा", "paise", "paisa"}

    @property
    def entity_type(self) -> str:
        """The entity type this parser handles.

        Returns:
            The string "currency".
        """
        return "currency"

    def parse(self, entity: Entity) -> str:
        """Parse spoken currency into formatted currency string.

        Args:
            entity: The detected currency Entity.

        Returns:
            The formatted currency string.
        """
        tokenizer = HindiTokenizer()
        tokens = [t.text for t in tokenizer.tokenize(entity.text)]

        # Find rupee and paise segments using indicators
        rupee_idx = -1
        paise_idx = -1
        for idx, token in enumerate(tokens):
            token_lower = token.lower()
            if token_lower in self._rupee_words and rupee_idx == -1:
                rupee_idx = idx
            elif token_lower in self._paise_words and paise_idx == -1:
                paise_idx = idx

        rupee_tokens: list[str] = []
        paise_tokens: list[str] = []
        has_rupee_word = rupee_idx != -1

        if rupee_idx != -1 and paise_idx != -1:
            if rupee_idx < paise_idx:
                rupee_tokens = tokens[:rupee_idx]
                paise_tokens = tokens[rupee_idx + 1 : paise_idx]
            else:
                paise_tokens = tokens[:paise_idx]
                rupee_tokens = tokens[paise_idx + 1 : rupee_idx]
        elif rupee_idx != -1:
            rupee_tokens = tokens[:rupee_idx]
        elif paise_idx != -1:
            paise_tokens = tokens[:paise_idx]
        else:
            rupee_tokens = tokens

        # Parse rupee and paise values
        rupee_val = 0
        paise_val = 0

        if rupee_tokens and (has_rupee_word or not paise_tokens):
            rupee_str = " ".join(rupee_tokens)
            rupee_val = int(
                self._number_parser.parse(
                    Entity(rupee_str, "number", 0, len(rupee_str))
                )
            )

        if paise_tokens:
            paise_str = " ".join(paise_tokens)
            paise_val = int(
                self._number_parser.parse(
                    Entity(paise_str, "number", 0, len(paise_str))
                )
            )

        # Format output
        if rupee_val > 0 and paise_val > 0:
            return f"₹{rupee_val}.{paise_val:02d}"
        if rupee_val > 0:
            return f"₹{rupee_val}"
        if paise_val > 0:
            return f"₹0.{paise_val:02d}"

        # Fallback if both are 0
        return "₹0"
