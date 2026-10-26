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

    def parse_number_tokens(self, tokens: list[str]) -> Any:
        """Parse a list of spoken number/fraction tokens into an int or float."""
        if not tokens:
            return 0

        # First check if this is an Odia fractional expression
        frac_res = self.parse_fractional_expression(tokens)
        if frac_res is not None:
            return frac_res

        # Standard integer parse
        return super().parse_number_tokens(tokens)

    def preprocess(self, text: str) -> str:
        """Preprocess Odia text before entity detection and tokenization.

        Handles:
            - Standalone half-hour and quarter-hour clock times ending with '-ଟା':
              'ଦେଢ଼ଟା' / 'ଦେଢଟା' -> 'ଦେଢ଼ ବାଜିଛି'
              'ଅଢ଼େଇଟା' / 'ଅଢେଇଟା' -> 'ଅଢ଼େଇ ବାଜିଛି'
              'ସାଢ଼େ ପାଞ୍ଚଟା' -> 'ସାଢ଼େ ପାଞ୍ଚ ବାଜିଛି'
              'ସବା ପାଞ୍ଚଟା' -> 'ସବା ପାଞ୍ଚ ବାଜିଛି'
              'ପୌଣେ ଛଅଟା' -> 'ପୌଣେ ଛଅ ବାଜିଛି'
            - Clock time with classifier '-ଟା' before time verbs (ବାଜି, ବାଜିକି, ବାଜିଲା, ବାଜିଛି):
              'ପାଞ୍ଚଟା ବାଜି ତିରିଶ ମିନିଟ' -> 'ପାଞ୍ଚ ବାଜି ତିରିଶ ମିନିଟ'
            - Ranges with postposition '-ରୁ' between numeric endpoints:
              'ପାଞ୍ଚରୁ ଦଶ' -> 'ପାଞ୍ଚ ରୁ ଦଶ'
              '୫ରୁ ୧୦' -> '୫ ରୁ ୧୦'
        """
        if not text:
            return text

        boundary_pre = r"(?<![\u0b00-\u0b7f\w])"
        boundary_post = r"(?![\u0b00-\u0b7f\w])"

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

        # 3. Numeric ranges: number + -ରୁ + number
        text = re.sub(
            boundary_pre
            + r"([0-9\u0b66-\u0b6f]+|[\u0b00-\u0b7f\w]+?)ରୁ\s+([0-9\u0b66-\u0b6f]+|[\u0b00-\u0b7f\w]+)"
            + boundary_post,
            r"\1 ରୁ \2",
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
        """Postprocess Odia text for canonical units, temperatures, and spacing.

        Handles:
            - Canonical unit abbreviation:
              '1 kilometer' / '1 km', '5 କିଲୋମିଟର' -> '5 km'
              '5 କିଲୋଗ୍ରାମ' -> '5 kg'
              '10 ମିଟର' -> '10 m'
              '20 ସେଣ୍ଟିମିଟର' -> '20 cm'
              '10 ମିଲିମିଟର' -> '10 mm'
            - Cleaning stray characters on temperature units:
              'ମାଇନସ 5 ଡିଗ୍ରୀe' -> 'ମାଇନସ 5 ଡିଗ୍ରୀ'
        """
        if not text:
            return text

        # 1. Canonical unit abbreviations for kilometers, kilograms, meters, centimeters, millimeters
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:k[\u0b00-\u0b7fi]lometers?|kilometers?|kilometres?|କିଲୋମିଟର|କିଲୋମିଟର୍|କିମି)(?!\w)",
            r"\1 km",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:kilograms?|କିଲୋଗ୍ରାମ|କିଲୋଗ୍ରାମ୍|କେଜି)(?!\w)",
            r"\1 kg",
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
