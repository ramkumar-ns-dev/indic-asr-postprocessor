"""Marathi language plugin implementation for Indic ITN."""

import re
from typing import Any

from indic_itn.languages.base import BaseLanguage

MARATHI_FRACTION_BASES: dict[str, float] = {
    "दीड": 1.5,
    "अडीच": 2.5,
    "सव्वा": 1.25,
    "पाव": 0.25,
    "अर्धा": 0.5,
    "अर्धी": 0.5,
    "अर्धे": 0.5,
    "पाऊण": 0.75,
}

MARATHI_FRACTION_MODIFIERS: dict[str, float] = {
    "साडे": 0.5,
    "पावणे": -0.25,
    "सव्वा": 0.25,
}

MARATHI_SCALES: dict[str, int] = {
    "शे": 100,
    "शंभर": 100,
    "hundred": 100,
    "hundreds": 100,
    "हजार": 1000,
    "हज़ार": 1000,
    "thousand": 1000,
    "thousands": 1000,
    "लाख": 100000,
    "लक्ष": 100000,
    "lakh": 100000,
    "lakhs": 100000,
    "lac": 100000,
    "lacs": 100000,
    "million": 1000000,
    "millions": 1000000,
    "कोटी": 10000000,
    "करोड": 10000000,
    "crore": 10000000,
    "crores": 10000000,
    "अब्ज": 1000000000,
    "billion": 1000000000,
    "billions": 1000000000,
}

MARATHI_INFLECTED_STEMS: dict[str, str] = {
    "एका": "1",
    "दोना": "2",
    "तीना": "3",
    "चारा": "4",
    "पाचा": "5",
    "साता": "7",
    "आठा": "8",
    "नवा": "9",
    "विसा": "20",
    "तीसा": "30",
    "चाळिसा": "40",
    "पन्नासा": "50",
    "साठा": "60",
    "सत्तरा": "70",
    "नव्वदा": "90",
    "शंभरा": "100",
    "हजारा": "1000",
    "लाखा": "100000",
    "कोटी": "10000000",
}


class MarathiLanguage(BaseLanguage):
    """Marathi language plugin for Devanagari script and spoken Marathi."""

    def __init__(self) -> None:
        """Initialize Marathi language plugin."""
        super().__init__(lang_code="mr")

    def is_fractional_token(self, token: str) -> bool:
        """Check if a token represents a Marathi fractional word or modifier."""
        tok = token.strip().lower()
        return (
            tok in MARATHI_FRACTION_BASES
            or tok in MARATHI_FRACTION_MODIFIERS
            or token in MARATHI_FRACTION_BASES
            or token in MARATHI_FRACTION_MODIFIERS
        )

    def is_num_token(self, token: str) -> bool:
        """Check if a token represents any Marathi numeric or fractional token."""
        tok = token.strip()
        if tok in {
            "सेकंद",
            "सेकंड",
            "तास",
            "तासात",
            "मिनिट",
            "मिनिटे",
            "मिनिटात",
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
        """Parse a sequence of tokens representing a Marathi fractional expression.

        Examples:
            ['दीड'] -> 1.5
            ['अडीच'] -> 2.5
            ['सव्वा'] -> 1.25
            ['अर्धा'] -> 0.5
            ['पाव'] -> 0.25
            ['पाऊण'] -> 0.75
            ['दीड', 'शे'] -> 150
            ['अडीच', 'शे'] -> 250
            ['सव्वा', 'शे'] -> 125
            ['साडे', 'पाच'] -> 5.5
            ['साडे', 'पाच', 'शे'] -> 550
            ['दीड', 'हजार'] -> 1500
            ['अडीच', 'हजार'] -> 2500
            ['सव्वा', 'हजार'] -> 1250
            ['दीड', 'लाख'] -> 150000
            ['अडीच', 'लाख'] -> 250000
            ['सव्वा', 'लाख'] -> 125000
            ['पावणे', 'पाच', 'शे'] -> 475
            ['पावणे', 'शंभर'] -> 75
            ['पावणे', 'हजार'] -> 750
        """
        if not tokens:
            return None

        n = len(tokens)
        first_tok = tokens[0].strip()

        # Check if the sequence contains any fractional token
        has_frac = any(self.is_fractional_token(t) for t in tokens)
        if not has_frac:
            return None

        # 1. Standalone single fractional token: e.g. ['दीड'], ['अडीच'], ['सव्वा'], ['पाव'], ['अर्धा'], ['पाऊण']
        if n == 1:
            if first_tok in MARATHI_FRACTION_BASES:
                return MARATHI_FRACTION_BASES[first_tok]
            if first_tok in MARATHI_FRACTION_MODIFIERS:
                mod_val = MARATHI_FRACTION_MODIFIERS[first_tok]
                if mod_val > 0:
                    return 1.0 + mod_val if first_tok == "सव्वा" else mod_val
                return None

        # 2. Fixed fraction + Scale: e.g. ['दीड', 'शे'], ['अडीच', 'हजार'], ['सव्वा', 'लाख']
        if first_tok in MARATHI_FRACTION_BASES:
            base_frac = MARATHI_FRACTION_BASES[first_tok]
            rest_tokens = tokens[1:]
            if all(
                t in MARATHI_SCALES or t.lower() in MARATHI_SCALES for t in rest_tokens
            ):
                scale_multiplier = 1
                for t in rest_tokens:
                    tok_scale = (
                        MARATHI_SCALES.get(t) or MARATHI_SCALES.get(t.lower()) or 1
                    )
                    scale_multiplier *= tok_scale
                res = base_frac * scale_multiplier
                return int(res) if res.is_integer() else res

        # 3. Modifier + Scale (e.g. ['पावणे', 'शंभर'] -> 75, ['पावणे', 'शे'] -> 75, ['पावणे', 'हजार'] -> 750)
        if first_tok in ("पावणे",) and n >= 2:
            if all(
                t in MARATHI_SCALES or t.lower() in MARATHI_SCALES for t in tokens[1:]
            ):
                scale_multiplier = 1
                for t in tokens[1:]:
                    tok_scale = (
                        MARATHI_SCALES.get(t) or MARATHI_SCALES.get(t.lower()) or 1
                    )
                    scale_multiplier *= tok_scale
                res = 0.75 * scale_multiplier
                return int(res) if res.is_integer() else res

        # 4. Modifier + Number (e.g. ['साडे', 'पाच'], ['सव्वा', 'दोन'], ['पावणे', 'पाच'])
        #    Optionally followed by scale (e.g. ['साडे', 'पाच', 'शे'])
        if first_tok in MARATHI_FRACTION_MODIFIERS:
            mod_val = MARATHI_FRACTION_MODIFIERS[first_tok]
            num_tokens: list[str] = []
            scale_tokens: list[str] = []
            seen_scale = False

            for t in tokens[1:]:
                if (
                    t in MARATHI_SCALES or t.lower() in MARATHI_SCALES
                ) and not seen_scale:
                    seen_scale = True
                    scale_tokens.append(t)
                elif seen_scale:
                    scale_tokens.append(t)
                elif (
                    t.endswith("शे")
                    and len(t) > 2
                    and (
                        t[:-2] in self._numbers_map
                        or t[:-2].lower() in self._numbers_map
                        or t[:-2] in self._digits_map
                    )
                ):
                    num_tokens.append(t[:-2])
                    scale_tokens.append("शे")
                    seen_scale = True
                else:
                    num_tokens.append(t)

            if num_tokens:
                base_num_int = super().parse_number_tokens(num_tokens)
                if base_num_int > 0:
                    if first_tok == "पावणे":
                        # 'पावणे पाच' = 4.75 (i.e. (5 - 1) + 0.75 = 4.75)
                        combined_val = (base_num_int - 1) + 0.75
                    elif first_tok == "सव्वा":
                        # 'सव्वा दोन' = 2.25, 'सव्वा एक' = 1.25
                        combined_val = float(base_num_int) + 0.25
                    else:
                        # 'साडे पाच' = 5.5
                        combined_val = float(base_num_int) + mod_val

                    if scale_tokens:
                        scale_mult = 1
                        for st in scale_tokens:
                            sc = (
                                MARATHI_SCALES.get(st)
                                or MARATHI_SCALES.get(st.lower())
                                or 1
                            )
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
            - 1000 + 900 ASR century forms: ['1000', 'नऊशे', 'सत्तेचाळीस'] -> 1947
            - 2000 + decade/unit: ['2000', 'सव्वीस'] -> 2026, ['दोन हजार', 'चार'] -> 2004
            - Spoken English years in Marathi: ['नाइन्टीन', 'नाइंटी', 'एट'] -> 1998
            - Tens century pairs: ['ट्वेंटी', 'ट्वेंटी', 'सिक्स'] -> 2026, ['ट्वेंटी', 'टेन'] -> 2010
            - Century + oh/zero: ['नाइन्टीन', 'ओ', 'फोर'] -> 1904, ['ट्वेंटी', 'झिरो', 'फोर'] -> 2004
        """
        clean = [
            t
            for t in tokens
            if t.lower() not in {"and", "अँड", "अँन्ड", "अँण्ड", "एंड", "एन्ड"}
        ]
        if not clean:
            return None

        # 1. Spoken 1000 + 900 patterns: e.g. ['1000', 'नऊशे', 'सत्तेचाळीस'] -> 1947
        if len(clean) >= 2:
            if clean[0] in ("1000", "१०००", "एक हजार", "हजार"):
                if (
                    len(clean) >= 3
                    and clean[1] in ("नऊ", "नऊशे", "९००", "900")
                    and clean[2] in ("शे", "शंभर")
                ):
                    if len(clean) == 3:
                        return 1900
                    rest = super().parse_number_tokens(clean[3:])
                    if isinstance(rest, int) and 0 <= rest <= 99:
                        return 1900 + rest
                elif clean[1] in ("900", "९००", "नऊशे", "नऊ शे"):
                    if len(clean) == 2:
                        return 1900
                    rest = super().parse_number_tokens(clean[2:])
                    if isinstance(rest, int) and 0 <= rest <= 99:
                        return 1900 + rest

        # 2. Spoken 2000 + rest: e.g. ['2000', 'सव्वीस'] -> 2026, ['दोन हजार', 'चार'] -> 2004
        if len(clean) >= 2:
            if clean[0] in (
                "2000",
                "२०००",
                "दोन हजार",
                "दोनहजार",
                "टू थाउजंड",
                "टू थाउजेंड",
            ):
                rest = super().parse_number_tokens(clean[1:])
                if isinstance(rest, int) and 1 <= rest <= 99:
                    return 2000 + rest
            if (
                len(clean) >= 3
                and clean[0] in ("दोन", "टू")
                and clean[1] in ("हजार", "थाउजंड", "थाउजेंड")
            ):
                rest = super().parse_number_tokens(clean[2:])
                if isinstance(rest, int) and 1 <= rest <= 99:
                    return 2000 + rest

        # 3. Two thousand X: e.g. ['two', 'thousand', 'four'] / ['टू', 'थाउजंड', 'फोर'] -> 2004
        if (
            len(clean) >= 3
            and clean[0].lower() in ("two", "टू")
            and clean[1].lower() in ("thousand", "थाउजंड", "थाउजेंड")
        ):
            rest = super().parse_number_tokens(clean[2:])
            if isinstance(rest, int) and 1 <= rest <= 99:
                return 2000 + rest

        # 4. Spoken century pairs in Marathi or English-phonetic:
        # e.g. ['नाइन्टीन', 'नाइंटी', 'एट'] -> 1998, ['ट्वेंटी', 'ट्वेंटी', 'सिक्स'] -> 2026
        # e.g. ['ट्वेंटी', 'ट्वेंटी'] -> 2020, ['ट्वेंटी', 'टेन'] -> 2010
        if len(clean) >= 2:
            c_val = self.parse_word_to_int(clean[0])
            if c_val in (19, 20):
                if len(clean) == 3 and clean[1] in (
                    "zero",
                    "झिरो",
                    "झीरो",
                    "शून्य",
                    "ओ",
                    "oh",
                    "0",
                    "०",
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

        # 1. First check if this is a Marathi fractional expression
        frac_res = self.parse_fractional_expression(tokens)
        if frac_res is not None:
            return frac_res

        # 2. Check for spoken four-digit years
        year_res = self.parse_spoken_year(tokens)
        if year_res is not None:
            return year_res

        # Standard integer parse
        return super().parse_number_tokens(tokens)

    def preprocess(self, text: str) -> str:
        """Preprocess Marathi text before entity detection and tokenization.

        Handles:
            - Native script digits with attached grammatical suffixes
              ('१९४७मध्ये' -> '1947 मध्ये', '१९४७साली' -> '1947 साली', '५ते१०' -> '5 ते 10')
            - Spoken number words with attached grammatical suffixes
              ('एकोणीसशे सत्तेचाळीसमध्ये' -> '1947 मध्ये', 'दहापर्यंत' -> '10 पर्यंत')
            - Inflected number words before postpositions
              ('एकापासून' -> '1 पासून', 'दोनपासून' -> '2 पासून')
            - Expanding compound fraction forms without spaces
              ('साडेतीन' -> 'साडे तीन', 'साडेचार' -> 'साडे चार', 'सव्वादोन' -> 'सव्वा दोन')
            - Expanding compound hundred forms after fraction modifiers:
              'साडे पाचशे' -> 'साडे पाच शे'
            - English number connector 'and' / 'अँड' between numbers
              ('100 and 57' -> '157', '5,500 and 54' -> '5,554', 'वन हंड्रेड अँड फाइव्ह' -> '105')
            - Century + oh/ओ + digit:
              ('नाइन्टीन ओ फोर' -> 'नाइन्टीन झिरो फोर')
            - Cleaning pause-inserted commas in phone/OTP sequences when context is present.
        """
        if not text:
            return text

        boundary_pre = r"(?<![\u0900-\u097f\w])"
        boundary_post = r"(?![\u0900-\u097f\w])"

        # 0a. Convert native digits with attached grammatical suffixes
        def _repl_digits_suf(m: re.Match[str]) -> str:
            d_part = m.group(1)
            suf = m.group(2)
            arabic_d = "".join(self.script_digits.get(ch, ch) for ch in d_part)
            return f"{arabic_d} {suf}"

        text = re.sub(
            boundary_pre
            + r"([0-9\u0966-\u096f]+)(मध्येच|मध्ये|साली|पासून|पर्यंत)"
            + boundary_post,
            _repl_digits_suf,
            text,
        )

        # 0b. Detach spoken number words with attached suffixes (पासून, पर्यंत, मध्येच, मध्ये, साली)
        def _repl_word_suf(m: re.Match[str]) -> str:
            tok = m.group(1)
            for suf in ("मध्येच", "मध्ये", "साली", "पासून", "पर्यंत"):
                if tok.endswith(suf) and len(tok) > len(suf):
                    stem = tok[: -len(suf)]
                    if stem in MARATHI_INFLECTED_STEMS:
                        return f"{MARATHI_INFLECTED_STEMS[stem]} {suf}"
                    if (
                        self.is_num_token(stem)
                        or self.parse_word_to_int(stem) is not None
                        or stem in self._numbers_map
                        or stem.lower() in self._numbers_map
                    ):
                        return f"{stem} {suf}"
            return tok

        text = re.sub(
            boundary_pre + r"([\u0900-\u097f\w]+?)(?=[\s,.]|$)",
            _repl_word_suf,
            text,
        )

        # 1. Expand compound fractions without space
        # e.g. साडेतीन -> साडे तीन, सव्वादोन -> सव्वा दोन, पावणेचार -> पावणे चार
        text = re.sub(
            boundary_pre
            + r"(साडे|सव्वा|पावणे)(दोन|तीन|चार|पाच|सहा|सात|आठ|नऊ|दहा|अकरा|बारा|शंभर|हजार|लाख|कोटी)"
            + boundary_post,
            r"\1 \2",
            text,
        )
        # Expand compound hundreds after fraction modifiers: 'साडे पाचशे' -> 'साडे पाच शे'
        text = re.sub(
            boundary_pre
            + r"(साडे|सव्वा|पावणे)\s+(दोन|तीन|चार|पाच|सहा|सात|आठ|नऊ)शे"
            + boundary_post,
            r"\1 \2 शे",
            text,
        )

        # 2. Century + oh/ओ + digit: e.g. 'नाइन्टीन ओ फोर' -> 'नाइन्टीन झिरो फोर'
        text = re.sub(
            boundary_pre
            + r"(नाइन्टीन|नाइंटीन|ट्वेंटी|ट्वेन्टी|nineteen|twenty)\s+(?:oh|ओ)\s+([A-Za-z\u0900-\u097f]+|\d)"
            + boundary_post,
            r"\1 झिरो \2",
            text,
            flags=re.IGNORECASE,
        )

        # 3. English connector "and" / "अँड" between numbers
        # Normalize English hyphenated numbers (fifty-seven -> fifty seven)
        text = re.sub(
            r"(?i)\b(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-(one|two|three|four|five|six|seven|eight|nine)\b",
            r"\1 \2",
            text,
        )

        # Digits + and/अँड + digits: e.g. 100 and 57 -> 157, 5,500 and 54 -> 5,554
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
            + r"([0-9\u0966-\u096f,]+)\s+(?:and|अँड|अँन्ड|अँण्ड|एंड|एन्ड)\s+([0-9\u0966-\u096f]+)"
            + boundary_post
        )
        text = re.sub(pat_digits, _repl_digit_and, text, flags=re.IGNORECASE)

        # Words + and/अँड + words: e.g. one hundred and five -> one hundred five
        scale_words = (
            r"(?:one\s+hundred|one\s+thousand|two\s+hundred|two\s+thousand|hundred|thousand|"
            r"वन\s+हंड्रेड|वन\s+थाउजंड|वन\s+थाउजेंड|टू\s+हंड्रेड|टू\s+थाउजंड|टू\s+थाउजेंड|"
            r"हंड्रेड|थाउजंड|थाउजेंड|शंभर|हजार)"
        )

        def _repl_word_and(m: re.Match[str]) -> str:
            scale_part = m.group(1)
            rest_part = m.group(2)
            rest_tokens = rest_part.strip().split()
            val_r = super(MarathiLanguage, self).parse_number_tokens(rest_tokens)
            if isinstance(val_r, int):
                if any(
                    k in scale_part.lower()
                    for k in ("thousand", "थाउजंड", "थाउजेंड", "हजार")
                ):
                    if 1 <= val_r < 1000:
                        return f"{scale_part} {rest_part}"
                elif 1 <= val_r < 100:
                    return f"{scale_part} {rest_part}"
            return m.group(0)

        pat_words = (
            boundary_pre
            + rf"({scale_words})\s+(?:and|अँड|अँन्ड|अँण्ड|एंड|एन्ड)\s+([A-Za-z\u0900-\u097f-]+(?:\s+[A-Za-z\u0900-\u097f-]+){{0,2}})"
            + boundary_post
        )
        text = re.sub(pat_words, _repl_word_and, text, flags=re.IGNORECASE)

        # 4. Numeric ranges with 'ते' (including no spaces: ५ते१०, 1ते2, पाचते दहा)
        def _replace_range(m: re.Match[str]) -> str:
            w1, w2 = m.group(1), m.group(2)
            if (self.is_num_token(w1) or w1.isdigit()) and (
                self.is_num_token(w2) or w2.isdigit()
            ):
                return f"{w1} ते {w2}"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"([0-9\u0966-\u096f]+|[\u0900-\u097f\w]+?)(?:-|–)?\s*ते\s*([0-9\u0966-\u096f]+|[\u0900-\u097f\w]+)"
            + boundary_post,
            _replace_range,
            text,
        )

        # 5. Clean pause-inserted commas in phone/OTP sequences when context is present
        phone_otp_match = re.search(
            r"(?:^|[^\w])(फोन|मोबाईल|मोबाइल|नंबर|नम्बर|क्रमांक|संपर्क|दूरध्वनी|टेलिफोन|phone|mobile|contact|telephone|ओटीपी|otp|पिन|पिनकोड|pin|कोड|code)(?:$|[^\w])",
            text,
            re.IGNORECASE,
        )
        if phone_otp_match:
            prefix = text[: phone_otp_match.start()]
            suffix = text[phone_otp_match.start() :]

            for _ in range(5):
                new_suffix = re.sub(
                    r"([0-9\u0966-\u096f]+),\s*([0-9\u0966-\u096f]+)",
                    r"\1 \2",
                    suffix,
                )
                if new_suffix == suffix:
                    break
                suffix = new_suffix

            def _replace_word_comma(m: re.Match[str]) -> str:
                w1, w2 = m.group(1), m.group(2)
                if self.is_num_token(w1) and self.is_num_token(w2):
                    return f"{w1} {w2}"
                return m.group(0)

            for _ in range(12):
                new_suffix = re.sub(
                    r"([\u0900-\u097f\w]+),\s*([\u0900-\u097f\w]+)",
                    _replace_word_comma,
                    suffix,
                )
                if new_suffix == suffix:
                    break
                suffix = new_suffix

            text = prefix + suffix

        return text

    def postprocess(self, text: str) -> str:
        """Postprocess Marathi text for canonical units, temperatures, and spacing.

        Handles:
            - Canonical unit abbreviation:
              '1 kilometer' / '1 km', '5 किलोमीटर' -> '5 km', '1 kिlometer' -> '1 km'
              '5 किलोग्राम' -> '5 kg', '2 kिlogram' -> '2 kg'
              '500 grams' / '५०० ग्रॅम' -> '500 g' (protecting 'ग्रामपंचायत')
              '1 liter' -> '1 L', '2.5 liters' -> '2.5 L'
              '10 मीटर' -> '10 m'
              '20 सेंटीमीटर' -> '20 cm'
              '10 मिलीमीटर' -> '10 mm'
            - Cleaning stray characters on temperature units:
              'मायनस 5 डिग्रीe' -> 'मायनस 5 डिग्री'
              'मायनस 5 अंशe' -> 'मायनस 5 अंश'
        """
        if not text:
            return text

        # 1. Canonical unit abbreviations for kilometers, kilograms, grams, liters, meters, centimeters, millimeters
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:k[\u0900-\u097fi]lometers?|kilometers?|kilometres?|किलोमीटर|किलोमीटर्स|किमी|कि\.मी\.)(?!\w)",
            r"\1 km",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:k[\u0900-\u097fi]lograms?|kilograms?|kilogrammes?|किलोग्राम|किलोग्रॅम|केजी|के\.जी\.)(?!\w)",
            r"\1 kg",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:grams?|gm|gms|ग्रॅम|ग्राम)(?!\s*(?:पंचायत|सेवक|सभा|विकास|देवता|दैवत))(?![A-Za-z\u0900-\u097f])",
            r"\1 g",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:liters?|litres?)(?![A-Za-z\u0900-\u097f])",
            r"\1 L",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:meters?|metres?|मीटर|मीटर्स)(?!\w)",
            r"\1 m",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:centimeters?|centimetres?|सेंटीमीटर|सेंटीमीटर्स|सेमी|से\.मी\.)(?!\w)",
            r"\1 cm",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:millimeters?|millimetres?|मिलीमीटर|मिलीमीटर्स|मिमी|मि\.मी\.)(?!\w)",
            r"\1 mm",
            text,
            flags=re.IGNORECASE,
        )

        # 2. Clean stray ASR character on temperature units
        text = re.sub(r"((?<!\w)-?\d+(?:\.\d+)?\s*(?:डिग्री|डिग्रि|अंश))e\b", r"\1", text)
        text = re.sub(r"((?<!\w)-?\d+(?:\.\d+)?\s*degrees?)e\b", r"\1", text)

        return text
