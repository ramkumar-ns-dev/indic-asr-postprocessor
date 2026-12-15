"""Kannada language plugin implementation for Indic ITN."""

import re
from typing import Any

from indic_itn.languages.base import BaseLanguage

KANNADA_FRACTION_BASES: dict[str, float] = {
    # Half-fractions
    "ಒಂದೂವರೆ": 1.5,
    "ಒಂದುವರೆ": 1.5,
    "ಎರಡೂವರೆ": 2.5,
    "ಎರಡುವರೆ": 2.5,
    "ಮೂರೂವರೆ": 3.5,
    "ಮೂರುವರೆ": 3.5,
    "ನಾಲ್ಕೂವರೆ": 4.5,
    "ನಾಲ್ಕುವರೆ": 4.5,
    "ಐದೂವರೆ": 5.5,
    "ಐದುವರೆ": 5.5,
    "ಆರೂವರೆ": 6.5,
    "ಆರುವರೆ": 6.5,
    "ಏಳೂವರೆ": 7.5,
    "ಏಳುವರೆ": 7.5,
    "ಎಂಟೂವರೆ": 8.5,
    "ಎಂಟುವರೆ": 8.5,
    "ಒಂಬತ್ತೂವರೆ": 9.5,
    "ಒಂಬತ್ತುವರೆ": 9.5,
    "ಹತ್ತೂವರೆ": 10.5,
    "ಹತ್ತುವರೆ": 10.5,
    "ಹನ್ನೊಂದೂವರೆ": 11.5,
    "ಹನ್ನೊಂದುವರೆ": 11.5,
    "ಹನ್ನೆರಡೂವರೆ": 12.5,
    "ಹನ್ನೆರಡುವರೆ": 12.5,
    # Orthographic variants ending in ವರೇ
    "ಒಂದೂವರೇ": 1.5,
    "ಒಂದುವರೇ": 1.5,
    "ಎರಡೂವರೇ": 2.5,
    "ಎರಡುವರೇ": 2.5,
    "ಮೂರೂವರೇ": 3.5,
    "ಮೂರುವರೇ": 3.5,
    "ನಾಲ್ಕೂವರೇ": 4.5,
    "ನಾಲ್ಕುವರೇ": 4.5,
    "ಐದೂವರೇ": 5.5,
    "ಐದುವರೇ": 5.5,
    "ಆರೂವರೇ": 6.5,
    "ಆರುವರೇ": 6.5,
    "ಏಳೂವರೇ": 7.5,
    "ಏಳುವರೇ": 7.5,
    "ಎಂಟೂವರೇ": 8.5,
    "ಎಂಟುವರೇ": 8.5,
    "ಒಂಬತ್ತೂವರೇ": 9.5,
    "ಒಂಬತ್ತುವರೇ": 9.5,
    "ಹತ್ತೂವರೇ": 10.5,
    "ಹತ್ತುವರೇ": 10.5,
    "ಹನ್ನೊಂದೂವರೇ": 11.5,
    "ಹನ್ನೊಂದುವರೇ": 11.5,
    "ಹನ್ನೆರಡೂವರೇ": 12.5,
    "ಹನ್ನೆರಡುವರೇ": 12.5,
    # Standard quarters & halves
    "ಕಾಲು": 0.25,
    "ಅರ್ಧ": 0.5,
    "ಮುಕ್ಕಾಲು": 0.75,
    "ಒಂದೇಕಾಲು": 1.25,
    "ಒಂದೂಮುಕ್ಕಾಲು": 1.75,
    "ಎರಡೇಕಾಲು": 2.25,
    "ಎರಡೂಮುಕ್ಕಾಲು": 2.75,
    "ಮೂರೇಕಾಲು": 3.25,
    "ಮೂರೊ ಮುಕ್ಕಾಲು": 3.75,
    "ನಾಲ್ಕೇಕಾಲು": 4.25,
    "ನಾಲ್ಕೂಮುಕ್ಕಾಲು": 4.75,
    "ಐದೇಕಾಲು": 5.25,
    "ಐದೂಮುಕ್ಕಾಲು": 5.75,
}

KANNADA_FRACTION_MODIFIERS: dict[str, float] = {
    "ಸಾಡೆ": 0.5,
    "ಕಾಲು": 0.25,
    "ಮುಕ್ಕಾಲು": 0.75,
}

KANNADA_SCALES: dict[str, int] = {
    "ನೂರು": 100,
    "ನೂರ": 100,
    "hundred": 100,
    "hundreds": 100,
    "ಸಾವಿರ": 1000,
    "ಸಾವಿರದ": 1000,
    "thousand": 1000,
    "thousands": 1000,
    "k": 1000,
    "ಲಕ್ಷ": 100000,
    "ಲಕ್ಷದ": 100000,
    "ಲಕ್ಷಗಳ": 100000,
    "lakh": 100000,
    "lakhs": 100000,
    "lac": 100000,
    "lacs": 100000,
    "million": 1000000,
    "ಕೋಟಿ": 10000000,
    "ಕೋಟಿಯ": 10000000,
    "ಕೋಟಿಗಳ": 10000000,
    "crore": 10000000,
    "crores": 10000000,
    "billion": 1000000000,
}

KANNADA_RANGE_STEMS: dict[str, str] = {
    "ಒಂದರಿಂದ": "ಒಂದು ರಿಂದ",
    "ಒಂದಿಂದ": "ಒಂದು ರಿಂದ",
    "ಎರಡರಿಂದ": "ಎರಡು ರಿಂದ",
    "ಮೂರರಿಂದ": "ಮೂರು ರಿಂದ",
    "ನಾಲ್ಕರಿಂದ": "ನಾಲ್ಕು ರಿಂದ",
    "ಐದರಿಂದ": "ಐದು ರಿಂದ",
    "ಆರರಿಂದ": "ಆರು ರಿಂದ",
    "ಏಳರಿಂದ": "ಏಳು ರಿಂದ",
    "ಎಂಟರಿಂದ": "ಎಂಟು ರಿಂದ",
    "ಒಂಬತ್ತರಿಂದ": "ಒಂಬತ್ತು ರಿಂದ",
    "ಹತ್ತರಿಂದ": "ಹತ್ತು ರಿಂದ",
    "ಹನ್ನೊಂದರಿಂದ": "ಹನ್ನೊಂದು ರಿಂದ",
    "ಹನ್ನೆರಡರಿಂದ": "ಹನ್ನೆರಡು ರಿಂದ",
    "ಇಪ್ಪತ್ತರಿಂದ": "ಇಪ್ಪತ್ತು ರಿಂದ",
    "ಮೂವತ್ತರಿಂದ": "ಮೂವತ್ತು ರಿಂದ",
    "ನಲವತ್ತರಿಂದ": "ನಲವತ್ತು ರಿಂದ",
    "ಐವತ್ತರಿಂದ": "ಐವತ್ತು ರಿಂದ",
    "ಅರವತ್ತರಿಂದ": "ಅರವತ್ತು ರಿಂದ",
    "ಎಪ್ಪತ್ತರಿಂದ": "ಎಪ್ಪತ್ತು ರಿಂದ",
    "ಎಂಭತ್ತರಿಂದ": "ಎಂಭತ್ತು ರಿಂದ",
    "ಎಂಬತ್ತರಿಂದ": "ಎಂಬತ್ತು ರಿಂದ",
    "ತೊಂಬತ್ತರಿಂದ": "ತೊಂಬತ್ತು ರಿಂದ",
    "ನೂರರಿಂದ": "ನೂರು ರಿಂದ",
    "ಸಾವಿರದಿಂದ": "ಸಾವಿರ ರಿಂದ",
}

KANNADA_COLLOQUIAL_TENS: dict[str, int] = {
    "ಇಪ್ಪತ್": 20,
    "ಇಪ್ಪತ್ತು": 20,
    "ಮೂವತ್": 30,
    "ಮೂವತ್ತು": 30,
    "ನಲವತ್": 40,
    "ನಲವತ್ತು": 40,
    "ನಾಲ್ವತ್ತು": 40,
    "ಐವತ್": 50,
    "ಐವತ್ತು": 50,
    "ಅರವತ್": 60,
    "ಅರವತ್ತು": 60,
    "ಎಪ್ಪತ್": 70,
    "ಎಪ್ಪತ್ತು": 70,
    "ಎಂಭತ್": 80,
    "ಎಂಭತ್ತು": 80,
    "ಎಂಬತ್": 80,
    "ಎಂಬತ್ತು": 80,
    "ತೊಂಬತ್": 90,
    "ತೊಂಬತ್ತು": 90,
}


class KannadaLanguage(BaseLanguage):
    """Kannada language plugin for Kannada script and spoken Kannada."""

    def __init__(self) -> None:
        """Initialize Kannada language plugin."""
        super().__init__(lang_code="kn")

    def is_fractional_token(self, token: str) -> bool:
        """Check if a token represents a Kannada fractional word or modifier."""
        tok = token.strip().lower()
        return (
            tok in KANNADA_FRACTION_BASES
            or tok in KANNADA_FRACTION_MODIFIERS
            or token in KANNADA_FRACTION_BASES
            or token in KANNADA_FRACTION_MODIFIERS
        )

    def is_num_token(self, token: str) -> bool:
        """Check if a token represents any Kannada numeric or fractional token."""
        tok = token.strip()
        if tok in {
            "ಗಂಟೆಗಳು",
            "ಗಂಟೆಯ",
            "ಗಂಟೆಗಳ",
            "ನಿಮಿಷ",
            "ನಿಮಿಷಗಳು",
            "ನಿಮಿಷದ",
            "ಸೆಕೆಂಡ್",
            "ಸೆಕೆಂಡುಗಳು",
        }:
            return False
        if tok.isdigit() or tok.replace(".", "", 1).isdigit():
            return True
        if tok.startswith(("-", "−", "–")) and len(tok) > 1:
            rest = tok[1:]
            if (
                rest.isdigit()
                or rest.replace(".", "", 1).isdigit()
                or self.is_num_token(rest)
            ):
                return True
        if self.is_fractional_token(tok):
            return True
        if tok in self._digits_map or tok.lower() in self._digits_map:
            return True
        if tok in self._numbers_map or tok.lower() in self._numbers_map:
            return True
        if tok in self._multipliers_map or tok.lower() in self._multipliers_map:
            return True
        res = self.cross_script_resolver.resolve(tok)
        return res.numeric_value is not None

    def parse_fractional_expression(self, tokens: list[str]) -> float | int | None:
        """Parse a sequence of tokens representing a Kannada fractional expression.

        Examples:
            ['ಒಂದೂವರೆ'] -> 1.5
            ['ಎರಡೂವರೆ'] -> 2.5
            ['ಒಂದೂವರೆ', 'ಸಾವಿರ'] -> 1500
            ['ಎರಡೂವರೆ', 'ಸಾವಿರ'] -> 2500
            ['ಒಂದೂವರೆ', 'ಲಕ್ಷ'] -> 150000
            ['ಸಾಡೆ', 'ಮೂರು'] -> 3.5
        """
        if not tokens:
            return None

        n = len(tokens)
        first_tok = tokens[0].strip()

        has_frac = any(self.is_fractional_token(t) for t in tokens)
        if not has_frac:
            return None

        # 1. Standalone single fractional token
        if n == 1:
            if first_tok in KANNADA_FRACTION_BASES:
                return KANNADA_FRACTION_BASES[first_tok]
            if first_tok in KANNADA_FRACTION_MODIFIERS:
                return KANNADA_FRACTION_MODIFIERS[first_tok]

        # 2. Fixed fraction + Scale (e.g. ['ಒಂದೂವರೆ', 'ಸಾವಿರ'], ['ಎರಡೂವರೆ', 'ಲಕ್ಷ'])
        if first_tok in KANNADA_FRACTION_BASES:
            base_frac = KANNADA_FRACTION_BASES[first_tok]
            rest_tokens = tokens[1:]
            if all(
                t in KANNADA_SCALES or t.lower() in KANNADA_SCALES for t in rest_tokens
            ):
                scale_multiplier = 1
                for t in rest_tokens:
                    tok_scale = (
                        KANNADA_SCALES.get(t) or KANNADA_SCALES.get(t.lower()) or 1
                    )
                    scale_multiplier *= tok_scale
                res = base_frac * scale_multiplier
                return int(res) if res.is_integer() else res

        # 3. Modifier + Number (e.g. ['ಸಾಡೆ', 'ಮೂರು'])
        if first_tok in KANNADA_FRACTION_MODIFIERS:
            mod_val = KANNADA_FRACTION_MODIFIERS[first_tok]
            rest_tokens = tokens[1:]
            if rest_tokens:
                base_num_int = super().parse_number_tokens(rest_tokens)
                if base_num_int > 0:
                    combined_val = float(base_num_int) + mod_val
                    return (
                        int(combined_val) if combined_val.is_integer() else combined_val
                    )

        return None

    def _parse_kannada_num_with_suffix(self, tok: str) -> tuple[int | None, str]:
        """Parse a Kannada numeric token with an optional grammatical suffix.

        Handles suffixes like:
            - 'ರಲ್ಲಿ' (locative: in year)
            - 'ದಲ್ಲಿ' (locative: in year)
            - 'ನೇ' (ordinal: th)
            - 'ರ' (genitive: of year)
            - 'ಕ್ಕೆ' / 'ಗೆ' (dative: to year)

        Returns:
            Tuple of (numeric_value, suffix_string).
        """
        tok = tok.strip()
        suffixes = ["ರಲ್ಲಿ", "ದಲ್ಲಿ", "ನೇ", "ರ", "ಕ್ಕೆ", "ಗೆ"]
        for s in suffixes:
            if tok.endswith(s):
                base_part = tok[: -len(s)]
                if base_part.isdigit():
                    return int(base_part), s
                v = self.parse_word_to_int(base_part)
                if v is not None:
                    return v, s
                # Restore elided final 'ು' (e.g. ತೊಂಬತ್ತೆಂಟ -> ತೊಂಬತ್ತೆಂಟು, ನಾಲ್ಕ -> ನಾಲ್ಕು)
                cand = base_part + "ು"
                v = self.parse_word_to_int(cand)
                if v is not None:
                    return v, s
                # Check fraction bases
                if base_part in KANNADA_FRACTION_BASES:
                    frac_val = KANNADA_FRACTION_BASES[base_part]
                    if frac_val.is_integer():
                        return int(frac_val), s
                if cand in KANNADA_FRACTION_BASES:
                    frac_val = KANNADA_FRACTION_BASES[cand]
                    if frac_val.is_integer():
                        return int(frac_val), s

        if tok.isdigit():
            return int(tok), ""
        v = self.parse_word_to_int(tok)
        if v is not None:
            return v, ""
        return None, ""

    def parse_number_tokens(self, tokens: list[str]) -> Any:
        """Parse a list of spoken number/fraction tokens into an int or float."""
        if not tokens:
            return 0

        # Check for fractional expression first
        frac_res = self.parse_fractional_expression(tokens)
        if frac_res is not None:
            return frac_res

        # Check for non-additive pure digit sequences (e.g. phone/account digit sequences like '9 2 1 2 436 2')
        if len(tokens) >= 3 and all(t.isdigit() for t in tokens):
            return "".join(tokens)

        # Check for spoken four-digit century year combinations:
        # e.g., ['1000', 'ಒಂಬೈನೂರ', ...] -> 19XX, ['1000', 'ಒಂಬೈನೂರು'] -> 1900
        if (
            len(tokens) >= 2
            and tokens[0] in ("1000", "ಸಾವಿರ", "ಸಾವಿರದ", "ಒಂದು ಸಾವಿರ")
            and tokens[1] in ("ಒಂಬೈನೂರ", "ಒಂಬೈನೂರು")
        ):
            if len(tokens) == 2:
                return 1900
            rest = super().parse_number_tokens(tokens[2:])
            if isinstance(rest, int) and 0 <= rest <= 99:
                return 1900 + rest

        if len(tokens) >= 2 and tokens[0] in ("ಹತ್ತೊಂಬೈನೂರ", "ಹತ್ತೊಂಬೈನೂರು"):
            rest = super().parse_number_tokens(tokens[1:])
            if isinstance(rest, int) and 0 <= rest <= 99:
                return 1900 + rest

        if len(tokens) >= 2 and tokens[0] in ("2000", "ಎರಡು ಸಾವಿರ"):
            rest = super().parse_number_tokens(tokens[1:])
            if isinstance(rest, int) and 1 <= rest <= 99:
                return 2000 + rest

        # Standard integer parse
        return super().parse_number_tokens(tokens)

    def preprocess(self, text: str) -> str:
        """Preprocess Kannada text for range postpositions, years, durations, and phone digits.

        Handles:
            - Stray ASR artifacts on degrees ('ಡಿಗ್ರಿe' -> 'ಡಿಗ್ರಿ')
            - Spoken duration expressions with 'ಗಂಟೆ' ('ಒಂದೂವರೆ ಗಂಟೆ ಬೇಕು' -> '1.5 ಗಂಟೆ ಬೇಕು')
            - Spoken price expressions with fraction + scale ('ಬೆಲೆ ಎರಡೂವರೆ ಸಾವಿರ' -> 'ಬೆಲೆ 2.5 ಸಾವಿರ')
            - Spoken century years 1900-2099 with inflected suffixes:
              ('1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟರಲ್ಲಿ' -> '1998ರಲ್ಲಿ', 'ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟು' -> '1998')
            - Detaching Kannada ablative/range suffixes (-rinda, -dinda) from all numeric stems
            - Compound tens + single digit combinations
            - Contextual tens + clipped English five (e.g. '40 ಫೈ' -> '45')
            - Cleaning pause commas in phone numbers when preceded by phone context
            - Chained digit sequences with repeated 'ಟು'
        """
        if not text:
            return text

        # 0. Clean stray trailing 'e' attached specifically to 'ಡಿಗ್ರಿ'
        text = re.sub(r"(?<![\w\u0C80-\u0CFF])(ಡಿಗ್ರಿ)e\b", r"\1", text)
        text = re.sub(r"(?<![\w\u0C80-\u0CFF])(degrees?)e\b", r"\1", text)

        # 1. Spoken duration expressions with 'ಗಂಟೆ'
        # Distinguishes duration requests ("ನನಗೆ ಒಂದೂವರೆ ಗಂಟೆ ಬೇಕು" -> "ನನಗೆ 1.5 ಗಂಟೆ ಬೇಕು")
        # from clock times ("ಒಂದೂವರೆ ಗಂಟೆಗೆ" -> "1:30")
        dur_verbs = r"ಬೇಕು|ಸಾಕು|ತೆಗೆದುಕೊಳ್ಳುತ್ತದೆ|ತೆಗೆದುಕೊಳ್ಳುತ್ತೆ|ತಗೊ|ಹಿಡಿಯುತ್ತದೆ|ಹಿಡಿಯುತ್ತೆ|ಆಗಿದೆ"
        frac_words_sorted = sorted(KANNADA_FRACTION_BASES.keys(), key=len, reverse=True)
        frac_pat = "|".join(re.escape(w) for w in frac_words_sorted)

        def _repl_duration_frac(m: re.Match[str]) -> str:
            val = KANNADA_FRACTION_BASES[m.group(1)]
            val_str = str(int(val)) if val.is_integer() else str(val)
            return f"{val_str} ಗಂಟೆ {m.group(2)}"

        text = re.sub(
            rf"(?<![\w\u0C80-\u0CFF])({frac_pat})\s+ಗಂಟೆ\s+({dur_verbs})(?![\w\u0C80-\u0CFF])",
            _repl_duration_frac,
            text,
        )

        # 2. Spoken price expressions with fraction + scale ('ಬೆಲೆ ಎರಡೂವರೆ ಸಾವಿರ' -> 'ಬೆಲೆ 2.5 ಸಾವಿರ')
        scales_pat = r"ಸಾವಿರ|ಲಕ್ಷ|ಕೋಟಿ"

        def _repl_price_frac_scale(m: re.Match[str]) -> str:
            val = KANNADA_FRACTION_BASES[m.group(1)]
            val_str = str(int(val)) if val.is_integer() else str(val)
            return f"ಬೆಲೆ {val_str} {m.group(2)}"

        text = re.sub(
            rf"(?<![\w\u0C80-\u0CFF])ಬೆಲೆ\s+({frac_pat})\s+({scales_pat})(?![\w\u0C80-\u0CFF])",
            _repl_price_frac_scale,
            text,
        )

        # 3. Kannada Spoken Years (1900-2099)
        # 3a. 1000 ಒಂಬೈನೂರ <X> / ಒಂದು ಸಾವಿರ ಒಂಬೈನೂರ <X> / ಸಾವಿರದ ಒಂಬೈನೂರ <X>
        def _repl_1000_900(m: re.Match[str]) -> str:
            century_tok = m.group(1)
            rest = m.group(2)
            trail = m.group(3) or ""
            # Check if century_tok itself has suffix (e.g. ಒಂಬೈನೂರರಲ್ಲಿ)
            for s in ["ರಲ್ಲಿ", "ದಲ್ಲಿ", "ರ", "ಕ್ಕೆ", "ಗೆ"]:
                if century_tok.endswith(s):
                    if not rest:
                        return f"1900{s}{trail}"
            if rest:
                v, suf = self._parse_kannada_num_with_suffix(rest)
                if v is not None and 0 <= v <= 99:
                    return f"{1900 + v}{suf}{trail}"
                return f"1900 {rest}{trail}"
            return f"1900{trail}"

        pat_1000_900 = (
            r"(?<![\w\u0C80-\u0CFF])(?:1000|ಒಂದು\s+ಸಾವಿರದ|ಒಂದು\s+ಸಾವಿರ|ಸಾವಿರದ|ಸಾವಿರ)\s+"
            r"(ಒಂಬೈನೂರ(?:ರಲ್ಲಿ|ದಲ್ಲಿ|ರ|ಕ್ಕೆ|ಗೆ)?|ಒಂಬೈನೂರು)"
            r"(?:\s+([^\s,.]+))?([,.]|\s|$)"
        )
        text = re.sub(pat_1000_900, _repl_1000_900, text)

        # 3b. ಹತ್ತೊಂಬೈನೂರ <X> / ಹತ್ತೊಂಬೈನೂರು
        def _repl_1900(m: re.Match[str]) -> str:
            century_tok = m.group(1)
            rest = m.group(2)
            trail = m.group(3) or ""
            for s in ["ರಲ್ಲಿ", "ದಲ್ಲಿ", "ರ", "ಕ್ಕೆ", "ಗೆ"]:
                if century_tok.endswith(s):
                    if not rest:
                        return f"1900{s}{trail}"
            if rest:
                v, suf = self._parse_kannada_num_with_suffix(rest)
                if v is not None and 0 <= v <= 99:
                    return f"{1900 + v}{suf}{trail}"
                return f"1900 {rest}{trail}"
            return f"1900{trail}"

        pat_1900 = (
            r"(?<![\w\u0C80-\u0CFF])"
            r"(ಹತ್ತೊಂಬೈನೂರ(?:ರಲ್ಲಿ|ದಲ್ಲಿ|ರ|ಕ್ಕೆ|ಗೆ)?|ಹತ್ತೊಂಬೈನೂರು|"
            r"ಹತ್ತೊಂಭೈನೂರ(?:ರಲ್ಲಿ|ದಲ್ಲಿ|ರ|ಕ್ಕೆ|ಗೆ)?|ಹತ್ತೊಂಭೈನೂರು)"
            r"(?:\s+([^\s,.]+))?([,.]|\s|$)"
        )
        text = re.sub(pat_1900, _repl_1900, text)

        # 3c. 2000 <X> / ಎರಡು ಸಾವಿರ <X>
        def _repl_2000(m: re.Match[str]) -> str:
            century_tok = m.group(1)
            rest = m.group(2)
            trail = m.group(3) or ""
            for s in ["ರಲ್ಲಿ", "ದಲ್ಲಿ", "ಕ್ಕೆ", "ಗೆ"]:
                if century_tok.endswith(s):
                    if not rest:
                        return f"2000{s}{trail}"
            if century_tok.endswith("2000ರ") and not rest:
                return f"2000ರ{trail}"
            if rest:
                # Safeguard: do not convert currency amounts, units, or plain quantities
                if rest in {
                    "ರೂಪಾಯಿ",
                    "ರೂಪಾಯಿಗಳು",
                    "ರೂ",
                    "ಮೀಟರ್",
                    "ಮೀಟರು",
                    "ಕಿಲೋಮೀಟರ್",
                    "ಕೆಜಿ",
                    "ಲೀಟರ್",
                    "ಪುಸ್ತಕಗಳು",
                    "ಜನರು",
                    "ಮಂದಿ",
                }:
                    return f"{century_tok} {rest}{trail}"
                v, suf = self._parse_kannada_num_with_suffix(rest)
                if v is not None and 1 <= v <= 99:
                    return f"{2000 + v}{suf}{trail}"
            return f"{century_tok} {rest}{trail}" if rest else f"2000{trail}"

        pat_2000 = (
            r"(?<![\w\u0C80-\u0CFF])(2000|ಎರಡು\s+ಸಾವಿರದ|ಎರಡು\s+ಸಾವಿರ)(?:ರಲ್ಲಿ|ದಲ್ಲಿ|ರ|ಕ್ಕೆ|ಗೆ)?"
            r"(?:\s+([^\s,.]+))?([,.]|\s|$)"
        )
        text = re.sub(pat_2000, _repl_2000, text)

        # 4. Expand Kannada word numerals with range suffixes (-rinda, -dinda)
        # 4a. Static table check
        for stem, expanded in KANNADA_RANGE_STEMS.items():
            if stem in text:
                text = re.sub(rf"\b{re.escape(stem)}\b", expanded, text)

        # 4b. Dynamic range suffix detachment for all other Kannada numbers
        def _detach_range_suffix(match: re.Match[str]) -> str:
            w = match.group(1)
            if w.endswith("ರಿಂದ"):
                stem_base = w[:-4]
                cand = stem_base + "ು"
                if self.is_num_token(cand):
                    return f"{cand} ರಿಂದ"
                if self.is_num_token(stem_base):
                    return f"{stem_base} ರಿಂದ"
            elif w.endswith("ದಿಂದ"):
                stem_base = w[:-4]
                if self.is_num_token(stem_base):
                    return f"{stem_base} ರಿಂದ"
                cand = stem_base + "ು"
                if self.is_num_token(cand):
                    return f"{cand} ರಿಂದ"
            return w

        text = re.sub(
            r"\b([\u0C80-\u0CFF]+(?:ರಿಂದ|ದಿಂದ))\b",
            _detach_range_suffix,
            text,
        )

        # 4c. Expand digits with range suffixes (e.g. -rinda, -dinda)
        text = re.sub(r"(\d+)\s*(?:ರಿಂದ|ದಿಂದ)\b", r"\1 ರಿಂದ", text)

        # 5. Combine colloquial tens + digit
        tens_pattern = (
            r"\b(" + "|".join(KANNADA_COLLOQUIAL_TENS.keys()) + r")\s+([1-9])(?!\d)"
        )

        def _combine_tens_digit(match: re.Match[str]) -> str:
            t_val = KANNADA_COLLOQUIAL_TENS[match.group(1)]
            d_val = int(match.group(2))
            return str(t_val + d_val)

        text = re.sub(tens_pattern, _combine_tens_digit, text)

        # 6. Contextual tens + clipped English five (e.g. '40 ಫೈ' -> '45', 'ಫಾರ್ಟಿ ಫೈ' -> '45')
        tens_for_five = (
            r"[2-9]0|ಇಪ್ಪತ್|ಮೂವತ್|ನಲವತ್|ಐವತ್|ಅರವತ್|ಎಪ್ಪತ್|ಎಂಭತ್|ಎಂಬತ್|ತೊಂಬತ್|"
            r"ಟ್ವೆಂಟಿ|ಟ್ವಂಟಿ|ಥರ್ಟಿ|ತರ್ಟಿ|ಫಾರ್ಟಿ|ಫೋರ್ಟಿ|ಫಿಫ್ಟಿ|ಪಿಫ್ಟಿ|ಸಿಕ್ಸ್ಟಿ|ಸೆವೆಂಟಿ|ಏಟಿ|ಎಟಿ|ನೈಂಟಿ"
        )
        text = re.sub(
            rf"(?<!\w)({tens_for_five})\s+ಫೈ(?!\w)",
            r"\1 ಫೈವ್",
            text,
        )

        # 7. Clean pause-inserted commas and ಟು in phone digit sequences when phone context is present
        phone_context_match = re.search(
            r"(?:^|[^\w])(ಫೋನ್|ಮೊಬೈಲ್|ಸಂಖ್ಯೆ|phone|mobile)(?:$|[^\w])",
            text,
            re.IGNORECASE,
        )
        if phone_context_match:
            # Replace commas between digit groups following phone context
            prefix = text[: phone_context_match.start()]
            suffix = text[phone_context_match.start() :]
            # Replace multiple times to catch chained commas like '990, 21, 243'
            for _ in range(5):
                new_suffix = re.sub(r"(\d+),\s*(\d+)", r"\1 \2", suffix)
                if new_suffix == suffix:
                    break
                suffix = new_suffix
            # Clean phonetic English 'two' in phone context
            suffix = re.sub(r"(?<=\d)\s+ಟು(?!\w)", " 2", suffix)
            suffix = re.sub(r"(?<!\w)ಟು\s+(?=\d)", "2 ", suffix)
            text = prefix + suffix

        # 8. Chained digit sequence with repeated 'ಟು' (e.g. '9 ಟು 1 ಟು 436 ಟು')
        if re.search(r"\d\s+ಟು\s+\d", text) and text.count("ಟು") >= 2:
            text = re.sub(r"(?<=\d)\s+ಟು(?!\w)", " 2", text)
            text = re.sub(r"(?<!\w)ಟು\s+(?=\d)", "2 ", text)

        return text

    def postprocess(self, text: str) -> str:
        """Postprocess Kannada text for canonical units, temperatures, and spacing.

        Handles:
            - Canonical unit abbreviations:
              '1 kilometer' / '1 km'
              '500 ಗ್ರಾಂ' / '500 g'
              '1 ಲೀಟರ್' / '1 L', '2 ಲೀಟರ್' / '2 L'
              '10 ಕೆಎಂ' / '10 km'
              '2 ಕಿಲೋಗ್ರಾಂ' / '2 kg'
              '5 ಮೀಟರ್' / '5 m'
              '10 ಸೆಂಟಿಮೀಟರ್' / '10 cm'
            - Cleaning stray characters on temperature units ('-5 ಡಿಗ್ರಿe' -> '-5 ಡಿಗ್ರಿ').
        """
        if not text:
            return text

        # 1. Canonical unit abbreviations for kilometers, kilograms, grams, meters, centimeters, liters
        # Kilometers: includes mixed-script kಿlometer, Kannada ಕೆಎಂ, ಕಿಲೋಮೀಟರ್
        text = re.sub(
            r"((?<![\w/])-?\d+(?:\.\d+)?)\s*(?:k[\u0cbf\u0cc6i]lometers?|kilometers?|kilometres?|ಕಿಲೋಮೀಟರ್|ಕಿಲೋಮೀಟರು|ಕಿಲೋಮೀಟರ್ಗಳು|ಕಿಮೀ|ಕೆಎಂ)(?![A-Za-z\u0C80-\u0CFF])",
            r"\1 km",
            text,
            flags=re.IGNORECASE,
        )
        # Kilograms
        text = re.sub(
            r"((?<![\w/])-?\d+(?:\.\d+)?)\s*(?:kilograms?|ಕಿಲೋಗ್ರಾಮ್|ಕಿಲೋಗ್ರಾಂ|ಕಿಲೋಗ್ರಾಂಗಳು|ಕೆಜಿ)(?![A-Za-z\u0C80-\u0CFF])",
            r"\1 kg",
            text,
            flags=re.IGNORECASE,
        )
        # Grams: 500 ಗ್ರಾಂ -> 500 g, 250 gram -> 250 g
        text = re.sub(
            r"((?<![\w/])-?\d+(?:\.\d+)?)\s*(?:grams?|gm|gms|ಗ್ರಾಂ|ಗ್ರಾಮ್|ಗ್ರಾಂಗಳು)(?![A-Za-z\u0C80-\u0CFF])",
            r"\1 g",
            text,
            flags=re.IGNORECASE,
        )
        # Liters:
        # English: 1 liter -> 1 L, 2.5 liters -> 2.5 L
        text = re.sub(
            r"((?<![\w/])-?\d+(?:\.\d+)?)\s*(?:liters?|litres?)(?![A-Za-z\u0C80-\u0CFF])",
            r"\1 L",
            text,
            flags=re.IGNORECASE,
        )
        # Kannada integer liters: 1 ಲೀಟರ್ -> 1 L, 2 ಲೀಟರ್ -> 2 L (preserving 2.5 ಲೀಟರ್ from fraction)
        text = re.sub(
            r"((?<![\w/.])-?\d+)\s*(?:ಲೀಟರ್|ಲೀಟರು|ಲೀಟರ್ಸ್|ಲೀಟರ್ಗಳು)(?![A-Za-z\u0C80-\u0CFF])",
            r"\1 L",
            text,
            flags=re.IGNORECASE,
        )
        # Meters
        text = re.sub(
            r"((?<![\w/])-?\d+(?:\.\d+)?)\s*(?:meters?|metres?|ಮೀಟರ್|ಮೀಟರು|ಮೀಟರ್ಗಳು)(?![A-Za-z\u0C80-\u0CFF])",
            r"\1 m",
            text,
            flags=re.IGNORECASE,
        )
        # Centimeters
        text = re.sub(
            r"((?<![\w/])-?\d+(?:\.\d+)?)\s*(?:centimeters?|centimetres?|ಸೆಂಟಿಮೀಟರ್|ಸೆಂಟಿಮೀಟರು|ಸೆಂಟಿಮೀಟರ್ಗಳು|ಸೆಂಮೀ)(?![A-Za-z\u0C80-\u0CFF])",
            r"\1 cm",
            text,
            flags=re.IGNORECASE,
        )

        # 2. Clean stray ASR character on temperature units
        text = re.sub(r"(\b-?\d+(?:\.\d+)?\s*ಡಿಗ್ರಿ)e\b", r"\1", text)
        text = re.sub(r"(\b-?\d+(?:\.\d+)?\s*degrees?)e\b", r"\1", text)

        return text
