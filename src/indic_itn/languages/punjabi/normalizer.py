"""Punjabi language plugin implementation for Indic ITN."""

import re
from typing import Any

from indic_itn.languages.base import BaseLanguage

PUNJABI_FRACTION_BASES: dict[str, float] = {
    "ਅੱਧਾ": 0.5,
    "ਅੱਧੀ": 0.5,
    "ਅੱਧੇ": 0.5,
    "ਅਧਾ": 0.5,
    "ਅਧੀ": 0.5,
    "ਪੌਣਾ": 0.75,
    "ਪੌਣੀ": 0.75,
    "ਪੌਣੇ": 0.75,
    "ਡੇਢ": 1.5,
    "ਡੇਢ਼": 1.5,
    "ਡੇਢਾ": 1.5,
    "ਡੇਢੀ": 1.5,
    "ਢਾਈ": 2.5,
    "ਸਵਾ": 1.25,
    "ਪਾਵ": 0.25,
}

PUNJABI_FRACTION_MODIFIERS: dict[str, float] = {
    "ਸਾਢੇ": 0.5,
    "ਸਵਾ": 0.25,
    "ਪੌਣੇ": -0.25,
}

PUNJABI_SCALES: dict[str, int] = {
    "ਸੌ": 100,
    "ਸੋ": 100,
    "hundred": 100,
    "hundreds": 100,
    "ਹਜ਼ਾਰ": 1000,
    "ਹਜਾਰ": 1000,
    "thousand": 1000,
    "thousands": 1000,
    "ਲੱਖ": 100000,
    "ਲਖ": 100000,
    "lakh": 100000,
    "lakhs": 100000,
    "lac": 100000,
    "lacs": 100000,
    "ਮਿਲੀਅਨ": 1000000,
    "million": 1000000,
    "millions": 1000000,
    "ਕਰੋੜ": 10000000,
    "ਕ੍ਰੋੜ": 10000000,
    "crore": 10000000,
    "crores": 10000000,
    "ਅਰਬ": 1000000000,
    "billion": 1000000000,
    "billions": 1000000000,
}

PUNJABI_INFLECTED_STEMS: dict[str, str] = {
    "ਇੱਕਾਂ": "1",
    "ਦੋਹਾਂ": "2",
    "ਤਿੰਨਾਂ": "3",
    "ਚੌਹਾਂ": "4",
    "ਪੰਜਾਂ": "5",
    "ਛੇਹਾਂ": "6",
    "ਸੱਤਾਂ": "7",
    "ਅੱਠਾਂ": "8",
    "ਨੌਵਾਂ": "9",
    "ਦਸਾਂ": "10",
    "ਵੀਹਾਂ": "20",
    "ਤੀਹਾਂ": "30",
    "ਚਾਲੀਆਂ": "40",
    "ਪੰਜਾਹਾਂ": "50",
    "ਸੱਠਾਂ": "60",
    "ਸੱਤਰਾਂ": "70",
    "ਅੱਸੀਆਂ": "80",
    "ਨੱਬਿਆਂ": "90",
    "ਸੌਆਂ": "100",
    "ਹਜ਼ਾਰਾਂ": "1000",
    "ਲੱਖਾਂ": "100000",
    "ਕਰੋੜਾਂ": "10000000",
}

GUR_WORD_CHAR = r"[\u0A00-\u0A7F\w]"

PUNJABI_INDEF_PRONOUNS = r"(?:ਮੈਂ|ਮੈ|ਉਹ|ਇਹ|ਤੂੰ|ਤੁਸੀਂ|ਅਸੀਂ|ਆਪ)"
PUNJABI_INDEF_NOUNS = (
    r"(?:ਕੁੜੀ|ਮੁੰਡਾ|ਔਰਤ|ਆਦਮੀ|ਅਧਿਆਪਕ|ਅਧਿਆਪਕਾ|ਵਿਦਿਆਰਥੀ|ਡਾਕਟਰ|ਬੱਚਾ|ਬੱਚੀ|ਇਨਸਾਨ|ਸ਼ਖ਼ਸ|ਸਖ਼ਸ਼)"
)
PUNJABI_INDEF_COPULA = r"(?:ਹਾਂ|ਹੈ|ਹਨ|ਸੀ|ਸੀਗੇ|ਸੀਗੀ|ਸੀਗੀਆਂ|ਹੋ)"

PUNJABI_INDEF_PREPROCESS_PAT = re.compile(
    rf"(?<!{GUR_WORD_CHAR})({PUNJABI_INDEF_PRONOUNS}(?:\s+(?:ਵੀ|ਤਾਂ))?)\s+(?:[1੧]|ਇੱਕ|ਇਕ)\s+({PUNJABI_INDEF_NOUNS})\s+(?:(ਨਹੀਂ)\s+)?({PUNJABI_INDEF_COPULA})(?!{GUR_WORD_CHAR})"
)

PUNJABI_INDEF_POSTPROCESS_PAT = re.compile(
    rf"(?<!{GUR_WORD_CHAR})({PUNJABI_INDEF_PRONOUNS}(?:\s+(?:ਵੀ|ਤਾਂ))?)\s+(?:[1੧])\s+({PUNJABI_INDEF_NOUNS})\s+(?:(ਨਹੀਂ)\s+)?({PUNJABI_INDEF_COPULA})(?!{GUR_WORD_CHAR})"
)


class PunjabiLanguage(BaseLanguage):
    """Punjabi language plugin for Gurmukhi script and spoken Punjabi."""

    def __init__(self) -> None:
        """Initialize Punjabi language plugin."""
        super().__init__(lang_code="pa")

    def is_fractional_token(self, token: str) -> bool:
        """Check if a token represents a Punjabi fractional word or modifier."""
        tok = token.strip().lower()
        return (
            tok in PUNJABI_FRACTION_BASES
            or tok in PUNJABI_FRACTION_MODIFIERS
            or token in PUNJABI_FRACTION_BASES
            or token in PUNJABI_FRACTION_MODIFIERS
        )

    def is_num_token(self, token: str) -> bool:
        """Check if a token represents any Punjabi numeric or fractional token."""
        tok = token.strip()
        if tok in {
            "ਸਕਿੰਟ",
            "ਸਕਿੰਟਾਂ",
            "ਮਿੰਟ",
            "ਮਿੰਟਾਂ",
            "ਘੰਟਾ",
            "ਘੰਟੇ",
            "ਘੰਟਿਆਂ",
        }:
            return False
        if tok.isdigit():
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
        """Parse a sequence of tokens representing a Punjabi fractional expression.

        Examples:
            ['ਡੇਢ'] -> 1.5
            ['ਢਾਈ'] -> 2.5
            ['ਸਵਾ'] -> 1.25
            ['ਅੱਧਾ'] -> 0.5
            ['ਪੌਣਾ'] -> 0.75
            ['ਡੇਢ', 'ਸੌ'] -> 150
            ['ਢਾਈ', 'ਸੌ'] -> 250
            ['ਸਾਢੇ', 'ਤਿੰਨ'] -> 3.5
            ['ਸਾਢੇ', 'ਪੰਜ', 'ਸੌ'] -> 550
            ['ਡੇਢ', 'ਹਜ਼ਾਰ'] -> 1500
            ['ਢਾਈ', 'ਹਜ਼ਾਰ'] -> 2500
            ['ਡੇਢ', 'ਲੱਖ'] -> 150000
            ['ਢਾਈ', 'ਕਰੋੜ'] -> 25000000
            ['ਪੌਣੇ', 'ਤਿੰਨ'] -> 2.75
            ['ਸਵਾ', 'ਦੋ'] -> 2.25
        """
        if not tokens:
            return None

        n = len(tokens)
        first_tok = tokens[0].strip()

        has_frac = any(self.is_fractional_token(t) for t in tokens)
        if not has_frac:
            return None

        # 1. Standalone single-token fraction
        if n == 1:
            if first_tok in PUNJABI_FRACTION_BASES:
                return PUNJABI_FRACTION_BASES[first_tok]
            if first_tok in PUNJABI_FRACTION_MODIFIERS:
                val = PUNJABI_FRACTION_MODIFIERS[first_tok]
                return 1.0 + val if val > 0 else (1.0 + val if val < 0 else val)
            return None

        # 2. Scaled standalone fraction: e.g. ['ਡੇਢ', 'ਸੌ'] -> 150, ['ਢਾਈ', 'ਹਜ਼ਾਰ'] -> 2500
        if n == 2:
            scale_word = tokens[1].strip()
            scale_val = PUNJABI_SCALES.get(
                scale_word, PUNJABI_SCALES.get(scale_word.lower())
            )
            if scale_val is not None:
                if first_tok in PUNJABI_FRACTION_BASES:
                    base_val = PUNJABI_FRACTION_BASES[first_tok]
                    res = base_val * scale_val
                    return int(res) if res.is_integer() else res
                if first_tok in PUNJABI_FRACTION_MODIFIERS:
                    mod_val = PUNJABI_FRACTION_MODIFIERS[first_tok]
                    if mod_val < 0:
                        res = (1.0 + mod_val) * scale_val
                        return int(res) if res.is_integer() else res
                    res = (1.0 + mod_val) * scale_val
                    return int(res) if res.is_integer() else res

        # 3. Modifier + integer: e.g. ['ਸਾਢੇ', 'ਤਿੰਨ'] -> 3.5, ['ਸਵਾ', 'ਦੋ'] -> 2.25, ['ਪੌਣੇ', 'ਤਿੰਨ'] -> 2.75
        if n == 2 and first_tok in PUNJABI_FRACTION_MODIFIERS:
            mod_val = PUNJABI_FRACTION_MODIFIERS[first_tok]
            int_tok = tokens[1].strip()
            int_val = self.parse_word_to_int(int_tok)
            if int_val is not None:
                return float(int_val + mod_val)

        # 4. Modifier + integer + scale: e.g. ['ਸਾਢੇ', 'ਪੰਜ', 'ਸੌ'] -> 550, ['ਸਾਢੇ', 'ਤਿੰਨ', 'ਹਜ਼ਾਰ'] -> 3500
        if n == 3 and first_tok in PUNJABI_FRACTION_MODIFIERS:
            mod_val = PUNJABI_FRACTION_MODIFIERS[first_tok]
            int_tok = tokens[1].strip()
            scale_word = tokens[2].strip()
            int_val = self.parse_word_to_int(int_tok)
            scale_val = PUNJABI_SCALES.get(
                scale_word, PUNJABI_SCALES.get(scale_word.lower())
            )
            if int_val is not None and scale_val is not None:
                total_units = int_val + mod_val
                res = total_units * scale_val
                return int(res) if res.is_integer() else res

        # 5. Fraction base + modifier + integer: e.g. ['ਤਿੰਨ', 'ਅਤੇ', 'ਅੱਧਾ']
        if n == 3 and tokens[1].strip() in ("ਅਤੇ", "ਤੇ", "and"):
            v1 = self.parse_word_to_int(tokens[0])
            if v1 is not None and tokens[2].strip() in PUNJABI_FRACTION_BASES:
                return float(v1 + PUNJABI_FRACTION_BASES[tokens[2].strip()])

        return None

    def parse_spoken_year(self, tokens: list[str]) -> int | None:
        """Parse colloquial spoken years into four-digit years (1900-2099).

        Handles:
            - 1000 + 900 ASR century forms: ['1000', 'ਨੌਂ', 'ਸੌ', 'ਸੰਤਾਲੀ'] -> 1947
            - Century + 2-digit: ['ਉੱਨੀ', 'ਸੌ', 'ਸੰਤਾਲੀ'] -> 1947
            - 2000 + decade/unit: ['2000', 'ਚੌਵੀ'] -> 2024, ['ਦੋ', 'ਹਜ਼ਾਰ', 'ਚਾਰ'] -> 2004
            - Spoken English years: ['ਨਾਇਨਟੀਨ', 'ਫ਼ੋਰਟੀ', 'ਸੈਵਨ'] -> 1947
        """
        clean = [t for t in tokens if t.lower() not in {"and", "ਐਂਡ", "ਅਤੇ", "ਤੇ"}]
        if not clean:
            return None

        # 1. 1000 + 900 patterns: e.g. ['1000', 'ਨੌਂ', 'ਸੌ', 'ਸੰਤਾਲੀ'] -> 1947
        if len(clean) >= 2:
            if clean[0] in ("1000", "੧੦੦੦", "ਇੱਕ ਹਜ਼ਾਰ", "ਹਜ਼ਾਰ"):
                if (
                    len(clean) >= 3
                    and clean[1] in ("ਨੌਂ", "ਨੌ", "੯", "9")
                    and clean[2] in ("ਸੌ", "ਸੋ")
                ):
                    if len(clean) == 3:
                        return 1900
                    rest = super().parse_number_tokens(clean[3:])
                    if isinstance(rest, int) and 0 <= rest <= 99:
                        return 1900 + rest
                elif clean[1] in ("900", "੯੦੦", "ਨੌਂ ਸੌ", "ਨੌ ਸੌ"):
                    if len(clean) == 2:
                        return 1900
                    rest = super().parse_number_tokens(clean[2:])
                    if isinstance(rest, int) and 0 <= rest <= 99:
                        return 1900 + rest

        # 2. Spoken 1900s: e.g. ['ਉੱਨੀ', 'ਸੌ', 'ਸੰਤਾਲੀ'] -> 1947
        if (
            len(clean) >= 2
            and clean[0] in ("ਉੱਨੀ", "ਉਨੀ", "19", "੧੯", "ਨਾਇਨਟੀਨ", "nineteen")
            and clean[1] in ("ਸੌ", "ਸੋ", "100", "੧੦੦", "ਹੰਡ੍ਰੇਡ", "hundred")
        ):
            if len(clean) == 2:
                return 1900
            rest = super().parse_number_tokens(clean[2:])
            if isinstance(rest, int) and 0 <= rest <= 99:
                return 1900 + rest

        # 3. Spoken 2000s: e.g. ['ਦੋ', 'ਹਜ਼ਾਰ', 'ਚੌਵੀ'] -> 2024, ['ਦੋ', 'ਹਜ਼ਾਰ', 'ਚਾਰ'] -> 2004
        if len(clean) >= 2:
            if clean[0] in ("2000", "੨੦੦੦", "ਟੂ ਥਾਉਜੈਂਡ"):
                rest = super().parse_number_tokens(clean[1:])
                if isinstance(rest, int) and 1 <= rest <= 99:
                    return 2000 + rest
            if (
                len(clean) >= 3
                and clean[0] in ("ਦੋ", "੨", "2", "ਟੂ", "two")
                and clean[1] in ("ਹਜ਼ਾਰ", "ਹਜਾਰ", "ਥਾਉਜੈਂਡ", "thousand")
            ):
                rest = super().parse_number_tokens(clean[2:])
                if isinstance(rest, int) and 1 <= rest <= 99:
                    return 2000 + rest

        # 4. Spoken English century pairs
        if len(clean) >= 2:
            c_val = self.parse_word_to_int(clean[0])
            if c_val in (19, 20):
                if len(clean) == 3 and clean[1] in (
                    "zero",
                    "ਜ਼ੀਰੋ",
                    "ਸਿਫ਼ਰ",
                    "oh",
                    "0",
                    "੦",
                ):
                    d_val = self.parse_word_to_int(clean[2])
                    if d_val is not None and 0 <= d_val <= 9:
                        return c_val * 100 + d_val
                elif len(clean) == 2:
                    d_val = self.parse_word_to_int(clean[1])
                    if d_val is not None and 0 <= d_val <= 99:
                        return c_val * 100 + d_val

        return None

    def parse_number_tokens(self, tokens: list[str]) -> Any:
        """Parse numeric tokens with support for Punjabi fractions and spoken years."""
        if not tokens:
            return None

        # 1. Try fractional expression
        frac = self.parse_fractional_expression(tokens)
        if frac is not None:
            return frac

        # 2. Try spoken year
        year = self.parse_spoken_year(tokens)
        if year is not None:
            return year

        # 3. Standard parsing
        return super().parse_number_tokens(tokens)

    def is_reduplicated_number(self, token1: str, token2: str) -> bool:
        """Check if two tokens represent the same spoken Punjabi number word.

        Examples:
            ('ਇੱਕ', 'ਇੱਕ') -> True
            ('ਦੋ', 'ਦੋ') -> True
            ('ਤਿੰਨ', 'ਤਿੰਨ') -> True
            ('ਇੱਕ', 'ਦੋ') -> False
            ('1', '1') -> False
        """
        t1 = re.sub(r"[\u200b\u200c\u200d\u200e\u200f\ufeff\u00ad]", "", token1).strip()
        t2 = re.sub(r"[\u200b\u200c\u200d\u200e\u200f\ufeff\u00ad]", "", token2).strip()
        if not t1 or not t2:
            return False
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
        """Check if a hyphenated text string represents a reduplicated Punjabi number.

        Examples:
            'ਇੱਕ-ਇੱਕ' -> True
            'ਦੋ-ਦੋ' -> True
            'ਤਿੰਨ-ਤਿੰਨ' -> True
            'ਇੱਕ-ਦੋ' -> False
            '1-1' -> False
        """
        parts = re.split(r"[-–—−]", text)
        if len(parts) < 2 or not all(bool(p.strip()) for p in parts):
            return False
        first = parts[0].strip()
        return all(self.is_reduplicated_number(first, p.strip()) for p in parts[1:])

    def preprocess(self, text: str) -> str:
        """Preprocess Punjabi text before entity detection and tokenization."""
        if not text:
            return text

        # 1. Protect common idiomatic expressions containing number words
        text = text.replace("ਇੱਕ ਨਾ ਇੱਕ ਦਿਨ", "__PUNJABI_IDIOM_IKK_NA_IKK_DIN__")
        text = text.replace("ਇੱਕ ਦੂਜੇ", "__PUNJABI_IDIOM_IKK_DUJE__")
        text = text.replace("ਇੱਕੋ ਜਿਹੇ", "__PUNJABI_IDIOM_IKKO_JIHE__")

        # 2. Protect indefinite article 'ਇੱਕ' / '1' in copular predicate sentences
        def _repl_indef_article(m: re.Match[str]) -> str:
            pronoun = m.group(1)
            noun = m.group(2)
            negation = f" {m.group(3)}" if m.group(3) else ""
            copula = m.group(4)
            return f"{pronoun} __PUNJABI_INDEF_ARTICLE__ {noun}{negation} {copula}"

        text = PUNJABI_INDEF_PREPROCESS_PAT.sub(_repl_indef_article, text)

        boundary_pre = r"(?<![\u0a00-\u0a7f\w])"
        boundary_post = r"(?![\u0a00-\u0a7f\w])"

        # 3. Two-sided numeric range with 'ਤੋਂ' (e.g. 5ਤੋਂ10, 5 ਤੋਂ 10, ਪੰਜ ਤੋਂ ਦਸ)
        def _replace_range(m: re.Match[str]) -> str:
            w1, w2 = m.group(1), m.group(2)
            if (self.is_num_token(w1) or w1.isdigit()) and (
                self.is_num_token(w2) or w2.isdigit()
            ):
                return f"{w1} ਤੋਂ {w2}"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"([0-9\u0a66-\u0a6f]+|[\u0a00-\u0a7f\w]+?)(?:-|–)?\s*ਤੋਂ\s*([0-9\u0a66-\u0a6f]+|[\u0a00-\u0a7f\w]+)"
            + boundary_post,
            _replace_range,
            text,
        )

        # 4. Detach bound preposition 'ਤੋਂ' only after digits/years (e.g. '1947ਤੋਂ' -> '1947 ਤੋਂ')
        text = re.sub(r"([0-9\u0a66-\u0a6f]+)ਤੋਂ\b", r"\1 ਤੋਂ", text)

        # 5. Detach postpositions on digits/years: ਵਿੱਚ, ਦਾ, ਦੀ, ਦੇ, ਨੂੰ
        text = re.sub(
            r"([0-9\u0a66-\u0a6f]{1,4})(ਵਿੱਚ|ਦਾ|ਦੀ|ਦੇ|ਨੂੰ)\b",
            r"\1 \2",
            text,
        )

        # 6. Expand compound fractions without space (e.g. ਸਾਢੇਤਿੰਨ -> ਸਾਢੇ ਤਿੰਨ, ਸਵਾਦੋ -> ਸਵਾ ਦੋ)
        text = re.sub(
            boundary_pre
            + r"(ਸਾਢੇ|ਸਵਾ|ਪੌਣੇ)(ਦੋ|ਤਿੰਨ|ਚਾਰ|ਪੰਜ|ਛੇ|ਸੱਤ|ਅੱਠ|ਨੌਂ|ਦਸ|ਗਿਆਰਾਂ|ਬਾਰਾਂ|ਸੌ|ਹਜ਼ਾਰ|ਲੱਖ|ਕਰੋੜ)"
            + boundary_post,
            r"\1 \2",
            text,
        )
        # Expand compound hundreds after fraction modifiers: 'ਸਾਢੇ ਪੰਜਸੌ' -> 'ਸਾਢੇ ਪੰਜ ਸੌ'
        text = re.sub(
            boundary_pre + r"(ਸਾਢੇ|ਸਵਾ|ਪੌਣੇ)\s+(ਦੋ|ਤਿੰਨ|ਚਾਰ|ਪੰਜ|ਛੇ|ਸੱਤ|ਅੱਠ|ਨੌਂ)ਸੌ" + boundary_post,
            r"\1 \2 ਸੌ",
            text,
        )

        # 7. Two-token hour expression: e.g. 'ਪੰਜ ਵਜ ਕੇ ਵੀਹ ਮਿੰਟ' -> '5:20'
        def _repl_hour_connector(m: re.Match[str]) -> str:
            h_str = m.group(1).strip()
            m_str = m.group(2).strip()
            h_val = self.parse_word_to_int(h_str) if not h_str.isdigit() else int(h_str)
            m_val = self.parse_word_to_int(m_str) if not m_str.isdigit() else int(m_str)
            if (
                h_val is not None
                and m_val is not None
                and 1 <= h_val <= 12
                and 0 <= m_val <= 59
            ):
                return f"{h_val}:{m_val:02d}"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"([0-9\u0a66-\u0a6f]+|[\u0a00-\u0a7f\w]+)\s+ਵਜ\s+ਕੇ\s+([0-9\u0a66-\u0a6f]+|[\u0a00-\u0a7f\w]+)\s+ਮਿੰਟ"
            + boundary_post,
            _repl_hour_connector,
            text,
        )

        # 8. Mixed-script ASR unit artifacts
        text = re.sub(r"(\d+)\s*kਿਲੋਮੀਟਰ\b", r"\1 ਕਿਲੋਮੀਟਰ", text, flags=re.IGNORECASE)
        text = re.sub(r"(\d+)\s*kਿਲੋ\b", r"\1 ਕਿਲੋ", text, flags=re.IGNORECASE)
        text = re.sub(
            r"(\d+)\s*g੍ਰਾਮ\b(?!\s*(?:ਪੰਚਾਇਤ|ਸਭਾ))", r"\1 ਗ੍ਰਾਮ", text, flags=re.IGNORECASE
        )
        text = re.sub(r"(\d+)\s*lਿਟਰ\b", r"\1 ਲਿਟਰ", text, flags=re.IGNORECASE)

        # 9. English connector 'and' / 'ਐਂਡ' between numbers
        def _repl_digit_and(m: re.Match[str]) -> str:
            raw_l = m.group(1)
            raw_r = m.group(2)
            clean_l = "".join(
                self.script_digits.get(ch, ch) for ch in raw_l.replace(",", "")
            )
            clean_r = "".join(
                self.script_digits.get(ch, ch) for ch in raw_r.replace(",", "")
            )
            if clean_l.isdigit() and clean_r.isdigit():
                val_l = int(clean_l)
                val_r = int(clean_r)
                if (val_l >= 100 and val_l % 100 == 0 and 1 <= val_r < 100) or (
                    val_l >= 1000 and val_l % 1000 == 0 and 1 <= val_r < 1000
                ):
                    res = val_l + val_r
                    if "," in raw_l:
                        s = str(res)
                        if len(s) > 3:
                            return s[:-3] + "," + s[-3:]
                    return str(res)
            return m.group(0)

        pat_digits = (
            boundary_pre
            + r"([0-9\u0a66-\u0a6f,]+)\s+(?:and|ਐਂਡ)\s+([0-9\u0a66-\u0a6f]+)"
            + boundary_post
        )
        text = re.sub(pat_digits, _repl_digit_and, text, flags=re.IGNORECASE)

        return text

    def postprocess(self, text: str) -> str:
        """Postprocess Punjabi text after entity normalization."""
        if not text:
            return text

        # 1. Restore protected indefinite article placeholder
        text = text.replace("__PUNJABI_INDEF_ARTICLE__", "ਇੱਕ")

        # 2. Defensive check for lingering numeric '1' in copular indefinite article context
        def _repl_lingering_indef(m: re.Match[str]) -> str:
            pronoun = m.group(1)
            noun = m.group(2)
            negation = f" {m.group(3)}" if m.group(3) else ""
            copula = m.group(4)
            return f"{pronoun} ਇੱਕ {noun}{negation} {copula}"

        text = PUNJABI_INDEF_POSTPROCESS_PAT.sub(_repl_lingering_indef, text)

        # 3. Restore idiomatic sentinels
        text = text.replace("__PUNJABI_IDIOM_IKK_NA_IKK_DIN__", "ਇੱਕ ਨਾ ਇੱਕ ਦਿਨ")
        text = text.replace("__PUNJABI_IDIOM_IKK_DUJE__", "ਇੱਕ ਦੂਜੇ")
        text = text.replace("__PUNJABI_IDIOM_IKKO_JIHE__", "ਇੱਕੋ ਜਿਹੇ")

        # 4. Canonical unit abbreviations for Punjabi
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:ਕਿਲੋਮੀਟਰ|ਕਿਲੋਮੀਟਰਸ|ਕਿਮੀ|ਕਿ\.ਮੀ\.|kilometers?|kilometres?)(?!\w)",
            r"\1 km",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:ਕਿਲੋਗ੍ਰਾਮ|ਕਿਲੋ|ਕੇਜੀ|ਕੇ\.ਜੀ\.|kilograms?)(?!\w)",
            r"\1 kg",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:ਗ੍ਰਾਮ)(?!\s*(?:ਪੰਚਾਇਤ|ਸਭਾ))(?![A-Za-z\u0a00-\u0a7f])",
            r"\1 g",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:ਲਿਟਰ|ਲੀਟਰ|liters?|litres?)(?![A-Za-z\u0a00-\u0a7f])",
            r"\1 L",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:ਮੀਟਰ|ਮੀਟਰਸ|meters?|metres?)(?!\w)",
            r"\1 m",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:ਸੈਂਟੀਮੀਟਰ|ਸੈਮੀ|ਸੈ\.ਮੀ\.|centimeters?)(?!\w)",
            r"\1 cm",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:ਮਿਲੀਮੀਟਰ|ਮਿਮੀ|ਮਿ\.ਮੀ\.|millimeters?)(?!\w)",
            r"\1 mm",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:ਡਿਗਰੀ\s*ਸੈਲਸੀਅਸ|ਡਿਗਰੀ)(?!\w)",
            r"\1°C",
            text,
            flags=re.IGNORECASE,
        )

        # 5. Convert any remaining Gurmukhi native digits to ASCII digits
        for gur_d, asc_d in self.script_digits.items():
            text = text.replace(gur_d, asc_d)

        return text
