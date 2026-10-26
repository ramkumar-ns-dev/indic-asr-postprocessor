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

    def parse_number_tokens(self, tokens: list[str]) -> Any:
        """Parse a list of spoken number/fraction tokens into an int or float."""
        if not tokens:
            return 0

        # First check if this is a Marathi fractional expression
        frac_res = self.parse_fractional_expression(tokens)
        if frac_res is not None:
            return frac_res

        # Standard integer parse
        return super().parse_number_tokens(tokens)

    def preprocess(self, text: str) -> str:
        """Preprocess Marathi text before entity detection and tokenization.

        Handles:
            - Expanding compound hundred forms after fraction modifiers:
              'साडे पाचशे' -> 'साडे पाच शे'
              'पावणे पाचशे' -> 'पावणे पाच शे'
              'सव्वा पाचशे' -> 'सव्वा पाच शे'
            - Cleaning pause-inserted commas in phone/OTP sequences when context is present.
        """
        if not text:
            return text

        boundary_pre = r"(?<![\u0900-\u097f\w])"
        boundary_post = r"(?![\u0900-\u097f\w])"

        # 1. Expand compound hundreds after fraction modifiers
        text = re.sub(
            boundary_pre
            + r"(साडे|सव्वा|पावणे)\s+(दोन|तीन|चार|पाच|सहा|सात|आठ|नऊ)शे"
            + boundary_post,
            r"\1 \2 शे",
            text,
        )

        # 2. Numeric ranges with 'ते' (e.g. 'पाचते दहा' -> 'पाच ते दहा', '५ते १०' -> '५ ते १०')
        def _replace_range(m: re.Match[str]) -> str:
            w1, w2 = m.group(1), m.group(2)
            if (self.is_num_token(w1) or w1.isdigit()) and (
                self.is_num_token(w2) or w2.isdigit()
            ):
                return f"{w1} ते {w2}"
            return m.group(0)

        text = re.sub(
            boundary_pre
            + r"([0-9\u0966-\u096f]+|[\u0900-\u097f\w]+?)(?:-|–)?ते\s+([0-9\u0966-\u096f]+|[\u0900-\u097f\w]+)"
            + boundary_post,
            _replace_range,
            text,
        )

        # 3. Clean pause-inserted commas in phone/OTP sequences when context is present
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
              '1 kilometer' / '1 km', '5 किलोमीटर' -> '5 km'
              '5 किलोग्राम' -> '5 kg'
              '10 मीटर' -> '10 m'
              '20 सेंटीमीटर' -> '20 cm'
              '10 मिलीमीटर' -> '10 mm'
            - Cleaning stray characters on temperature units:
              'मायनस 5 डिग्रीe' -> 'मायनस 5 डिग्री'
        """
        if not text:
            return text

        # 1. Canonical unit abbreviations for kilometers, kilograms, meters, centimeters, millimeters
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:kilometers?|kilometres?|किलोमीटर|किलोमीटर्स|किमी|कि\.मी\.)(?!\w)",
            r"\1 km",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"((?<!\w)-?\d+(?:\.\d+)?)\s*(?:kilograms?|किलोग्राम|किलोग्रॅम|केजी|के\.जी\.)(?!\w)",
            r"\1 kg",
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
        text = re.sub(r"((?<!\w)-?\d+(?:\.\d+)?\s*(?:डिग्री|डिग्रि))e\b", r"\1", text)
        text = re.sub(r"((?<!\w)-?\d+(?:\.\d+)?\s*degrees?)e\b", r"\1", text)

        return text
