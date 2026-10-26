"""English language plugin implementation for Indic ITN."""

from typing import Any

from indic_itn.languages.base import BaseLanguage

FRACTION_DENOMINATOR_MAP: dict[str, int] = {
    "half": 2,
    "halves": 2,
    "third": 3,
    "thirds": 3,
    "quarter": 4,
    "quarters": 4,
    "fourth": 4,
    "fourths": 4,
    "fifth": 5,
    "fifths": 5,
    "sixth": 6,
    "sixths": 6,
    "seventh": 7,
    "sevenths": 7,
    "eighth": 8,
    "eighths": 8,
    "ninth": 9,
    "ninths": 9,
    "tenth": 10,
    "tenths": 10,
}


class EnglishLanguage(BaseLanguage):
    """English language plugin for Latin script and spoken English."""

    def __init__(self) -> None:
        """Initialize English language plugin."""
        super().__init__(lang_code="en")

    def is_fractional_token(self, token: str) -> bool:
        """Check if a token represents an English fractional denominator."""
        tok = token.strip().lower()
        return tok in FRACTION_DENOMINATOR_MAP

    def is_num_token(self, token: str) -> bool:
        """Check if a token represents any English numeric or fractional token."""
        tok = token.strip().lower()
        if tok in {
            "hours",
            "hour",
            "minutes",
            "minute",
            "seconds",
            "second",
            "percent",
            "percentage",
            "point",
            "dollars",
            "dollar",
            "rupees",
            "rupee",
            "cents",
            "cent",
        }:
            return False
        if tok.isdigit() or tok.replace(".", "", 1).isdigit():
            return True
        if self.is_fractional_token(tok):
            return True
        if (
            tok in self._digits_map
            or tok in self._numbers_map
            or tok in self._multipliers_map
        ):
            return True
        if tok.startswith(("-", "−")) and len(tok) > 1:
            rest = tok[1:]
            if (
                rest.isdigit()
                or rest.replace(".", "", 1).isdigit()
                or self.is_num_token(rest)
            ):
                return True
        if "-" in tok:
            parts = tok.split("-")
            if any(
                p in self._numbers_map or p in self._digits_map for p in parts
            ) and all(
                p in self._numbers_map or p in self._digits_map or p.isdigit()
                for p in parts
            ):
                return True
        return False

    def parse_fractional_expression(self, tokens: list[str]) -> str | None:
        """Parse a sequence of tokens representing an English fraction.

        Examples:
            ['one', 'half'] -> '1/2'
            ['one', 'quarter'] -> '1/4'
            ['three', 'quarters'] -> '3/4'
        """
        clean = [t.lower() for t in tokens if t.lower() not in {"a", "an"}]
        if not clean:
            return None
        if len(clean) == 1 and clean[0] in FRACTION_DENOMINATOR_MAP:
            return f"1/{FRACTION_DENOMINATOR_MAP[clean[0]]}"
        if len(clean) == 2 and clean[1] in FRACTION_DENOMINATOR_MAP:
            num = self.parse_word_to_int(clean[0])
            if num is not None:
                return f"{num}/{FRACTION_DENOMINATOR_MAP[clean[1]]}"
        return None

    def parse_spoken_year(self, tokens: list[str]) -> int | None:
        """Parse colloquial spoken years like 'twenty twenty four' -> 2024."""
        clean = [t for t in tokens if t.lower() != "and"]
        if len(clean) >= 2:
            if len(clean) == 3 and clean[1].lower() in {"oh", "zero", "0"}:
                c_val = super().parse_number_tokens([clean[0]])
                d_val = super().parse_number_tokens([clean[2]])
                if 10 <= c_val <= 99 and 0 <= d_val <= 9:
                    return c_val * 100 + d_val
            for split in range(1, len(clean)):
                c_part = clean[:split]
                d_part = clean[split:]
                c_val = super().parse_number_tokens(c_part)
                d_val = super().parse_number_tokens(d_part)
                if 10 <= c_val <= 99 and 10 <= d_val <= 99:
                    return c_val * 100 + d_val
        return None

    def parse_word_to_int(self, word: str) -> int | None:
        """Parse a single word or hyphenated number token to integer."""
        val = super().parse_word_to_int(word)
        if val is not None:
            return val
        if "-" in word:
            parts = word.split("-")
            sub_vals = [super().parse_word_to_int(p) for p in parts]
            if all(v is not None for v in sub_vals):
                return sum(v for v in sub_vals if v is not None)
        return None

    def parse_ordinal_to_int(self, word: str) -> int | None:
        """Parse a single ordinal word or hyphenated ordinal token to integer."""
        val = super().parse_ordinal_to_int(word)
        if val is not None:
            return val
        if "-" in word:
            parts = word.split("-")
            if len(parts) == 2:
                v1 = self.parse_word_to_int(parts[0])
                v2 = super().parse_ordinal_to_int(parts[1])
                if v1 is not None and v2 is not None:
                    return v1 + v2
        return None

    def parse_number_tokens(self, tokens: list[str]) -> Any:
        """Parse a list of spoken number tokens into an integer or fraction."""
        if not tokens:
            return 0
        frac = self.parse_fractional_expression(tokens)
        if frac is not None:
            return frac
        clean_tokens = [t for t in tokens if t.lower() != "and"]
        expanded: list[str] = []
        for t in clean_tokens:
            if "-" in t and not t.startswith("-"):
                expanded.extend(t.split("-"))
            else:
                expanded.append(t)
        return super().parse_number_tokens(expanded)
