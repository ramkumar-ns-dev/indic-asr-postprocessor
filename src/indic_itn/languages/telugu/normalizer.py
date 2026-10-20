"""Telugu language plugin implementation for Indic ITN."""

from typing import Any

from indic_itn.languages.base import BaseLanguage


class TeluguLanguage(BaseLanguage):
    """Telugu language plugin for Telugu script and spoken Telugu."""

    def __init__(self) -> None:
        """Initialize Telugu language plugin."""
        super().__init__(lang_code="te")

    def parse_number_tokens(self, tokens: list[str]) -> Any:
        """Parse a list of spoken Telugu number tokens into an integer or safe string.

        Handles:
            - Ambiguous/invalid large multiplier combinations like ['3004', 'వందలు'] -> '3004 వందలు'
            - Valid hundred combinations like ['15', 'వందలు'] -> 1500, ['3', 'వందలు'] -> 300
            - General number tokens via super().parse_number_tokens()
        """
        if not tokens:
            return 0

        # Check for [count, 'వందలు'] or [count, 'hundreds']
        if len(tokens) == 2 and tokens[1] in ("వందలు", "hundreds"):
            val = self.parse_word_to_int(tokens[0])
            if val is not None:
                if val < 100:
                    return val * 100
                # Ambiguous / invalid count of hundreds (e.g. 3004 వందలు) -> preserve safely
                return " ".join(tokens)

        return super().parse_number_tokens(tokens)
