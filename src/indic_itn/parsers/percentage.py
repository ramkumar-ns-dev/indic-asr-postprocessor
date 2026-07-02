"""Parser for percentage entities in Hindi."""

from indic_itn.base import Entity
from indic_itn.parsers.base import BaseParser
from indic_itn.parsers.number import NumberParser
from indic_itn.tokenizer import HindiTokenizer


class PercentageParser(BaseParser):
    """Parser to format spoken percentage expressions into '%' notation."""

    def __init__(self) -> None:
        """Initializes the PercentageParser by loading number parser."""
        self._number_parser = NumberParser()
        self._percentage_indicators = {
            "प्रतिशत",
            "फीसदी",
            "फीसदि",
            "percent",
            "percentage",
        }

    @property
    def entity_type(self) -> str:
        """The entity type this parser handles.

        Returns:
            The string "percentage".
        """
        return "percentage"

    def parse(self, entity: Entity) -> str:
        """Parse spoken percentage to '%' formatted expression.

        Args:
            entity: The detected percentage Entity.

        Returns:
            The normalized percentage string.
        """
        tokenizer = HindiTokenizer()
        tokens = [t.text for t in tokenizer.tokenize(entity.text)]

        # Find the indicator token index
        split_idx = -1
        for idx, t in enumerate(tokens):
            if t.lower() in self._percentage_indicators:
                split_idx = idx
                break

        num_tokens = tokens[:split_idx] if split_idx != -1 else tokens

        if not num_tokens:
            return "0%"

        num_str = " ".join(num_tokens)
        parsed_num = self._number_parser.parse(
            Entity(num_str, "number", 0, len(num_str))
        )
        return f"{parsed_num}%"
