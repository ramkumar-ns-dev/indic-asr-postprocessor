"""Hindi language plugin implementation for Indic ITN."""

import re
from typing import Any

from indic_itn.languages.base import BaseLanguage

HINDI_FRACTION_BASES: dict[str, float] = {
    "डेढ़": 1.5,
    "डेढ़": 1.5,
    "डेढ": 1.5,
    "ढाई": 2.5,
    "सवा": 1.25,
}

HINDI_FRACTION_MODIFIERS: dict[str, float] = {
    "साढ़े": 0.5,
    "साढ़े": 0.5,
    "साडे": 0.5,
    "पौने": -0.25,
    "सवा": 0.25,
}

HINDI_SCALES: dict[str, int] = {
    "सौ": 100,
    "सैकड़ा": 100,
    "सैकड़ा": 100,
    "hundred": 100,
    "hundreds": 100,
    "हजार": 1000,
    "हज़ार": 1000,
    "thousand": 1000,
    "thousands": 1000,
    "लाख": 100000,
    "lakh": 100000,
    "lacs": 100000,
    "lac": 100000,
    "million": 1000000,
    "करोड़": 10000000,
    "करोड": 10000000,
    "करौड़": 10000000,
    "crore": 10000000,
    "crores": 10000000,
    "billion": 1000000000,
}

DEV_WORD_CHAR = r"[\u0900-\u0963\u0966-\u097F\w]"

HINDI_INDEF_PRONOUNS = r"(?:मैं|मै|वह|यह|तू|तुम|आप)"
HINDI_INDEF_NOUNS = (
    r"(?:लड़की|लड़का|महिला|पुरुष|औरत|आदमी|छात्रा|छात्र|"
    r"शिक्षिका|शिक्षक|अध्यापिका|अध्यापक|बच्चा|बच्ची|इंसान|व्यक्ति|डॉक्टर)"
)
HINDI_INDEF_COPULA = r"(?:हूँ|हूं|है|हैं|हो|था|थी|थे|थीं)"

HINDI_INDEF_PREPROCESS_PAT = re.compile(
    rf"(?<!{DEV_WORD_CHAR})({HINDI_INDEF_PRONOUNS}(?:\s+(?:भी|तो))?)\s+(?:[1१]|एक)\s+({HINDI_INDEF_NOUNS})\s+(?:(नहीं)\s+)?({HINDI_INDEF_COPULA})(?!{DEV_WORD_CHAR})"
)

HINDI_INDEF_POSTPROCESS_PAT = re.compile(
    rf"(?<!{DEV_WORD_CHAR})({HINDI_INDEF_PRONOUNS}(?:\s+(?:भी|तो))?)\s+(?:[1१])\s+({HINDI_INDEF_NOUNS})\s+(?:(नहीं)\s+)?({HINDI_INDEF_COPULA})(?!{DEV_WORD_CHAR})"
)


class HindiLanguage(BaseLanguage):
    """Hindi language plugin for Devanagari script and spoken Hindi."""

    def __init__(self) -> None:
        """Initialize Hindi language plugin."""
        super().__init__(lang_code="hi")

    def preprocess(self, text: str) -> str:
        """Preprocess Hindi text before entity detection and tokenization.

        Protects Hindi indefinite article 'एक' / '1' preceding feminine or masculine
        singular nouns in copular identification contexts (e.g. 'मैं 1 लड़की हूँ' or
        'मैं एक लड़की हूँ') using a sentinel token so that it is not converted into
        an isolated numeral, which would cause downstream English translation to emit
        redundant numeric articles ('a 1 girl').
        """
        if not text:
            return text

        def _repl_indef_article(m: re.Match[str]) -> str:
            pronoun = m.group(1)
            noun = m.group(2)
            negation = f" {m.group(3)}" if m.group(3) else ""
            copula = m.group(4)
            return f"{pronoun} __HINDI_INDEF_ARTICLE__ {noun}{negation} {copula}"

        return HINDI_INDEF_PREPROCESS_PAT.sub(_repl_indef_article, text)

    def postprocess(self, text: str) -> str:
        """Postprocess Hindi text after entity normalization.

        Restores the protected Hindi indefinite article placeholder '__HINDI_INDEF_ARTICLE__'
        to 'एक', and corrects any lingering '1' in copular indefinite article constructions
        to 'एक'. This ensures 'मैं 1 लड़की हूँ।' produces 'मैं एक लड़की हूँ।', which
        translates cleanly to 'I am a girl.' in English without 'a 1 girl'.
        """
        if not text:
            return text

        # 1. Restore protected indefinite article placeholder
        text = text.replace("__HINDI_INDEF_ARTICLE__", "एक")

        # 2. Defensive check for any lingering numeric '1' in copular indefinite article context
        def _repl_lingering_indef(m: re.Match[str]) -> str:
            pronoun = m.group(1)
            noun = m.group(2)
            negation = f" {m.group(3)}" if m.group(3) else ""
            copula = m.group(4)
            return f"{pronoun} एक {noun}{negation} {copula}"

        text = HINDI_INDEF_POSTPROCESS_PAT.sub(_repl_lingering_indef, text)

        return text

    def is_fractional_token(self, token: str) -> bool:
        """Check if a token represents a Hindi fractional word or modifier."""
        tok = token.strip().lower()
        return (
            tok in HINDI_FRACTION_BASES
            or tok in HINDI_FRACTION_MODIFIERS
            or token in HINDI_FRACTION_BASES
            or token in HINDI_FRACTION_MODIFIERS
        )

    def is_num_token(self, token: str) -> bool:
        """Check if a token represents any Hindi numeric or fractional token."""
        tok = token.strip()
        if tok in {
            "सेकंड",
            "सेकण्ड",
            "घंटे",
            "घण्टे",
            "घंटा",
            "घण्टा",
            "घंटों",
            "घण्टों",
            "मिनट",
        }:
            return False
        if tok.isdigit():
            return True
        if tok.startswith(("-", "−")) and len(tok) > 1:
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
        """Parse a sequence of tokens representing a Hindi fractional expression.

        Examples:
            ['डेढ़'] -> 1.5
            ['सवा'] -> 1.25
            ['ढाई'] -> 2.5
            ['डेढ़', 'सौ'] -> 150
            ['सवा', 'सौ'] -> 125
            ['ढाई', 'सौ'] -> 250
            ['साढ़े', 'पाँच'] -> 5.5
            ['साढ़े', 'पाँच', 'सौ'] -> 550
            ['डेढ़', 'हजार'] -> 1500
            ['सवा', 'हजार'] -> 1250
            ['ढाई', 'हजार'] -> 2500
            ['डेढ़', 'लाख'] -> 150000
            ['सवा', 'लाख'] -> 125000
            ['ढाई', 'लाख'] -> 250000
            ['पौने', 'पाँच', 'सौ'] -> 475
            ['पौने', 'सौ'] -> 75
        """
        if not tokens:
            return None

        n = len(tokens)
        first_tok = tokens[0].strip()

        # Check if the sequence contains any fractional token
        has_frac = any(self.is_fractional_token(t) for t in tokens)
        if not has_frac:
            return None

        # 1. Standalone single fractional token: e.g. ['डेढ़'], ['ढाई'], ['सवा']
        if n == 1:
            if first_tok in HINDI_FRACTION_BASES:
                return HINDI_FRACTION_BASES[first_tok]
            if first_tok in HINDI_FRACTION_MODIFIERS:
                mod_val = HINDI_FRACTION_MODIFIERS[first_tok]
                if mod_val > 0:
                    # 'सवा' as standalone = 1.25
                    return 1.0 + mod_val if first_tok == "सवा" else mod_val
                return None

        # 2. Fixed fraction + Scale: e.g. ['डेढ़', 'सौ'], ['ढाई', 'हजार'], ['सवा', 'लाख']
        if first_tok in HINDI_FRACTION_BASES:
            base_frac = HINDI_FRACTION_BASES[first_tok]
            # Check remaining tokens for scales
            rest_tokens = tokens[1:]
            if all(t in HINDI_SCALES or t.lower() in HINDI_SCALES for t in rest_tokens):
                scale_multiplier = 1
                for t in rest_tokens:
                    tok_scale = HINDI_SCALES.get(t) or HINDI_SCALES.get(t.lower()) or 1
                    scale_multiplier *= tok_scale
                res = base_frac * scale_multiplier
                return int(res) if res.is_integer() else res

        # 3. Modifier + Scale (e.g. ['पौने', 'सौ'] -> 75, ['पौने', 'हजार'] -> 750)
        if first_tok in ("पौने",) and n >= 2:
            if all(t in HINDI_SCALES or t.lower() in HINDI_SCALES for t in tokens[1:]):
                scale_multiplier = 1
                for t in tokens[1:]:
                    tok_scale = HINDI_SCALES.get(t) or HINDI_SCALES.get(t.lower()) or 1
                    scale_multiplier *= tok_scale
                res = 0.75 * scale_multiplier
                return int(res) if res.is_integer() else res

        # 4. Modifier + Number (e.g. ['साढ़े', 'पाँच'], ['सवा', 'दो'], ['पौने', 'पाँच'])
        #    Optionally followed by scale (e.g. ['साढ़े', 'पाँच', 'सौ'])
        if first_tok in HINDI_FRACTION_MODIFIERS:
            mod_val = HINDI_FRACTION_MODIFIERS[first_tok]
            # Find the number token following modifier
            # Find boundary where scale starts
            num_tokens: list[str] = []
            scale_tokens: list[str] = []
            seen_scale = False

            for t in tokens[1:]:
                if (t in HINDI_SCALES or t.lower() in HINDI_SCALES) and not seen_scale:
                    seen_scale = True
                    scale_tokens.append(t)
                elif seen_scale:
                    scale_tokens.append(t)
                else:
                    num_tokens.append(t)

            if num_tokens:
                base_num_int = super().parse_number_tokens(num_tokens)
                if base_num_int > 0:
                    if first_tok == "पौने":
                        # 'पौने पाँच' = 4.75 (i.e. (5 - 1) + 0.75 = 4.75)
                        combined_val = (base_num_int - 1) + 0.75
                    elif first_tok == "सवा":
                        # 'सवा दो' = 2.25, 'सवा एक' = 1.25
                        combined_val = float(base_num_int) + 0.25
                    else:
                        # 'साढ़े पाँच' = 5.5
                        combined_val = float(base_num_int) + mod_val

                    if scale_tokens:
                        scale_mult = 1
                        for st in scale_tokens:
                            sc = (
                                HINDI_SCALES.get(st)
                                or HINDI_SCALES.get(st.lower())
                                or 1
                            )
                            scale_mult *= sc
                        res = combined_val * scale_mult
                        return int(res) if res.is_integer() else res

                    return (
                        int(combined_val) if combined_val.is_integer() else combined_val
                    )

        return None

    def parse_number_tokens(self, tokens: list[str]) -> Any:
        """Parse a list of spoken number/fraction tokens into an int or float."""
        if not tokens:
            return 0

        # First check if this is a Hindi fractional expression
        frac_res = self.parse_fractional_expression(tokens)
        if frac_res is not None:
            return frac_res

        # Standard integer parse
        return super().parse_number_tokens(tokens)

    def is_reduplicated_number(self, token1: str, token2: str) -> bool:
        """Check if two tokens represent the same spoken Hindi number word.

        Examples:
            ('एक', 'एक') -> True
            ('दो', 'दो') -> True
            ('तीन', 'तीन') -> True
            ('चार', 'चार') -> True
            ('पाँच', 'पांच') -> True
            ('एक', 'दो') -> False (range)
            ('1', '1') -> False (ASCII digits)
        """
        t1 = re.sub(r"[\u200b\u200c\u200d\u200e\u200f\ufeff\u00ad]", "", token1).strip()
        t2 = re.sub(r"[\u200b\u200c\u200d\u200e\u200f\ufeff\u00ad]", "", token2).strip()
        if not t1 or not t2:
            return False
        # Digits (e.g. '1', '2') are not spoken Hindi number words
        if t1.isdigit() or t2.isdigit():
            return False
        if not self.is_num_token(t1) or not self.is_num_token(t2):
            return False
        if t1 == t2 or t1.lower() == t2.lower():
            return True
        v1 = self.parse_word_to_int(t1)
        v2 = self.parse_word_to_int(t2)
        return v1 is not None and v1 == v2

    def is_reduplicated_expression(self, text: str) -> bool:
        """Check if a hyphenated text string represents a reduplicated Hindi number expression.

        Examples:
            'एक-एक' -> True
            'दो-दो' -> True
            'तीन-तीन' -> True
            'चार-चार' -> True
            'एक-दो' -> False
            '1-1' -> False
        """
        parts = re.split(r"[-–—−]", text)
        if len(parts) < 2 or not all(bool(p.strip()) for p in parts):
            return False
        first = parts[0].strip()
        return all(self.is_reduplicated_number(first, p.strip()) for p in parts[1:])
