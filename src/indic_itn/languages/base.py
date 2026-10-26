"""Base interface and abstract class for language plugin implementations."""

from abc import ABC
from typing import Any, cast

from indic_itn.core.canonical import (
    CANONICAL_DIGIT_VALUES,
    CANONICAL_MONTH_VALUES,
    CANONICAL_MULTIPLIER_VALUES,
    CANONICAL_NUMBER_VALUES,
    CANONICAL_ORDINAL_VALUES,
    CanonicalToken,
)
from indic_itn.core.cross_script import CrossScriptEnglishLexiconResolver
from indic_itn.loader import load_resource

ENGLISH_DIGITS: dict[str, int] = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
}

ENGLISH_NUMBERS: dict[str, int] = {
    **ENGLISH_DIGITS,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fifty": 50,
    "sixty": 60,
    "seventy": 70,
    "eighty": 80,
    "ninety": 90,
}

ENGLISH_ORDINALS: dict[str, int] = {
    "first": 1,
    "second": 2,
    "third": 3,
    "fourth": 4,
    "fifth": 5,
    "sixth": 6,
    "seventh": 7,
    "eighth": 8,
    "ninth": 9,
    "tenth": 10,
    "eleventh": 11,
    "twelfth": 12,
    "thirteenth": 13,
    "fourteenth": 14,
    "fifteenth": 15,
    "sixteenth": 16,
    "seventeenth": 17,
    "eighteenth": 18,
    "nineteenth": 19,
    "twentieth": 20,
    "thirtieth": 30,
    "fortieth": 40,
    "fiftieth": 50,
}

ENGLISH_MULTIPLIERS: dict[str, int] = {
    "hundred": 100,
    "thousand": 1000,
    "lakh": 100000,
    "lac": 100000,
    "crore": 10000000,
    "million": 1000000,
    "billion": 1000000000,
}


class BaseLanguage(ABC):
    """Abstract base class for all language plugins in Indic ITN."""

    def __init__(self, lang_code: str = "hi") -> None:
        """Initialize language plugin by loading resources for specified ISO code."""
        self.lang_code = lang_code
        self._numbers_res: dict[str, Any] = load_resource(lang_code, "numbers")
        self._temporal_res: dict[str, Any] = load_resource(lang_code, "temporal")
        self._ordinals_res: dict[str, Any] = load_resource(lang_code, "ordinals")
        self._keywords_res: dict[str, Any] = load_resource(lang_code, "keywords")
        self.cross_script_resolver = CrossScriptEnglishLexiconResolver.get_instance(
            lang_code
        )

        self._digits_map: dict[str, int] = {}
        self._numbers_map: dict[str, int] = {}
        self._multipliers_map: dict[str, int] = {}
        self._ordinals_map: dict[str, int] = {}

        self._build_maps()

    def _build_maps(self) -> None:
        """Extract and combine dictionaries from JSON resource structure."""
        for k, v in ENGLISH_DIGITS.items():
            self._digits_map[k] = v

        for k, v in ENGLISH_NUMBERS.items():
            self._numbers_map[k] = v

        for k, v in ENGLISH_ORDINALS.items():
            self._ordinals_map[k] = v

        for k, v in ENGLISH_MULTIPLIERS.items():
            self._multipliers_map[k] = v
            self._numbers_map[k] = v

        # Load native digits & words
        digits_dict = self._numbers_res.get("digits", {})
        for word, val in digits_dict.items():
            self._digits_map[word] = val
            self._numbers_map[word] = val

        for cat in ["numbers", "tens"]:
            if cat in self._numbers_res:
                for word, val in self._numbers_res[cat].items():
                    self._numbers_map[word] = val

        for cat in ["hundreds", "multipliers", "lakh", "crore"]:
            if cat in self._numbers_res:
                for word, val in self._numbers_res[cat].items():
                    self._multipliers_map[word] = val
                    self._numbers_map[word] = val

        for word, val in self._ordinals_res.get("ordinals", {}).items():
            self._ordinals_map[word] = val

        # Load cross-script English digits, numbers, multipliers, ordinals
        for tok, val in CANONICAL_DIGIT_VALUES.items():
            for alias in self.cross_script_resolver.get_aliases_for_token(tok):
                self._digits_map[alias] = val
                self._numbers_map[alias] = val

        for tok, val in CANONICAL_NUMBER_VALUES.items():
            for alias in self.cross_script_resolver.get_aliases_for_token(tok):
                self._numbers_map[alias] = val

        for tok, val in CANONICAL_MULTIPLIER_VALUES.items():
            for alias in self.cross_script_resolver.get_aliases_for_token(tok):
                self._multipliers_map[alias] = val
                self._numbers_map[alias] = val

        for tok, val in CANONICAL_ORDINAL_VALUES.items():
            for alias in self.cross_script_resolver.get_aliases_for_token(tok):
                self._ordinals_map[alias] = val

    @property
    def script_digits(self) -> dict[str, str]:
        """Return native script digit mapping."""
        return cast(dict[str, str], self._keywords_res.get("script_digits", {}))

    @property
    def digits_map(self) -> dict[str, int]:
        """Return map of digit words to integer values."""
        return self._digits_map

    @property
    def numbers_map(self) -> dict[str, int]:
        """Return map of all number words to integer values."""
        return self._numbers_map

    @property
    def multipliers_map(self) -> dict[str, int]:
        """Return map of multiplier words to integer values."""
        return self._multipliers_map

    @property
    def ordinals_map(self) -> dict[str, int]:
        """Return map of ordinal words to integer values."""
        return self._ordinals_map

    @property
    def currency_keywords(self) -> dict[str, list[str]]:
        """Return currency keyword dictionary with cross-script aliases."""
        curr_res = cast(dict[str, list[str]], self._keywords_res.get("currency", {}))
        rupee_words = list(curr_res.get("rupee_words", []))
        paise_words = list(curr_res.get("paise_words", []))
        dollar_words = list(curr_res.get("dollar_words", []))
        pound_words = list(curr_res.get("pound_words", []))
        euro_words = list(curr_res.get("euro_words", []))

        for tok in (
            CanonicalToken.RUPEE,
            CanonicalToken.RUPEES,
            CanonicalToken.INR,
            CanonicalToken.DOLLAR,
            CanonicalToken.DOLLARS,
        ):
            rupee_words.extend(self.cross_script_resolver.get_aliases_for_token(tok))

        for tok in (CanonicalToken.PAISE, CanonicalToken.CENT, CanonicalToken.CENTS):
            paise_words.extend(self.cross_script_resolver.get_aliases_for_token(tok))

        return {
            "rupee_words": rupee_words,
            "paise_words": paise_words,
            "dollar_words": dollar_words,
            "pound_words": pound_words,
            "euro_words": euro_words,
        }

    @property
    def time_keywords(self) -> dict[str, Any]:
        """Return time keyword dictionary with cross-script aliases."""
        time_res = dict(cast(dict[str, Any], self._keywords_res.get("time", {})))
        period_singles = list(time_res.get("period_singles", []))
        for tok in (CanonicalToken.AM, CanonicalToken.PM):
            period_singles.extend(self.cross_script_resolver.get_aliases_for_token(tok))
        time_res["period_singles"] = period_singles

        time_words = list(time_res.get("time_words", []))
        for tok in (
            CanonicalToken.HOURS,
            CanonicalToken.MINUTES,
            CanonicalToken.SECONDS,
            CanonicalToken.O_CLOCK,
        ):
            time_words.extend(self.cross_script_resolver.get_aliases_for_token(tok))
        time_res["time_words"] = time_words

        return time_res

    @property
    def date_keywords(self) -> dict[str, Any]:
        """Return date keyword dictionary with cross-script aliases."""
        months_dict = dict(self._temporal_res.get("months", {}))
        for tok, month_num in CANONICAL_MONTH_VALUES.items():
            for alias in self.cross_script_resolver.get_aliases_for_token(tok):
                months_dict[alias] = month_num

        return {
            "months": months_dict,
            "date_words": self._temporal_res.get("date_words", []),
            "weekdays": self._temporal_res.get("weekdays", {}),
        }

    @property
    def phone_keywords(self) -> dict[str, Any]:
        """Return phone keyword dictionary with cross-script aliases."""
        phone_res = dict(cast(dict[str, Any], self._keywords_res.get("phone", {})))
        double_tokens = list(
            phone_res.get("double_tokens", ["डबल", "double", "டபுள்", "డబుల్", "ಡಬಲ್"])
        )
        triple_tokens = list(
            phone_res.get(
                "triple_tokens", ["ट्रिपल", "triple", "டிரிபிள்", "ట్రిపుల్", "ಟ್ರಿಪಲ್"]
            )
        )
        plus_tokens = list(
            phone_res.get("plus_tokens", ["प्लस", "plus", "+", "ప్లస్", "பிளஸ்", "ಪ್ಲಸ್"])
        )

        double_tokens.extend(
            self.cross_script_resolver.get_aliases_for_token(CanonicalToken.DOUBLE)
        )
        triple_tokens.extend(
            self.cross_script_resolver.get_aliases_for_token(CanonicalToken.TRIPLE)
        )
        plus_tokens.extend(
            self.cross_script_resolver.get_aliases_for_token(CanonicalToken.PLUS)
        )

        phone_res["double_tokens"] = list(set(double_tokens))
        phone_res["triple_tokens"] = list(set(triple_tokens))
        phone_res["plus_tokens"] = list(set(plus_tokens))
        return phone_res

    @property
    def otp_keywords(self) -> dict[str, Any]:
        """Return OTP keyword dictionary."""
        return cast(dict[str, Any], self._keywords_res.get("otp", {}))

    @property
    def decimal_keywords(self) -> dict[str, Any]:
        """Return decimal keyword dictionary with cross-script aliases."""
        dec_res = dict(cast(dict[str, Any], self._keywords_res.get("decimal", {})))
        indicators = list(dec_res.get("indicators", []))
        for tok in (CanonicalToken.POINT, CanonicalToken.DECIMAL):
            indicators.extend(self.cross_script_resolver.get_aliases_for_token(tok))
        dec_res["indicators"] = list(set(indicators))
        return dec_res

    @property
    def percentage_keywords(self) -> dict[str, Any]:
        """Return percentage keyword dictionary with cross-script aliases."""
        pct_res = dict(cast(dict[str, Any], self._keywords_res.get("percentage", {})))
        indicators = list(pct_res.get("indicators", []))
        for tok in (CanonicalToken.PERCENT, CanonicalToken.PERCENTAGE):
            indicators.extend(self.cross_script_resolver.get_aliases_for_token(tok))
        pct_res["indicators"] = list(set(indicators))
        return pct_res

    @property
    def duration_keywords(self) -> dict[str, Any]:
        """Return duration keyword dictionary."""
        dur_res = cast(dict[str, Any], self._keywords_res.get("duration", {}))
        units = list(dur_res.get("duration_units", []))
        return {"duration_units": units}

    @property
    def negative_keywords(self) -> set[str]:
        """Return set of negative indicator words and symbols for this language."""
        words: set[str] = {"-", "−", "–", "minus", "negative"}
        for tok in (CanonicalToken.MINUS,):
            words.update(self.cross_script_resolver.get_aliases_for_token(tok))
        neg_res = self._keywords_res.get("negative", {})
        if isinstance(neg_res, dict):
            words.update(neg_res.get("indicators", []))
        elif isinstance(neg_res, list):
            words.update(neg_res)
        native_map: dict[str, list[str]] = {
            "hi": ["ऋण", "ऋणात्मक"],
            "mr": ["ऋण", "उणे"],
            "kn": ["ಋಣ", "ಋಣಾತ್ಮಕ"],
            "or": ["ଋଣ", "ଋଣାତ୍ମକ"],
            "te": ["ఋణ", "ఋణాತ್ಮక"],
            "ta": ["எதிர்மறை"],
        }
        words.update(native_map.get(self.lang_code, []))
        return words

    def is_negative_token(self, token: str) -> bool:
        """Check if a token is a recognized negative sign or word."""
        tok = token.strip()
        tok_lower = tok.lower()
        if tok in self.negative_keywords or tok_lower in self.negative_keywords:
            return True
        res = self.cross_script_resolver.resolve(tok)
        return res.canonical_token == CanonicalToken.MINUS

    def is_num_token(self, token: str) -> bool:
        """Check if a token represents any numeric token."""
        tok = token.strip()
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
        if tok in self._digits_map or tok.lower() in self._digits_map:
            return True
        if tok in self._numbers_map or tok.lower() in self._numbers_map:
            return True
        if tok in self._multipliers_map or tok.lower() in self._multipliers_map:
            return True
        res = self.cross_script_resolver.resolve(tok)
        return res.numeric_value is not None

    def parse_word_to_int(self, word: str) -> int | None:
        """Parse a single word token into an integer if recognized."""
        word_str = word.strip()
        if word_str in self._numbers_map:
            return self._numbers_map[word_str]
        word_lower = word_str.lower()
        if word_lower in self._numbers_map:
            return self._numbers_map[word_lower]
        if word_str.isdigit():
            return int(word_str)

        # Check cross-script resolver directly
        res = self.cross_script_resolver.resolve(word_str)
        if res.numeric_value is not None:
            return res.numeric_value

        import re

        clean_word = re.sub(
            r"(st|nd|rd|th|ஆம்|ஆவது|வது|వ|వవ|నే|ನೇಯ|वां|वा|वीं|वी|वें|व्या|ତମ|ତମା|ମ|ୟ|ର୍ଥ|ଷ୍ଠ)$",
            "",
            word_lower,
        )
        if clean_word and clean_word in self._numbers_map:
            return self._numbers_map[clean_word]
        if clean_word and clean_word.isdigit():
            return int(clean_word)

        return None

    def parse_ordinal_to_int(self, word: str) -> int | None:
        """Parse a single ordinal word token into an integer if recognized."""
        word_str = word.strip()
        if word_str in self._ordinals_map:
            return self._ordinals_map[word_str]
        word_lower = word_str.lower()
        if word_lower in self._ordinals_map:
            return self._ordinals_map[word_lower]

        import re

        clean_word = re.sub(
            r"(st|nd|rd|th|ஆம்|ஆவது|வது|వ|వవ|నే|ನೇಯ|वां|वा|वीं|वी|वें|व्या|ତମ|ତମା|ମ|ୟ|ର୍ଥ|ଷ୍ଠ)$",
            "",
            word_lower,
        )
        if clean_word and clean_word in self._ordinals_map:
            return self._ordinals_map[clean_word]
        if clean_word and clean_word in self._numbers_map:
            return self._numbers_map[clean_word]
        if clean_word and clean_word.isdigit():
            return int(clean_word)
        return None

    def parse_number_tokens(self, tokens: list[str]) -> int:
        """Parse a list of spoken number tokens into a single numeric integer."""
        if not tokens:
            return 0

        grand_total = 0
        accumulated_value = 0

        for token in tokens:
            tok_key = token if token in self._multipliers_map else token.lower()
            if tok_key in self._multipliers_map:
                multiplier = self._multipliers_map[tok_key]
                if accumulated_value == 0:
                    accumulated_value = 1
                if multiplier == 100:
                    accumulated_value *= 100
                else:
                    accumulated_value *= multiplier
                    grand_total += accumulated_value
                    accumulated_value = 0
            else:
                val = self.parse_word_to_int(token)
                if val is None:
                    val = self.parse_ordinal_to_int(token)
                if val is not None:
                    accumulated_value += val

        grand_total += accumulated_value
        return grand_total

    def preprocess(self, text: str) -> str:
        """Language-specific text preprocessing hook."""
        return text

    def postprocess(self, text: str) -> str:
        """Language-specific text postprocessing hook."""
        return text
