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
        if tok in self._digits_map or tok.lower() in self._digits_map:
            return True
        if tok in self._numbers_map or tok.lower() in self._numbers_map:
            return True
        if tok in self._multipliers_map or tok.lower() in self._multipliers_map:
            return True
        res = self.cross_script_resolver.resolve(tok)
        return res.numeric_value is not None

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

    def preprocess(self, text: str) -> str:
        """Preprocess Odia text before entity detection and tokenization.

        Handles:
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
            - Ranges with postposition '-ରୁ' between numeric endpoints (validated against prose):
              'ପାଞ୍ଚରୁ ଦଶ' -> 'ପାଞ୍ଚ ରୁ ଦଶ'
              '୫ରୁ ୧୦' -> '୫ ରୁ ୧୦'
            - Phone/OTP pause comma cleaning with context.
        """
        if not text:
            return text

        boundary_pre = r"(?<![\u0b00-\u0b7f\w])"
        boundary_post = r"(?![\u0b00-\u0b7f\w])"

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
                tok in self._numbers_map
                or tok.lower() in self._numbers_map
                or tok in ODIA_FRACTION_BASES
                or tok in ODIA_FRACTION_MODIFIERS
            ):
                return tok
            for s in ("ରେ", "କୁ", "ର"):
                if tok.endswith(s):
                    stem = tok[: -len(s)]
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

        # 2. Clock times: number + ta before hour connectors (ବାଜି, ବାଜିକି, ବାଜିଲା, ବାଜିଛି)
        text = re.sub(
            boundary_pre
            + r"([0-9\u0b66-\u0b6f]+|[\u0b00-\u0b7f\w]+?)ଟା\s+(ବାଜି|ବାଜିକି|ବାଜିଲା|ବାଜିଛି)"
            + boundary_post,
            r"\1 \2",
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

        return text
