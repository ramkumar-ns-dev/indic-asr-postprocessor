"""Telugu language plugin implementation for Indic ITN."""

import re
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

    def preprocess(self, text: str) -> str:
        """Preprocess Telugu text before entity detection and tokenization.

        Handles:
            - Normalizing candidate ASR number-five variants ('అఐదు', 'యిదు') to standard 'ఐదు'
            - Compound spoken years (e.g., '2000 3లో' -> '2000 3 __TELO__')
            - Spoken Telugu number words with attached locative suffix 'లో'
              (e.g., 'మూడులో' -> 'మూడు __TELO__', 'ఒకటిలో' -> 'ఒకటి __TELO__')
              while preserving 4-digit numeric years like '2003లో', '1998లో', '2000లో', '2025లో'.
        """
        if not text:
            return text

        # 1. Candidate ASR variants for number 5
        text = re.sub(
            r"(?<![\u0C00-\u0C7F\w])(అఐదు|యిదు)(?![\u0C00-\u0C7F\w])", "ఐదు", text
        )

        # 2. Spoken years with partial numeric transcript: e.g. "2000 3లో" -> "2000 3 __TELO__"
        text = re.sub(
            r"\b(\d{4})\s+(\d{1,2})లో(?![\u0C00-\u0C7F\w])",
            r"\1 \2 __TELO__",
            text,
        )

        # 3. Spoken Telugu word numbers ending in bound locative suffix 'లో'
        # e.g., 'మూడులో' -> 'మూడు __TELO__', 'ఒకటిలో' -> 'ఒకటి __TELO__'
        def _detach_num_lo(match: re.Match[str]) -> str:
            stem = match.group(1)
            if (
                self.is_num_token(stem)
                or stem in self._numbers_map
                or stem in self._digits_map
            ):
                return f"{stem} __TELO__"
            return match.group(0)

        text = re.sub(
            r"(?<![\u0C00-\u0C7F\w])([\u0C00-\u0C7F]+)లో(?![\u0C00-\u0C7F\w])",
            _detach_num_lo,
            text,
        )

        return text

    def postprocess(self, text: str) -> str:
        """Postprocess Telugu text after entity normalization.

        Re-attaches the Telugu locative suffix 'లో' to normalized numerals.
        """
        if not text:
            return text

        # Re-attach 'లో' to the normalized number digits: e.g. "2003 __TELO__" -> "2003లో"
        text = re.sub(r"(\d+)\s*__TELO__", r"\1లో", text)

        # If __TELO__ remains for any un-normalized word, restore 'లో'
        text = re.sub(r"\s*__TELO__", "లో", text)

        return text
