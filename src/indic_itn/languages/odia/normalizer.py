"""Odia language plugin implementation for Indic ITN."""

import re
from typing import Any

from indic_itn.languages.base import BaseLanguage

ODIA_FRACTION_BASES: dict[str, float] = {
    "ଦେଢ଼": 1.5,
    "ଦେଢ": 1.5,
    "ଅଢ଼େଇ": 2.5,
    "ଅଢେଇ": 2.5,
    "ସବା": 1.25,
    "ସୱା": 1.25,
}

ODIA_FRACTION_MODIFIERS: dict[str, float] = {
    "ସାଢ଼େ": 0.5,
    "ସାଢେ": 0.5,
    "ପୌଣେ": -0.25,
    "ସବା": 0.25,
    "ସୱା": 0.25,
}

ODIA_SCALES: dict[str, int] = {
    "ଶହ": 100,
    "ଶହେ": 100,
    "hundred": 100,
    "hundreds": 100,
    "ହଜାର": 1000,
    "ହଜାରେ": 1000,
    "thousand": 1000,
    "thousands": 1000,
    "ଲକ୍ଷ": 100000,
    "ଲକ୍ଷେ": 100000,
    "lakh": 100000,
    "lakhs": 100000,
    "lac": 100000,
    "lacs": 100000,
    "million": 1000000,
    "millions": 1000000,
    "କୋଟି": 10000000,
    "କୋଟିଏ": 10000000,
    "crore": 10000000,
    "crores": 10000000,
    "billion": 1000000000,
    "billions": 1000000000,
}

ODIA_STEM_ALIASES: dict[str, int] = {
    "ତିନୋ": 3,
    "ତିନି": 3,
    "ଚାରୋ": 4,
    "ଚାରି": 4,
    "ପାଞ୍ଚୋ": 5,
    "ପାଞ୍ଚ": 5,
    "ଛ": 6,
    "ଛଅ": 6,
    "ନ": 9,
    "ନଅ": 9,
    "ଗୋଟେ": 1,
    "ଗୋଟାଏ": 1,
    "ଗୋଟିଏ": 1,
    "ଜଣେ": 1,
}

ODIA_CLASSIFIER_SUFFIXES: list[str] = [
    "ଜଣଙ୍କଠାରୁ",
    "ଜଣଙ୍କର",
    "ଜଣଙ୍କୁ",
    "ଜଣଙ୍କ",
    "ଜଣେ",
    "ଜଣ",
    "ଖଣ୍ଡଠାରୁ",
    "ଖଣ୍ଡରେ",
    "ଖଣ୍ଡରୁ",
    "ଖଣ୍ଡର",
    "ଖଣ୍ଡ",
    "ଗୋଟିଠାରୁ",
    "ଗୋଟିରେ",
    "ଗୋଟିରୁ",
    "ଗୋଟିର",
    "ଗୋଟି",
    "ଯୋଡ଼ାଠାରୁ",
    "ଯୋଡ଼ାରେ",
    "ଯୋଡ଼ାରୁ",
    "ଯୋଡ଼ାର",
    "ଯୋଡ଼ା",
    "ଯୋଡାଠାରୁ",
    "ଯୋଡାରେ",
    "ଯୋଡାରୁ",
    "ଯୋଡାର",
    "ଯୋଡା",
    "ଟିଏ",
    "ଟିକ",
    "ଟାକ",
    "ଟିଠାରୁ",
    "ଟିରେ",
    "ଟିରୁ",
    "ଟିର",
    "ଟି",
    "ଟାଠାରୁ",
    "ଟାରେ",
    "ଟାରୁ",
    "ଟାର",
    "ଟା",
]

ODIA_PROTECTED_LEXICAL_WORDS: frozenset[str] = frozenset(
    {
        # Proximates ("this / this one") and case inflections
        "ଏଇଟା",
        "ଏଇଟି",
        "ଏଇଟିକ",
        "ଏଇଟାକ",
        "ଏଇଟାଏ",
        "ଏଇଟାର",
        "ଏଇଟାରେ",
        "ଏଇଟାରୁ",
        "ଏଇଟାକୁ",
        "ଏଇଟାଦ୍ୱାରା",
        "ଏଇଟାଦ୍ବାରା",
        "ଏଇଟିର",
        "ଏଇଟିରେ",
        "ଏଇଟିରୁ",
        "ଏଇଟିକୁ",
        # Colloquial proximates
        "ଏଟା",
        "ଏଟି",
        "ଏଟାର",
        "ଏଟାରେ",
        "ଏଟାରୁ",
        "ଏଟାକୁ",
        "ଏଟିର",
        "ଏଟିରେ",
        "ଏଟିରୁ",
        "ଏଟିକୁ",
        # Determiners / locatives / adverbs
        "ଏଇ",
        "ଏହି",
        "ଏଇଠି",
        "ଏଇଠାରେ",
        "ଏଇଠୁ",
        "ଏଇଠାରୁ",
        "ଏଠି",
        "ଏଠାରେ",
        "ଏଠୁ",
        "ଏଠାରୁ",
        "ଏଇପରି",
        "ଏଇଭଳି",
        "ଏପରି",
        "ଏଭଳି",
        "ଏଇଥର",
        "ଏଥର",
        "ଏଇଥିପାଇଁ",
        "ଏଥିପାଇଁ",
        "ଏଇଥିରେ",
        "ଏଥିରେ",
        "ଏଇଥିରୁ",
        "ଏଥିରୁ",
        "ଏଇଥିକୁ",
        "ଏଥିକୁ",
        # Distals ("that / that one") and case inflections
        "ସେଇଟା",
        "ସେଇଟି",
        "ସେଇଟିକ",
        "ସେଇଟାକ",
        "ସେଇଟାଏ",
        "ସେଇଟାର",
        "ସେଇଟାରେ",
        "ସେଇଟାରୁ",
        "ସେଇଟାକୁ",
        "ସେଇଟାଦ୍ୱାରା",
        "ସେଇଟାଦ୍ବାରା",
        "ସେଇଟିର",
        "ସେଇଟିରେ",
        "ସେଇଟିରୁ",
        "ସେଇଟିକୁ",
        # Colloquial distals
        "ସେଟା",
        "ସେଟି",
        "ସେଟାର",
        "ସେଟାରେ",
        "ସେଟାରୁ",
        "ସେଟାକୁ",
        "ସେଟିର",
        "ସେଟିରେ",
        "ସେଟିରୁ",
        "ସେଟିକୁ",
        # Determiners / locatives / adverbs
        "ସେଇ",
        "ସେହି",
        "ସେଇଠି",
        "ସେଇଠାରେ",
        "ସେଇଠୁ",
        "ସେଇଠାରୁ",
        "ସେଠି",
        "ସେଠାରେ",
        "ସେଠୁ",
        "ସେଠାରୁ",
        "ସେଇପରି",
        "ସେଇଭଳି",
        "ସେପରି",
        "ସେଭଳି",
        "ସେଇଥର",
        "ସେଥର",
        "ସେଇଥିପାଇଁ",
        "ସେଥିପାଇଁ",
        "ସେଇଥିରେ",
        "ସେଥିରେ",
        "ସେଇଥିରୁ",
        "ସେଥିରୁ",
        "ସେଇଥିକୁ",
        "ସେଥିକୁ",
        # Interrogatives ("which / which one") and case inflections
        "କେଉଁଟା",
        "କେଉଁଟି",
        "କେଉଁଟିକ",
        "କେଉଁଟାକ",
        "କେଉଁଟାର",
        "କେଉଁଟାରେ",
        "କେଉଁଟାରୁ",
        "କେଉଁଟାକୁ",
        "କେଉଁଟିର",
        "କେଉଁଟିରେ",
        "କେଉଁଟିରୁ",
        "କେଉଁଟିକୁ",
        "କୋଉଟା",
        "କୋଉଟି",
        "କୋଉଟିକ",
        "କୋଉଟାକ",
        "କୋଉଟାର",
        "କୋଉଟାରେ",
        "କୋଉଟାରୁ",
        "କୋଉଟାକୁ",
        "କୋଉଟିର",
        "କୋଉଟିରେ",
        "କୋଉଟିରୁ",
        "କୋଉଟିକୁ",
        "କେଉଁଠି",
        "କେଉଁଠାରେ",
        "କେଉଁଠୁ",
        "କେଉଁଠାରୁ",
        "କୋଉଠି",
        "କୋଉଠାରେ",
        "କୋଉଠୁ",
        "କୋଉଠାରୁ",
        "କେଉଁ",
        "କୋଉ",
        # Relatives ("whichever / that which") and case inflections
        "ଯେଉଁଟା",
        "ଯେଉଁଟି",
        "ଯୋଉଟା",
        "ଯୋଉଟି",
        "ଯେଉଁଟାର",
        "ଯେଉଁଟାରେ",
        "ଯେଉଁଟାରୁ",
        "ଯେଉଁଟାକୁ",
        "ଯେଉଁଟିର",
        "ଯେଉଁଟିରେ",
        "ଯେଉଁଟିରୁ",
        "ଯେଉଁଟିକୁ",
        "ଯୋଉଟାର",
        "ଯୋଉଟାରେ",
        "ଯୋଉଟାରୁ",
        "ଯୋଉଟାକୁ",
        "ଯୋଉଟିର",
        "ଯୋଉଟିରେ",
        "ଯୋଉଟିରୁ",
        "ଯୋଉଟିକୁ",
        "ଯେଉଁଠି",
        "ଯେଉଁଠାରେ",
        "ଯେଉଁଠୁ",
        "ଯେଉଁଠାରୁ",
        "ଯୋଉଠି",
        "ଯୋଉଠାରେ",
        "ଯୋଉଠୁ",
        "ଯୋଉଠାରୁ",
        "ଯେଉଁ",
        "ଯୋଉ",
        # Plural demonstratives
        "ଏଗୁଡ଼ିକ",
        "ଏଗୁଡିକ",
        "ଏଗୁଡ଼ାକ",
        "ଏଗୁଡାକ",
        "ସେଗୁଡ଼ିକ",
        "ସେଗୁଡିକ",
        "ସେଗୁଡ଼ାକ",
        "ସେଗୁଡାକ",
        "କେଉଁଗୁଡ଼ିକ",
        "କେଉଁଗୁଡିକ",
        "କୋଉଗୁଡ଼ିକ",
        "କୋଉଗୁଡିକ",
    }
)

ODIA_WORD_CHAR = r"[\u0b00-\u0b7f\w]"

ODIA_INDEF_PRONOUNS = r"(?:ମୁଁ|ମୁ|ସେ|ତୁମେ|ତୁମ|ଆପଣ)"
ODIA_INDEF_NOUNS = (
    r"(?:ଡାକ୍ତର|ଶିକ୍ଷକ|ଶିକ୍ଷୟିତ୍ରୀ|ଇଞ୍ଜିନିୟର|ଓକିଲ|ପାଇଲଟ|ଛାତ୍ର|ଛାତ୍ରୀ|ଝିଅ|ପୁଅ|ଲୋକ|ବ୍ୟକ୍ତି|କବି|ଲେଖକ)"
)
ODIA_INDEF_COPULA = r"(?:ଅଟେ|ଅଟନ୍ତି|ଅଟୁ|ଅଟ|ହୁଏ|ଅଛି|ଥିଲେ|ହେଉଛି)"

ODIA_INDEF_PREPROCESS_PAT = re.compile(
    rf"(?<!{ODIA_WORD_CHAR})({ODIA_INDEF_PRONOUNS}(?:\s+(?:ମଧ୍ୟ|ବି|ତ))?)\s+(?:[1୧]\s+ଜଣ|1|୧|ଜଣେ)\s+({ODIA_INDEF_NOUNS})\s+(?:(ନୁହେଁ|ନାହିଁ)\s+)?({ODIA_INDEF_COPULA})(?!{ODIA_WORD_CHAR})"
)

ODIA_INDEF_POSTPROCESS_PAT = re.compile(
    rf"(?<!{ODIA_WORD_CHAR})({ODIA_INDEF_PRONOUNS}(?:\s+(?:ମଧ୍ୟ|ବି|ତ))?)\s+(?:[1୧]\s+ଜଣ|[1୧])\s+({ODIA_INDEF_NOUNS})\s+(?:(ନୁହେଁ|ନାହିଁ)\s+)?({ODIA_INDEF_COPULA})(?!{ODIA_WORD_CHAR})"
)

ODIA_IDIOM_MAP: dict[str, str] = {
    "ଏକ ଏକ କରି": "__ODIA_DISTRIB_EKA_EKA_KARI__",
    "ଏକ-ଏକ କରି": "__ODIA_DISTRIB_EKA_EKA_KARI_HYPH__",
    "ଗୋଟିଏ ଗୋଟିଏ କରି": "__ODIA_DISTRIB_GOTIE_GOTIE_KARI__",
    "ଗୋଟେ ଗୋଟେ କରି": "__ODIA_DISTRIB_GOTE_GOTE_KARI__",
    "ଜଣ ଜଣ କରି": "__ODIA_DISTRIB_JANA_JANA_KARI__",
    "ଜଣେ ଜଣେ କରି": "__ODIA_DISTRIB_JANE_JANE_KARI__",
    "ଜଣ ପିଛା": "__ODIA_IDIOM_JANA_PICHA__",
    "ଜଣେ ପିଛା": "__ODIA_IDIOM_JANE_PICHA__",
    "ଏକା ଏକା": "__ODIA_IDIOM_EKA_EKA__",
    "ଗୋଟିଏ ନା ଗୋଟିଏ ଦିନ": "__ODIA_IDIOM_GOTIE_NA_GOTIE_DINA__",
    "ଗୋଟିଏ ନା ଗୋଟିଏ": "__ODIA_IDIOM_GOTIE_NA_GOTIE__",
    "ଗୋଟେ ନା ଗୋଟେ": "__ODIA_IDIOM_GOTE_NA_GOTE__",
    "ଏକ ନା ଏକ": "__ODIA_IDIOM_EKA_NA_EKA__",
    "ଏକାଠି": "__ODIA_IDIOM_EKATHI__",
    "ଏକାଥରେ": "__ODIA_IDIOM_EKATHARE__",
}

ODIA_SPOKEN_HOURS: dict[str, int] = {
    "ଏକ": 1,
    "ଦୁଇ": 2,
    "ତିନି": 3,
    "ଚାରି": 4,
    "ପାଞ୍ଚ": 5,
    "ଛଅ": 6,
    "ଛ": 6,
    "ସାତ": 7,
    "ଆଠ": 8,
    "ନଅ": 9,
    "ନ": 9,
    "ଦଶ": 10,
    "ଏଗାର": 11,
    "ବାର": 12,
    "ୱାନ": 1,
    "ଵାନ": 1,
    "ଟୁ": 2,
    "ଥ୍ରୀ": 3,
    "ଥ୍ରି": 3,
    "ଫୋର": 4,
    "ଫୋର୍": 4,
    "ଫାଇଭ": 5,
    "ଫାଇଭ୍": 5,
    "ସିକ୍ସ": 6,
    "ସିକ୍ସ୍": 6,
    "ସେଭେନ": 7,
    "ସେଭେନ୍": 7,
    "ଏଇଟ": 8,
    "ଏଟ": 8,
    "ନାଇନ": 9,
    "ନାଇନ୍": 9,
    "ନାଏନ": 9,
    "ଟେନ": 10,
    "ଟେନ୍": 10,
    "ଇଲେଭେନ": 11,
    "ଟ୍ୱେଲଭ": 12,
    "ଟ୍ୱେଲ୍ଭ": 12,
}

ODIA_SPOKEN_MINUTES: dict[str, int] = {
    "ପାଞ୍ଚ": 5,
    "ଦଶ": 10,
    "ପନ୍ଦର": 15,
    "କୋଡ଼ିଏ": 20,
    "କୋଡିଏ": 20,
    "ପଚିଶ": 25,
    "ତିରିଶ": 30,
    "ତିରିଶି": 30,
    "ପଞ୍ଚତିରିଶ": 35,
    "ପଇଁତିରିଶ": 35,
    "ଚାଳିଶ": 40,
    "ଚାଳିଶି": 40,
    "ପଞ୍ଚଚାଳିଶ": 45,
    "ପଚାଶ": 50,
    "ପଞ୍ଚାବନ": 55,
    "ଟେନ": 10,
    "ଟେନ୍": 10,
    "ଫିଫ୍ଟିନ": 15,
    "ଫିଫଟିନ": 15,
    "ଫିଫ୍ଟିନ୍": 15,
    "ଟ୍ୱେଣ୍ଟି": 20,
    "ଟୁଏଣ୍ଟି": 20,
    "ଥର୍ଟି": 30,
    "ଥରଟି": 30,
    "ଫୋର୍ଟି": 40,
    "ଫର୍ଟି": 40,
    "ଫିଫ୍ଟି": 50,
}

ODIA_ENG_TIME_HOURS: dict[str, int] = {
    "ୱାନ": 1,
    "ଵାନ": 1,
    "ଟୁ": 2,
    "ଥ୍ରୀ": 3,
    "ଥ୍ରି": 3,
    "ଫୋର": 4,
    "ଫୋର୍": 4,
    "ଫାଇଭ": 5,
    "ଫାଇଭ୍": 5,
    "ସିକ୍ସ": 6,
    "ସିକ୍ସ୍": 6,
    "ସେଭେନ": 7,
    "ସେଭେନ୍": 7,
    "ଏଇଟ": 8,
    "ଏଟ": 8,
    "ନାଇନ": 9,
    "ନାଇନ୍": 9,
    "ନାଏନ": 9,
    "ଟେନ": 10,
    "ଟେନ୍": 10,
    "ଇଲେଭେନ": 11,
    "ଟ୍ୱେଲଭ": 12,
    "ଟ୍ୱେଲ୍ଭ": 12,
}

ODIA_ENG_TIME_MINUTES: dict[str, int] = {
    "ଟେନ": 10,
    "ଟେନ୍": 10,
    "ଫିଫ୍ଟିନ": 15,
    "ଫିଫଟିନ": 15,
    "ଫିଫ୍ଟିନ୍": 15,
    "ଟ୍ୱେଣ୍ଟି": 20,
    "ଟୁଏଣ୍ଟି": 20,
    "ଥର୍ଟି": 30,
    "ଥରଟି": 30,
    "ଫୋର୍ଟି": 40,
    "ଫର୍ଟି": 40,
    "ଫିଫ୍ଟି": 50,
}


class OdiaLanguage(BaseLanguage):
    """Odia language plugin for Odia script and spoken Odia."""

    def __init__(self) -> None:
        """Initialize Odia language plugin."""
        super().__init__(lang_code="or")

    def is_fractional_token(self, token: str) -> bool:
        """Check if a token represents an Odia fractional word or modifier."""
        tok = token.strip().lower()
        return (
            tok in ODIA_FRACTION_BASES
            or tok in ODIA_FRACTION_MODIFIERS
            or token in ODIA_FRACTION_BASES
            or token in ODIA_FRACTION_MODIFIERS
        )

    def is_num_token(self, token: str) -> bool:
        """Check if a token represents any Odia numeric or fractional token."""
        tok = token.strip()
        if tok in ODIA_PROTECTED_LEXICAL_WORDS:
            return False
        if tok in {
            "ସେକେଣ୍ଡ",
            "ସେକଣ୍ଡ",
            "ଘଣ୍ଟା",
            "ଘଣ୍ଟେ",
            "ମିନିଟ",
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
        if tok in ODIA_STEM_ALIASES:
            return True
        if tok in self._digits_map or tok.lower() in self._digits_map:
            return True
        if tok in self._numbers_map or tok.lower() in self._numbers_map:
            return True
        if tok in self._multipliers_map or tok.lower() in self._multipliers_map:
            return True
        # If tok ends with an Odia classifier suffix, do NOT allow fuzzy cross-script resolution!
        for cs in ODIA_CLASSIFIER_SUFFIXES:
            if tok.endswith(cs) and len(tok) > len(cs):
                if (
                    hasattr(self.cross_script_resolver, "_lexicon_map")
                    and tok in self.cross_script_resolver._lexicon_map
                ):
                    break
                return False
        res = self.cross_script_resolver.resolve(tok)
        return res.numeric_value is not None

    def parse_word_to_int(self, word: str) -> int | None:
        """Parse an Odia word or digit token into an integer if recognized."""
        w = word.strip()
        if w in ODIA_PROTECTED_LEXICAL_WORDS:
            return None
        clean = "".join(self.script_digits.get(c, c) for c in w)
        if clean.isdigit():
            return int(clean)
        if w in ODIA_STEM_ALIASES:
            return ODIA_STEM_ALIASES[w]
        if w in self._numbers_map:
            return self._numbers_map[w]
        w_lower = w.lower()
        if w_lower in self._numbers_map:
            return self._numbers_map[w_lower]
        # Check exact match in cross-script lexicon first
        if (
            hasattr(self.cross_script_resolver, "_lexicon_map")
            and w in self.cross_script_resolver._lexicon_map
        ):
            res = self.cross_script_resolver.resolve(w)
            if res.numeric_value is not None:
                return int(res.numeric_value)
        # If w ends with a classifier suffix and is not an exact match, reject fuzzy match
        for cs in ODIA_CLASSIFIER_SUFFIXES:
            if w.endswith(cs) and len(w) > len(cs):
                return None
        return super().parse_word_to_int(word)

    def _resolve_stem(self, stem: str) -> tuple[int, str] | None:
        """Resolve an Odia word stem or digit string to its integer value."""
        if not stem or stem in ODIA_PROTECTED_LEXICAL_WORDS:
            return None
        clean = "".join(self.script_digits.get(c, c) for c in stem)
        if clean.isdigit():
            return int(clean), stem
        if stem in ODIA_STEM_ALIASES:
            return ODIA_STEM_ALIASES[stem], stem
        if stem in self._numbers_map:
            return self._numbers_map[stem], stem
        if stem in self._digits_map:
            return self._digits_map[stem], stem
        if stem in self._multipliers_map:
            return self._multipliers_map[stem], stem
        # Exact cross-script resolution for stems (no fuzzy matching!)
        if (
            hasattr(self.cross_script_resolver, "_lexicon_map")
            and stem in self.cross_script_resolver._lexicon_map
        ):
            res = self.cross_script_resolver.resolve(stem)
            if res.numeric_value is not None:
                return int(res.numeric_value), stem
        return None

    def _normalize_attached_classifiers(self, text: str) -> str:
        """Normalize number expressions with attached classifiers into ASCII digits + classifier.

        Handles single and compound number words ending with classifiers:
            'ପାଞ୍ଚଟି ବହି' -> '5ଟି ବହି'
            'ଦୁଇ ଶହ ପଚାଶଟି ଗାଡି' -> '250ଟି ଗାଡି'
            'ଦୁଇଜଣଙ୍କୁ' -> '2ଜଣଙ୍କୁ'
            'ପାଞ୍ଚଗୋଟି ଆମ୍ବ' -> '5ଗୋଟି ଆମ୍ବ'
            'ଦୁଇଯୋଡ଼ା ଜୋତା' -> '2ଯୋଡ଼ା ଜୋତା'
            'ତିନୋଟି ପେନ୍' -> '3ଟି ପେନ୍'
            'ଛଟି' -> '6ଟି'
            '୫ଟି' -> '5ଟି'
        Safely skips non-number words (ପାର୍ଟି, ଛୁଟି, ରୁଟି, ମାଟି, କଟା, ଛୋଟା, ମୋଟା, ଝାଡ଼ଖଣ୍ଡ, etc.)
        and reduplicated expressions (ଦୁଇ-ଦୁଇଟି).
        """
        tokens = re.split(r"([^\w\u0b00-\u0b7f]+)", text)
        out: list[str] = []
        num_word_indices: list[tuple[int, str]] = []

        i = 0
        while i < len(tokens):
            tok = tokens[i]
            is_word = bool(re.match(r"^[\w\u0b00-\u0b7f]+$", tok))

            if not is_word:
                if tok == " " and num_word_indices:
                    out.append(tok)
                    i += 1
                    continue
                else:
                    out.append(tok)
                    num_word_indices.clear()
                    i += 1
                    continue

            # Protected lexical words (e.g. demonstratives) must never be treated as numbers or classifier stems
            if tok in ODIA_PROTECTED_LEXICAL_WORDS:
                out.append(tok)
                num_word_indices.clear()
                i += 1
                continue

            # Check if this token is preceded by a hyphen (e.g. reduplication like ଦୁଇ-ଦୁଇଟି)
            if out and out[-1] in ("-", "–", "—", "−"):
                out.append(tok)
                num_word_indices.clear()
                i += 1
                continue

            # If the entire token is already a full number word in the native lexicon or an
            # exact match in the cross-script lexicon (e.g. English -ty numbers like 'ଥର୍ଟି',
            # or Odia numbers like କୋଟି/କୋଟିଏ), do not split it as stem + classifier!
            # Do NOT use fuzzy cross-script matching here to avoid consuming classifier suffixes!
            is_full_number = False
            if tok in ("କୋଟି", "କୋଟିଏ"):
                is_full_number = True
            elif (
                tok in self._numbers_map
                or tok in self._digits_map
                or tok in self._multipliers_map
            ):
                is_full_number = True
            elif (
                hasattr(self.cross_script_resolver, "_lexicon_map")
                and tok in self.cross_script_resolver._lexicon_map
            ):
                is_full_number = True
            else:
                tok_clean = "".join(self.script_digits.get(c, c) for c in tok)
                if tok_clean.isdigit():
                    is_full_number = True

            matched_classifier = None
            matched_stem = None

            if not is_full_number:
                for cs in ODIA_CLASSIFIER_SUFFIXES:
                    if tok.endswith(cs) and len(tok) > len(cs):
                        stem = tok[: -len(cs)]
                        resolved = self._resolve_stem(stem)
                        if resolved is not None:
                            matched_classifier = cs
                            matched_stem = stem
                            break

            if matched_classifier is not None and matched_stem is not None:
                if num_word_indices:
                    first_out_idx = num_word_indices[0][0]
                    seq_words: list[str] = [w for _, w in num_word_indices] + [
                        matched_stem
                    ]
                    total_val = self.parse_number_tokens(seq_words)
                    del out[first_out_idx:]
                    out.append(f"{total_val}{matched_classifier}")
                else:
                    stem_res = self._resolve_stem(matched_stem)
                    val = stem_res[0] if stem_res else matched_stem
                    out.append(f"{val}{matched_classifier}")
                num_word_indices.clear()
                i += 1
                continue

            resolved = self._resolve_stem(tok)
            if resolved is not None and resolved[0] is not None:
                num_word_indices.append((len(out), tok))
                out.append(tok)
                i += 1
                continue
            else:
                num_word_indices.clear()
                out.append(tok)
                i += 1

        return "".join(out)

    def parse_fractional_expression(self, tokens: list[str]) -> float | int | None:
        """Parse a sequence of tokens representing an Odia fractional expression.

        Examples:
            ['ଦେଢ଼'] -> 1.5
            ['ସବା'] -> 1.25
            ['ଅଢ଼େଇ'] -> 2.5
            ['ଦେଢ଼', 'ଶହ'] -> 150
            ['ସବା', 'ଶହ'] -> 125
            ['ଅଢ଼େଇ', 'ଶହ'] -> 250
            ['ସାଢ଼େ', 'ପାଞ୍ଚ'] -> 5.5
            ['ସାଢ଼େ', 'ପାଞ୍ଚ', 'ଶହ'] -> 550
            ['ଦେଢ଼', 'ହଜାର'] -> 1500
            ['ସବା', 'ହଜାର'] -> 1250
            ['ଅଢ଼େଇ', 'ହଜାର'] -> 2500
            ['ଦେଢ଼', 'ଲକ୍ଷ'] -> 150000
            ['ସବା', 'ଲକ୍ଷ'] -> 125000
            ['ଅଢ଼େଇ', 'ଲକ୍ଷ'] -> 250000
            ['ପୌଣେ', 'ପାଞ୍ଚ', 'ଶହ'] -> 475
            ['ପୌଣେ', 'ଶହ'] -> 75
        """
        if not tokens:
            return None

        n = len(tokens)
        first_tok = tokens[0].strip()

        # Check if the sequence contains any fractional token
        has_frac = any(self.is_fractional_token(t) for t in tokens)
        if not has_frac:
            return None

        # 1. Standalone single fractional token: e.g. ['ଦେଢ଼'], ['ଅଢ଼େଇ'], ['ସବା']
        if n == 1:
            if first_tok in ODIA_FRACTION_BASES:
                return ODIA_FRACTION_BASES[first_tok]
            if first_tok in ODIA_FRACTION_MODIFIERS:
                mod_val = ODIA_FRACTION_MODIFIERS[first_tok]
                if mod_val > 0:
                    # 'ସବା' as standalone = 1.25
                    return 1.0 + mod_val if first_tok in ("ସବା", "ସୱା") else mod_val
                return None

        # 2. Fixed fraction + Scale: e.g. ['ଦେଢ଼', 'ଶହ'], ['ଅଢ଼େଇ', 'ହଜାର'], ['ସବା', 'ଲକ୍ଷ']
        if first_tok in ODIA_FRACTION_BASES:
            base_frac = ODIA_FRACTION_BASES[first_tok]
            rest_tokens = tokens[1:]
            if all(t in ODIA_SCALES or t.lower() in ODIA_SCALES for t in rest_tokens):
                scale_multiplier = 1
                for t in rest_tokens:
                    tok_scale = ODIA_SCALES.get(t) or ODIA_SCALES.get(t.lower()) or 1
                    scale_multiplier *= tok_scale
                res = base_frac * scale_multiplier
                return int(res) if res.is_integer() else res

        # 3. Modifier + Scale (e.g. ['ପୌଣେ', 'ଶହ'] -> 75, ['ପୌଣେ', 'ହଜାର'] -> 750)
        if first_tok in ("ପୌଣେ",) and n >= 2:
            if all(t in ODIA_SCALES or t.lower() in ODIA_SCALES for t in tokens[1:]):
                scale_multiplier = 1
                for t in tokens[1:]:
                    tok_scale = ODIA_SCALES.get(t) or ODIA_SCALES.get(t.lower()) or 1
                    scale_multiplier *= tok_scale
                res = 0.75 * scale_multiplier
                return int(res) if res.is_integer() else res

        # 4. Modifier + Number (e.g. ['ସାଢ଼େ', 'ପାଞ୍ଚ'], ['ସବା', 'ଦୁଇ'], ['ପୌଣେ', 'ପାଞ୍ଚ'])
        #    Optionally followed by scale (e.g. ['ସାଢ଼େ', 'ପାଞ୍ଚ', 'ଶହ'])
        if first_tok in ODIA_FRACTION_MODIFIERS:
            mod_val = ODIA_FRACTION_MODIFIERS[first_tok]
            num_tokens: list[str] = []
            scale_tokens: list[str] = []
            seen_scale = False

            for t in tokens[1:]:
                if (t in ODIA_SCALES or t.lower() in ODIA_SCALES) and not seen_scale:
                    seen_scale = True
                    scale_tokens.append(t)
                elif seen_scale:
                    scale_tokens.append(t)
                else:
                    num_tokens.append(t)

            if num_tokens:
                base_num_int = super().parse_number_tokens(num_tokens)
                if base_num_int > 0:
                    if first_tok == "ପୌଣେ":
                        # 'ପୌଣେ ପାଞ୍ଚ' = 4.75 (i.e. (5 - 1) + 0.75 = 4.75)
                        combined_val = (base_num_int - 1) + 0.75
                    elif first_tok in ("ସବା", "ସୱା"):
                        # 'ସବା ଦୁଇ' = 2.25, 'ସବା ଏକ' = 1.25
                        combined_val = float(base_num_int) + 0.25
                    else:
                        # 'ସାଢ଼େ ପାଞ୍ଚ' = 5.5
                        combined_val = float(base_num_int) + mod_val

                    if scale_tokens:
                        scale_mult = 1
                        for st in scale_tokens:
                            sc = ODIA_SCALES.get(st) or ODIA_SCALES.get(st.lower()) or 1
                            scale_mult *= sc
                        res = combined_val * scale_mult
                        return int(res) if res.is_integer() else res

                    return (
                        int(combined_val) if combined_val.is_integer() else combined_val
                    )

        return None

    def parse_spoken_year(self, tokens: list[str]) -> int | None:
        """Parse colloquial spoken years into four-digit years (1900-2099).

        Handles:
            - 1000 + 900 ASR century forms: ['1000', 'ନଅ', 'ଶହ', 'ସତଚାଳିଶ'] -> 1947
            - 2000 + decade/unit: ['2000', 'ଛବିଶ'] -> 2026, ['ଦୁଇ ହଜାର', 'ଚାରି'] -> 2004
            - Spoken English years in Odia: ['ନାଇନଟିନ', 'ନାଇଣ୍ଟି', 'ଏଇଟ'] -> 1998
            - Tens century pairs: ['ଟ୍ୱେଣ୍ଟି', 'ଟ୍ୱେଣ୍ଟି', 'ସିକ୍ସ'] -> 2026, ['ଟ୍ୱେଣ୍ଟି', 'ଟେନ'] -> 2010
        """
        clean = [t for t in tokens if t.lower() not in {"and", "ଏଣ୍ଡ"}]
        if not clean:
            return None

        # 1. Spoken 1000 + 900 patterns: e.g. ['1000', 'ନଅ', 'ଶହ', 'ସତଚାଳିଶ'] -> 1947
        if len(clean) >= 2:
            if clean[0] in ("1000", "୧୦୦୦", "ଏକ ହଜାର", "ହଜାର", "ହଜାରେ"):
                if len(clean) >= 3 and clean[1] == "ନଅ" and clean[2] in ("ଶହ", "ଶହେ"):
                    if len(clean) == 3:
                        return 1900
                    rest = super().parse_number_tokens(clean[3:])
                    if isinstance(rest, int) and 0 <= rest <= 99:
                        return 1900 + rest
                elif clean[1] in ("900", "୯୦୦", "ନଅଶହ", "ନଅଶହେ"):
                    if len(clean) == 2:
                        return 1900
                    rest = super().parse_number_tokens(clean[2:])
                    if isinstance(rest, int) and 0 <= rest <= 99:
                        return 1900 + rest

        # 2. Spoken 2000 + rest: e.g. ['2000', 'ଛବିଶ'] -> 2026, ['ଦୁଇ ହଜାର', 'ଚାରି'] -> 2004
        if len(clean) >= 2:
            if clean[0] in (
                "2000",
                "୨୦୦୦",
                "ଦୁଇ ହଜାର",
                "ଦୁଇହଜାର",
                "ଟୁ ଥାଉଜେଣ୍ଡ",
                "ଟୁ ଥାଉଜାଣ୍ଡ",
            ):
                rest = super().parse_number_tokens(clean[1:])
                if isinstance(rest, int) and 1 <= rest <= 99:
                    return 2000 + rest
            if (
                len(clean) >= 3
                and clean[0] in ("ଦୁଇ", "ଟୁ")
                and clean[1]
                in (
                    "ହଜାର",
                    "ହଜାରେ",
                    "ଥାଉଜେଣ୍ଡ",
                    "ଥାଉଜାଣ୍ଡ",
                )
            ):
                rest = super().parse_number_tokens(clean[2:])
                if isinstance(rest, int) and 1 <= rest <= 99:
                    return 2000 + rest

        # 3. Two thousand X: e.g. ['two', 'thousand', 'four'] / ['ଟୁ', 'ଥାଉଜେଣ୍ଡ', 'ଫୋର'] -> 2004
        if (
            len(clean) >= 3
            and clean[0].lower() in ("two", "ଟୁ")
            and clean[1].lower() in ("thousand", "ଥାଉଜେଣ୍ଡ", "ଥାଉଜାଣ୍ଡ")
        ):
            rest = super().parse_number_tokens(clean[2:])
            if isinstance(rest, int) and 1 <= rest <= 99:
                return 2000 + rest

        # 4. Spoken century pairs in Odia or English-phonetic:
        # e.g. ['ନାଇନଟିନ', 'ନାଇଣ୍ଟି', 'ଏଇଟ'] -> 1998, ['ଟ୍ୱେଣ୍ଟି', 'ଟ୍ୱେଣ୍ଟି', 'ସିକ୍ସ'] -> 2026
        # e.g. ['ଟ୍ୱେଣ୍ଟି', 'ଟ୍ୱେଣ୍ଟି'] -> 2020, ['ଟ୍ୱେଣ୍ଟି', 'ଟେନ'] -> 2010
        if len(clean) >= 2:
            c_val = self.parse_word_to_int(clean[0])
            if c_val in (19, 20):
                if len(clean) == 3 and clean[1] in (
                    "zero",
                    "ଜିରୋ",
                    "ଶୂନ",
                    "ଓ",
                    "oh",
                    "0",
                    "୦",
                ):
                    d_val = self.parse_word_to_int(clean[2])
                    if d_val is not None and 0 <= d_val <= 9:
                        return c_val * 100 + d_val
                rest_val = super().parse_number_tokens(clean[1:])
                if isinstance(rest_val, int) and 10 <= rest_val <= 99:
                    return c_val * 100 + rest_val

        return None

    def parse_number_tokens(self, tokens: list[str]) -> Any:
        """Parse a list of spoken number/fraction tokens into an int or float."""
        if not tokens:
            return 0

        # 1. First check if this is an Odia fractional expression
        frac_res = self.parse_fractional_expression(tokens)
        if frac_res is not None:
            return frac_res

        # 2. Check for spoken four-digit years
        year_res = self.parse_spoken_year(tokens)
        if year_res is not None:
            return year_res

        # Standard integer parse
        return super().parse_number_tokens(tokens)

    def _parse_odia_hour(self, token: str) -> int | None:
        """Parse an hour token into 1..12 integer if recognized."""
        tok = token.strip()
        if tok.endswith("ଟା"):
            stem = tok[:-2]
        else:
            stem = tok
        if stem.isdigit():
            hour_int = int(stem)
            return hour_int if 1 <= hour_int <= 12 else None
        stem_digits = "".join(self.script_digits.get(ch, ch) for ch in stem)
        if stem_digits.isdigit():
            hour_int = int(stem_digits)
            return hour_int if 1 <= hour_int <= 12 else None
        hour_lookup = ODIA_SPOKEN_HOURS.get(stem)
        if hour_lookup is not None:
            return hour_lookup
        num_val = self.parse_word_to_int(stem)
        if num_val is not None and 1 <= num_val <= 12:
            return num_val
        return None

    def _parse_odia_minute(self, token: str) -> int | None:
        """Parse a minute token into 0..59 integer if recognized."""
        tok = token.strip()
        if tok.isdigit():
            min_int = int(tok)
            return min_int if 0 <= min_int <= 59 else None
        tok_digits = "".join(self.script_digits.get(ch, ch) for ch in tok)
        if tok_digits.isdigit():
            min_int = int(tok_digits)
            return min_int if 0 <= min_int <= 59 else None
        min_lookup = ODIA_SPOKEN_MINUTES.get(tok)
        if min_lookup is not None:
            return min_lookup
        num_val = self.parse_word_to_int(tok)
        if num_val is not None and 0 <= num_val <= 59:
            return num_val
        return None

    def is_reduplicated_number(self, token1: str, token2: str) -> bool:
        """Check if two tokens represent the same spoken Odia number word.

        Examples:
            ('ଏକ', 'ଏକ') -> True
            ('ଦୁଇ', 'ଦୁଇ') -> True
            ('ତିନି', 'ତିନି') -> True
            ('ଚାରି', 'ଚାରି') -> True
            ('ପାଞ୍ଚ', 'ପାଞ୍ଚ') -> True
            ('ଦଶ', 'ଦଶ') -> True
            ('ଶହ', 'ଶହ') -> True
            ('ହଜାର', 'ହଜାର') -> True
            ('ଏକ', 'ଦୁଇ') -> False (range)
            ('1', '1') -> False (ASCII digits)
        """
        t1 = re.sub(r"[\u200b\u200c\u200d\u200e\u200f\ufeff\u00ad]", "", token1).strip()
        t2 = re.sub(r"[\u200b\u200c\u200d\u200e\u200f\ufeff\u00ad]", "", token2).strip()
        if not t1 or not t2:
            return False
        # Digits (e.g. '1', '2') are not spoken Odia number words
        if t1.isdigit() or t2.isdigit():
            return False
        if t1 == t2 or t1.lower() == t2.lower():
            return self.is_num_token(t1)
        # Strip trailing classifier if present (e.g. ଟି, ଟା, ଜଣ, ଖଣ୍ଡ, ଗୋଟି, ଯୋଡ଼ା, ଟିଏ)
        s1 = re.sub(r"(?:ଟି|ଟା|ଜଣ|ଖଣ୍ଡ|ଗୋଟି|ଯୋଡ଼ା|ଯୋଡା|ଟିଏ)$", "", t1)
        s2 = re.sub(r"(?:ଟି|ଟା|ଜଣ|ଖଣ୍ଡ|ଗୋଟି|ଯୋଡ଼ା|ଯୋଡା|ଟିଏ)$", "", t2)
        if s1 == s2 or s1.lower() == s2.lower():
            return self.is_num_token(s1)
        if not self.is_num_token(s1) or not self.is_num_token(s2):
            return False
        v1 = self.parse_word_to_int(s1)
        v2 = self.parse_word_to_int(s2)
        return v1 is not None and v1 == v2

    def is_reduplicated_expression(self, text: str) -> bool:
        """Check if a hyphenated text string represents a reduplicated Odia number expression.

        Examples:
            'ଏକ-ଏକ' -> True
            'ଦୁଇ-ଦୁଇ' -> True
            'ତିନି-ତିନି' -> True
            'ଚାରି-ଚାରି' -> True
            'ପାଞ୍ଚ-ପାଞ୍ଚ' -> True
            'ଦଶ-ଦଶ' -> True
            'ଶହ-ଶହ' -> True
            'ହଜାର-ହଜାର' -> True
            'ଲକ୍ଷ-ଲକ୍ଷ' -> True
            'କୋଟି-କୋଟି' -> True
            'ଏକ-ଦୁଇ' -> False
            '1-1' -> False
        """
        parts = re.split(r"[-–—−]", text)
        if len(parts) < 2 or not all(bool(p.strip()) for p in parts):
            return False
        first = parts[0].strip()
        return all(self.is_reduplicated_number(first, p.strip()) for p in parts[1:])

    def preprocess(self, text: str) -> str:
        """Preprocess Odia text before entity detection and tokenization.

        Handles:
            - Distributive and idiomatic expressions containing number words
            - Indefinite article 'ଜଣେ' in copular predicate sentences
            - Repeated number words before classifiers or nouns
            - Native script digits with attached grammatical suffixes (e.g. '୧୯୪୭ରେ' -> '1947ରେ')
            - Spoken number words with attached grammatical suffixes (e.g. 'ଉଣାଇଶ ଶହ ସତଚାଳିଶରେ' -> '1947ରେ')
            - English number connector 'and' / 'ଏଣ୍ଡ' between numbers:
              ('100 and 57' -> '157', '5,500 and 54' -> '5,554', 'ୱାନ ହଣ୍ଡ୍ରେଡ ଏଣ୍ଡ ଫାଇଭ' -> '105')
            - Standalone half-hour and quarter-hour clock times ending with '-ଟା':
              'ଦେଢ଼ଟା' / 'ଦେଢଟା' -> 'ଦେଢ଼ ବାଜିଛି'
              'ଅଢ଼େଇଟା' / 'ଅଢେଇଟା' -> 'ଅଢ଼େଇ ବାଜିଛି'
              'ସାଢ଼େ ପାଞ୍ଚଟା' -> 'ସାଢ଼େ ପାଞ୍ଚ ବାଜିଛି'
              'ସବା ପାଞ୍ଚଟା' -> 'ସବା ପାଞ୍ଚ ବାଜିଛି'
              'ପୌଣେ ଛଅଟା' -> 'ପୌଣେ ଛଅ ବାଜିଛି'
            - Clock time with classifier '-ଟା' before time verbs (ବାଜି, ବାଜିକି, ବାଜିଲା, ବାଜିଛି):
              'ପାଞ୍ଚଟା ବାଜି ତିରିଶ ମିନିଟ' -> 'ପାଞ୍ଚ ବାଜି ତିରିଶ ମିନିଟ'
            - Spoken clock times: hour + minute, period indicators, 'ବେଳେ', bound '-ରେ'
            - English phonetic time expressions in Odia: 'ଟେନ ଫିଫ୍ଟିନ' -> '10:15'
            - Ranges with postposition '-ରୁ' between numeric endpoints (validated against prose):
              'ପାଞ୍ଚରୁ ଦଶ' -> 'ପାଞ୍ଚ ରୁ ଦଶ'
              '୫ରୁ ୧୦' -> '୫ ରୁ ୧୦'
            - Phone/OTP pause comma cleaning with context.
        """
        if not text:
            return text

        # 0. Protect common Odia distributive and idiomatic expressions
        for idiom, token_placeholder in ODIA_IDIOM_MAP.items():
            text = text.replace(idiom, token_placeholder)

        # Protect indefinite article 'ଜଣେ' / '1 ଜଣ' in copular predicate sentences
        def _repl_indef_article(m: re.Match[str]) -> str:
            pronoun = m.group(1)
            noun = m.group(2)
            negation = f" {m.group(3)}" if m.group(3) else ""
            copula = m.group(4)
            return f"{pronoun} __ODIA_INDEF_ARTICLE__ {noun}{negation} {copula}"

        text = ODIA_INDEF_PREPROCESS_PAT.sub(_repl_indef_article, text)

        boundary_pre = r"(?<![\u0b00-\u0b7f\w])"
        boundary_post = r"(?![\u0b00-\u0b7f\w])"

        # Expand colloquial single-quote number forms: ଛ' -> ଛଅ, ନ' -> ନଅ
        text = re.sub(
            boundary_pre + r"ଛ['’]",
            "ଛଅ",
            text,
        )
        text = re.sub(
            boundary_pre + r"ନ['’]",
            "ନଅ",
            text,
        )

        # Space-delimited repeated numbers before classifiers or nouns (e.g. 'ଦୁଇ ଦୁଇ ଜଣ', 'ତିନି ତିନି ଜଣ')
        # Convert to hyphenated 'w-w' so detector marks it protected rather than merging into 22, 33
        def _repl_space_redup(m: re.Match[str]) -> str:
            w1 = m.group(1)
            w2 = m.group(2)
            context = m.group(3)
            if self.is_reduplicated_number(w1, w2):
                return f"{w1}-{w2} {context}"
            return m.group(0)

        redup_candidates = r"(?:ଏକ|ଗୋଟିଏ|ଗୋଟେ|ଦୁଇ|ତିନି|ଚାରି|ପାଞ୍ଚ|ଛଅ|ଛ|ଛ'|ସାତ|ଆଠ|ନଅ|ନ|ନ'|ଦଶ|କୋଡ଼ିଏ|ପଚାଶ|ଶହ|ଶହେ|ହଜାର)"
        text = re.sub(
            boundary_pre
            + rf"({redup_candidates})\s+({redup_candidates}(?:ଟି|ଟା|ଜଣ|ଖଣ୍ଡ|ଗୋଟି|ଯୋଡ଼ା|ଯୋଡା|ଟିଏ)?)\s+(ଜଣ|ଜଣଙ୍କୁ|ଜଣଙ୍କର|ଟି|ଟା|ବହି|କଲମ|ପିଲା|ଛାତ୍ର|ଲୋକ|ଲେଖାଏଁ)"
            + boundary_post,
            _repl_space_redup,
            text,
        )

        # 0a. Convert native digits with attached grammatical suffix (ରେ|ର|କୁ)
        def _repl_script_digits_suf(m: re.Match[str]) -> str:
            d_part = m.group(1)
            suf = m.group(2)
            arabic_d = "".join(self.script_digits.get(ch, ch) for ch in d_part)
            return f"{arabic_d}{suf}"

        text = re.sub(
            boundary_pre + r"([0-9\u0b66-\u0b6f]+)(ରେ|ର|କୁ)" + boundary_post,
            _repl_script_digits_suf,
            text,
        )

        # 0b. Detach spoken number words ending with locative/genitive suffix (ରେ|ର|କୁ)
        def _repl_num_word_suf(m: re.Match[str]) -> str:
            tok = m.group(1)
            if (
                tok in ODIA_PROTECTED_LEXICAL_WORDS
                or tok in self._numbers_map
                or tok.lower() in self._numbers_map
                or tok in ODIA_FRACTION_BASES
                or tok in ODIA_FRACTION_MODIFIERS
            ):
                return tok
            for s in ("ରେ", "କୁ", "ର"):
                if tok.endswith(s):
                    stem = tok[: -len(s)]
                    if stem in ODIA_PROTECTED_LEXICAL_WORDS:
                        return tok
                    if (
                        self.is_num_token(stem)
                        or self.parse_word_to_int(stem) is not None
                        or stem in ODIA_FRACTION_BASES
                        or stem in ODIA_FRACTION_MODIFIERS
                    ):
                        return f"{stem} __ODIA_SUF_{s}__"
            return tok

        text = re.sub(
            boundary_pre + r"([\u0b00-\u0b7f\w]+?)(?=[\s,.]|$)",
            _repl_num_word_suf,
            text,
        )

        # 0c. English connector "and" / "ଏଣ୍ଡ" between numbers
        # Normalize English hyphenated numbers (fifty-seven -> fifty seven)
        text = re.sub(
            r"(?i)\b(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-(one|two|three|four|five|six|seven|eight|nine)\b",
            r"\1 \2",
            text,
        )

        # Digits + and/ଏଣ୍ଡ + digits: e.g. 100 and 57 -> 157, 5,500 and 54 -> 5,554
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
            + r"([0-9\u0b66-\u0b6f,]+)\s+(?:and|ଏଣ୍ଡ)\s+([0-9\u0b66-\u0b6f]+)"
            + boundary_post
        )
        text = re.sub(pat_digits, _repl_digit_and, text)

        # Words + and/ଏଣ୍ଡ + words: e.g. one hundred and five -> one hundred five
        scale_words = (
            r"(?:one\s+hundred|one\s+thousand|two\s+hundred|two\s+thousand|hundred|thousand|"
            r"ୱାନ\s+ହଣ୍ଡ୍ରେଡ|ୱାନ\s+ଥାଉଜେଣ୍ଡ|ୱାନ\s+ଥାଉଜାଣ୍ଡ|ଟୁ\s+ହଣ୍ଡ୍ରେଡ|ଟୁ\s+ଥାଉଜେଣ୍ଡ|"
            r"ହଣ୍ଡ୍ରେଡ|ଥାଉଜେଣ୍ଡ|ଶହ|ଶହେ|ହଜାର|ହଜାରେ)"
        )

        def _repl_word_and(m: re.Match[str]) -> str:
            scale_part = m.group(1)
            rest_part = m.group(2)
            rest_tokens = rest_part.strip().split()
            val_r = super(OdiaLanguage, self).parse_number_tokens(rest_tokens)
            if isinstance(val_r, int) and 1 <= val_r < 100:
                return f"{scale_part} {rest_part}"
            return m.group(0)

        pat_words = (
            boundary_pre
            + rf"({scale_words})\s+(?:and|ଏଣ୍ଡ)\s+([A-Za-z\u0b00-\u0b7f-]+(?:\s+[A-Za-z\u0b00-\u0b7f-]+){{0,2}})"
            + boundary_post
        )
        text = re.sub(pat_words, _repl_word_and, text, flags=re.IGNORECASE)

        # 1. Half-hour / quarter-hour clock times with -ଟା
        text = re.sub(
            boundary_pre + r"(ଦେଢ଼|ଦେଢ)ଟା" + boundary_post,
            r"\1 ବାଜିଛି",
            text,
        )
        text = re.sub(
            boundary_pre + r"(ଅଢ଼େଇ|ଅଢେଇ)ଟା" + boundary_post,
            r"\1 ବାଜିଛି",
            text,
        )
        text = re.sub(
            boundary_pre
            + r"(ସାଢ଼େ|ସାଢେ|ସବା|ସୱା|ପୌଣେ)\s+(?!ଘଣ୍ଟା)([\u0b00-\u0b7f\w]+?)ଟା"
            + boundary_post,
            r"\1 \2 ବାଜିଛି",
            text,
        )

        # 1a. Half/quarter hour with attached locative -ରେ:
        text = re.sub(
            boundary_pre + r"(ଦେଢ଼|ଦେଢ)ଟାରେ(?![\u0b00-\u0b7f\w])",
            r"1:30ରେ",
            text,
        )
        text = re.sub(
            boundary_pre + r"(ଅଢ଼େଇ|ଅଢେଇ)ଟାରେ(?![\u0b00-\u0b7f\w])",
            r"2:30ରେ",
            text,
        )

        def _repl_frac_tare(m: re.Match[str]) -> str:
            mod_w = m.group(1)
            h_w = m.group(2)
            h_v = self._parse_odia_hour(h_w)
            if h_v is not None:
                if mod_w in ("ସାଢ଼େ", "ସାଢେ"):
                    return f"{h_v}:30ରେ"
                elif mod_w in ("ସବା", "ସୱା"):
                    return f"{h_v}:15ରେ"
                elif mod_w == "ପୌଣେ":
                    h_prev = (h_v - 1) if h_v > 1 else 12
                    return f"{h_prev}:45ରେ"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"(ସାଢ଼େ|ସାଢେ|ସବା|ସୱା|ପୌଣେ)\s+(?!ଘଣ୍ଟା)([\u0b00-\u0b7f\w]+?)ଟାରେ(?![\u0b00-\u0b7f\w])",
            _repl_frac_tare,
            text,
        )

        # 1b. Spoken hour + minute: e.g. 'ପାଞ୍ଚଟା ତିରିଶ' -> '5:30', '୮ଟା ୩୦ ମିନିଟ' -> '8:30'
        def _repl_hm(m: re.Match[str]) -> str:
            h_tok = m.group(1).strip()
            m_tok = m.group(2).strip()
            h_val = self._parse_odia_hour(h_tok)
            m_val = self._parse_odia_minute(m_tok)
            if h_val is not None and m_val is not None:
                return f"{h_val}:{m_val:02d}"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"([0-9\u0b66-\u0b6f]+ଟା|[\u0b00-\u0b7f\w]+?ଟା)\s+([0-9\u0b66-\u0b6f]+|[\u0b00-\u0b7f\w]+?)(?:\s+(?:ମିନିଟ|ମିନିଟ୍|ମିନିଟସ))?"
            + boundary_post,
            _repl_hm,
            text,
        )

        # 1c. English phonetic hour + minute: e.g. 'ଟେନ ଫିଫ୍ଟିନ' -> '10:15', 'ଟ୍ୱେଲଭ ଥର୍ଟି' -> '12:30'
        eng_h_pat = "|".join(re.escape(k) for k in ODIA_ENG_TIME_HOURS.keys())
        eng_m_pat = "|".join(re.escape(k) for k in ODIA_ENG_TIME_MINUTES.keys())

        def _repl_eng_time(m: re.Match[str]) -> str:
            h_k = m.group(1)
            m_k = m.group(2)
            h_v = ODIA_ENG_TIME_HOURS.get(h_k)
            m_v = ODIA_ENG_TIME_MINUTES.get(m_k)
            if h_v is not None and m_v is not None:
                return f"{h_v}:{m_v:02d}"
            return m.group(0)

        text = re.sub(
            boundary_pre + rf"({eng_h_pat})\s+({eng_m_pat})" + boundary_post,
            _repl_eng_time,
            text,
        )

        # 1d. Period + hour: e.g. 'ସକାଳ ୮ଟା' -> 'ସକାଳ 8:00', 'ସନ୍ଧ୍ୟା ସାତଟା' -> 'ସନ୍ଧ୍ୟା 7:00'
        def _repl_ph(m: re.Match[str]) -> str:
            period = m.group(1)
            h_tok = m.group(2).strip()
            h_val = self._parse_odia_hour(h_tok)
            if h_val is not None:
                return f"{period} {h_val}:00"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"(ସକାଳ|ସନ୍ଧ୍ୟା|ରାତି|ଅପରାହ୍ନ|ଦିନ)\s+([0-9\u0b66-\u0b6f]+ଟା|[\u0b00-\u0b7f\w]+?ଟା)"
            + boundary_post,
            _repl_ph,
            text,
        )

        # 1e. Hour with ବେଳେ / ବେଳକୁ: e.g. 'ପାଞ୍ଚଟା ବେଳେ' -> '5:00 ବେଳେ', '୫ଟା ବେଳେ' -> '5:00 ବେଳେ'
        def _repl_bele(m: re.Match[str]) -> str:
            h_tok = m.group(1).strip()
            post = m.group(2)
            h_val = self._parse_odia_hour(h_tok)
            if h_val is not None:
                return f"{h_val}:00 {post}"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"([0-9\u0b66-\u0b6f]+ଟା|[\u0b00-\u0b7f\w]+?ଟା)\s+(ବେଳେ|ବେଳକୁ)"
            + boundary_post,
            _repl_bele,
            text,
        )

        # 1f. Hour with bound locative ରେ: e.g. 'ପାଞ୍ଚଟାରେ' -> '5:00ରେ', '୫ଟାରେ' -> '5:00ରେ'
        def _repl_tare(m: re.Match[str]) -> str:
            raw = m.group(1).strip()
            if raw.endswith("ଟାରେ"):
                stem = raw[:-4] + "ଟା"
                h_val = self._parse_odia_hour(stem)
                if h_val is not None:
                    return f"{h_val}:00ରେ"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"([0-9\u0b66-\u0b6f]+ଟାରେ|[\u0b00-\u0b7f\w]+?ଟାରେ)"
            + boundary_post,
            _repl_tare,
            text,
        )

        # 1g. Time ranges: Xଟାରୁ Yଟା (ପର୍ଯ୍ୟନ୍ତ|ଯାଏଁ|ଯାଏ) or Xଟା ଠାରୁ Yଟା
        def _repl_time_range(m: re.Match[str]) -> str:
            h1 = self._parse_odia_hour(m.group(1))
            period2 = f"{m.group(2)} " if m.group(2) else ""
            t2 = m.group(3)
            if ":" in t2:
                h2_str = t2
            else:
                h2 = self._parse_odia_hour(t2)
                h2_str = f"{h2}:00" if h2 is not None else t2
            post = f" {m.group(4)}" if m.group(4) else ""
            if h1 is not None and (h2_str != t2 or ":" in t2):
                return f"{h1}:00 ରୁ {period2}{h2_str}{post}"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"([0-9\u0b66-\u0b6f]+ଟା|[\u0b00-\u0b7f\w]+?ଟା)ରୁ\s+(?:(ସକାଳ|ସନ୍ଧ୍ୟା|ରାତି|ଅପରାହ୍ନ|ଦିନ)\s+)?([0-9\u0b66-\u0b6f]+ଟା|[\u0b00-\u0b7f\w]+?ଟା|\d+:\d+)(?:\s+(ପର୍ଯ୍ୟନ୍ତ|ଯାଏଁ|ଯାଏ))?"
            + boundary_post,
            _repl_time_range,
            text,
        )

        def _repl_time_tharu(m: re.Match[str]) -> str:
            h1 = self._parse_odia_hour(m.group(1))
            period2 = f"{m.group(2)} " if m.group(2) else ""
            t2 = m.group(3)
            if ":" in t2:
                h2_str = t2
            else:
                h2 = self._parse_odia_hour(t2)
                h2_str = f"{h2}:00" if h2 is not None else t2
            post = f" {m.group(4)}" if m.group(4) else ""
            if h1 is not None and (h2_str != t2 or ":" in t2):
                return f"{h1}:00 ଠାରୁ {period2}{h2_str}{post}"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"([0-9\u0b66-\u0b6f]+ଟା|[\u0b00-\u0b7f\w]+?ଟା)\s+ଠାରୁ\s+(?:(ସକାଳ|ସନ୍ଧ୍ୟା|ରାତି|ଅପରାହ୍ନ|ଦିନ)\s+)?([0-9\u0b66-\u0b6f]+ଟା|[\u0b00-\u0b7f\w]+?ଟା|\d+:\d+)(?:\s+(ପର୍ଯ୍ୟନ୍ତ|ଯାଏଁ|ଯାଏ))?"
            + boundary_post,
            _repl_time_tharu,
            text,
        )

        # 1h. Hour with ପର୍ଯ୍ୟନ୍ତ / ଯାଏଁ / ଯାଏ: e.g. 'ପାଞ୍ଚଟା ପର୍ଯ୍ୟନ୍ତ' -> '5:00 ପର୍ଯ୍ୟନ୍ତ'
        def _repl_until(m: re.Match[str]) -> str:
            h_tok = m.group(1).strip()
            post = m.group(2)
            h_val = self._parse_odia_hour(h_tok)
            if h_val is not None:
                return f"{h_val}:00 {post}"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"([0-9\u0b66-\u0b6f]+ଟା|[\u0b00-\u0b7f\w]+?ଟା)\s+(ପର୍ଯ୍ୟନ୍ତ|ଯାଏଁ|ଯାଏ)"
            + boundary_post,
            _repl_until,
            text,
        )

        # 2. Clock times: number + ta before hour connectors (ବାଜି, ବାଜିକି, ବାଜିଲା, ବାଜିଛି, ବାଜିବାକୁ, ବାଜିଲେ, ବାଜିବ, ବାଜିବା, ବାଜୁଛି, ବାଜିଥିଲା)
        def _repl_clock_verb(m: re.Match[str]) -> str:
            raw_h = m.group(1).strip()
            verb = m.group(2)
            if self._parse_odia_hour(raw_h) is not None:
                return f"{raw_h} {verb}"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"([0-9\u0b66-\u0b6f]+|[\u0b00-\u0b7f\w]+?)ଟା\s+(ବାଜି|ବାଜିକି|ବାଜିଲା|ବାଜିଛି|ବାଜିବାକୁ|ବାଜିଲେ|ବାଜିବ|ବାଜିବା|ବାଜୁଛି|ବାଜିଥିଲା)"
            + boundary_post,
            _repl_clock_verb,
            text,
        )

        # 3. Numeric ranges: number + -ରୁ + number (validated endpoints to protect prose)
        def _repl_range(m: re.Match[str]) -> str:
            w1 = m.group(1).strip()
            w2 = m.group(2).strip()
            is_w1_num = bool(
                re.fullmatch(r"[0-9\u0b66-\u0b6f]+", w1)
                or self.is_num_token(w1)
                or self.parse_word_to_int(w1) is not None
            )
            is_w2_num = bool(
                re.fullmatch(r"[0-9\u0b66-\u0b6f]+", w2)
                or self.is_num_token(w2)
                or self.parse_word_to_int(w2) is not None
            )
            if is_w1_num and is_w2_num:
                return f"{w1} ରୁ {w2}"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"([0-9\u0b66-\u0b6f]+|[\u0b00-\u0b7f\w]+?)ରୁ\s+([0-9\u0b66-\u0b6f]+|[\u0b00-\u0b7f\w]+)"
            + boundary_post,
            _repl_range,
            text,
        )

        # 4. Clean pause-inserted commas in phone/OTP sequences when context is present
        phone_otp_match = re.search(
            r"(?:^|[^\w])(ଫୋନ|ଫୋନ୍|ମୋବାଇଲ|ମୋବାଇଲ୍|ନମ୍ବର|ନମ୍ଵର|ନମ୍ବର୍|ନମ୍ଵର୍|ଟେଲିଫୋନ|ଟେଲିଫୋନ୍|ସମ୍ପର୍କ|ଯୋଗାଯୋଗ|ଦୂରଭାଷ|phone|mobile|contact|telephone|ଓଟିପି|otp|ପିନ|ପିନ୍|pin|କୋଡ|କୋଡ୍|code)(?:$|[^\w])",
            text,
            re.IGNORECASE,
        )
        if phone_otp_match:
            prefix = text[: phone_otp_match.start()]
            suffix = text[phone_otp_match.start() :]
            # Replace commas between digit groups (e.g. '990, 21, 243 62')
            for _ in range(5):
                new_suffix = re.sub(
                    r"([0-9\u0b66-\u0b6f]+),\s*([0-9\u0b66-\u0b6f]+)",
                    r"\1 \2",
                    suffix,
                )
                if new_suffix == suffix:
                    break
                suffix = new_suffix

            # Replace commas between number words (e.g. 'ନଅ, ଆଠ, ସାତ')
            def _replace_word_comma(m: re.Match[str]) -> str:
                w1, w2 = m.group(1), m.group(2)
                if self.is_num_token(w1) and self.is_num_token(w2):
                    return f"{w1} {w2}"
                return m.group(0)

            for _ in range(12):
                new_suffix = re.sub(
                    r"([\u0b00-\u0b7f\w]+),\s*([\u0b00-\u0b7f\w]+)",
                    _replace_word_comma,
                    suffix,
                )
                if new_suffix == suffix:
                    break
                suffix = new_suffix

            text = prefix + suffix

        # 5. Normalize attached classifiers on single and compound numbers
        text = self._normalize_attached_classifiers(text)

        return text

    def postprocess(self, text: str) -> str:
        """Postprocess Odia text for canonical units, temperatures, suffixes, and spacing.

        Handles:
            - Re-attaching Odia grammatical suffixes to normalized numerals:
              '1947 __ODIA_SUF_ରେ__' -> '1947ରେ'
            - Canonical unit abbreviation:
              '1 kilometer' / '1 km', '5 କିଲୋମିଟର' -> '5 km', '1 kିlometer' -> '1 km'
              '5 କିଲୋଗ୍ରାମ' -> '5 kg', '2 kିlogram' -> '2 kg'
              '500 grams' / '୫୦୦ ଗ୍ରାମ' -> '500 g' (protecting 'ଗ୍ରାମ ପଞ୍ଚାୟତ')
              '1 liter' -> '1 L', '2.5 liters' -> '2.5 L'
              '10 ମିଟର' -> '10 m'
              '20 ସେଣ୍ଟିମିଟର' -> '20 cm'
              '10 ମିଲିମିଟର' -> '10 mm'
            - Cleaning stray characters on temperature units:
              'ମାଇନସ 5 ଡିଗ୍ରୀe' -> 'ମାଇନସ 5 ଡିଗ୍ରୀ'
        """
        if not text:
            return text

        # 0. Re-attach protected grammatical suffixes
        text = re.sub(r"(\d+)\s*__ODIA_SUF_ରେ__", r"\1ରେ", text)
        text = re.sub(r"(\d+)\s*__ODIA_SUF_ର__", r"\1ର", text)
        text = re.sub(r"(\d+)\s*__ODIA_SUF_କୁ__", r"\1କୁ", text)
        text = text.replace("__ODIA_SUF_ରେ__", "ରେ")
        text = text.replace("__ODIA_SUF_ର__", "ର")
        text = text.replace("__ODIA_SUF_କୁ__", "କୁ")

        # 0b. Restore protected idioms and sentinels
        for idiom, token_placeholder in ODIA_IDIOM_MAP.items():
            text = text.replace(token_placeholder, idiom)

        # 0c. Restore protected indefinite article placeholder
        text = text.replace("__ODIA_INDEF_ARTICLE__", "ଜଣେ")

        # 0d. Defensive check for lingering numeric '1' in copular indefinite article context
        def _repl_lingering_indef(m: re.Match[str]) -> str:
            pronoun = m.group(1)
            noun = m.group(2)
            negation = f" {m.group(3)}" if m.group(3) else ""
            copula = m.group(4)
            return f"{pronoun} ଜଣେ {noun}{negation} {copula}"

        text = ODIA_INDEF_POSTPROCESS_PAT.sub(_repl_lingering_indef, text)

        # 1. Canonical unit abbreviations for kilometers, kilograms, grams, liters, meters, centimeters, millimeters
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:k[\u0b00-\u0b7fi]lometers?|kilometers?|kilometres?|କିଲୋମିଟର|କିଲୋମିଟର୍|କିମି)(?!\w)",
            r"\1 km",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:k[\u0b00-\u0b7fi]lograms?|kilograms?|kilogrammes?|କିଲୋଗ୍ରାମ|କିଲୋଗ୍ରାମ୍|କେଜି)(?!\w)",
            r"\1 kg",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:grams?|gm|gms|ଗ୍ରାମ୍|ଗ୍ରାମ)(?!\s*ପଞ୍ଚାୟତ)(?![A-Za-z\u0b00-\u0b7f])",
            r"\1 g",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:liters?|litres?)(?![A-Za-z\u0b00-\u0b7f])",
            r"\1 L",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:meters?|metres?|ମିଟର|ମିଟର୍)(?!\w)",
            r"\1 m",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:centimeters?|centimetres?|ସେଣ୍ଟିମିଟର|ସେଣ୍ଟିମିଟର୍|ସେମି)(?!\w)",
            r"\1 cm",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:millimeters?|millimetres?|ମିଲିମିଟର|ମିଲିମିଟର୍|ମିମି)(?!\w)",
            r"\1 mm",
            text,
            flags=re.IGNORECASE,
        )

        # 2. Clean stray ASR character on temperature units
        text = re.sub(r"((?<!\w)-?\d+(?:\.\d+)?\s*(?:ଡିଗ୍ରୀ|ଡିଗ୍ରି))e\b", r"\1", text)
        text = re.sub(r"((?<!\w)-?\d+(?:\.\d+)?\s*degrees?)e\b", r"\1", text)

        # 3. Convert any remaining Odia script digits (\u0b66-\u0b6f) to ASCII digits (0-9)
        def _repl_odia_digit(m: re.Match[str]) -> str:
            return "".join(self.script_digits.get(ch, ch) for ch in m.group(0))

        text = re.sub(r"[\u0b66-\u0b6f]+", _repl_odia_digit, text)

        return text
