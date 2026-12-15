"""Tamil language plugin implementation for Indic ITN."""

import re
from typing import Any

from indic_itn.languages.base import BaseLanguage

TAMIL_FRACTION_BASES: dict[str, float] = {
    "கால்": 0.25,
    "அரை": 0.5,
    "முக்கால்": 0.75,
    "ஒன்றரை": 1.5,
    "இரண்டரை": 2.5,
    "ரெண்டரை": 2.5,
    "மூன்றரை": 3.5,
    "மூணரை": 3.5,
    "நாலரை": 4.5,
    "நான்கரை": 4.5,
    "ஐந்தரை": 5.5,
    "அஞ்சரை": 5.5,
    "ஆறரை": 6.5,
    "ஏழரை": 7.5,
    "எட்டரை": 8.5,
    "ஒன்பதரை": 9.5,
    "பத்தரை": 10.5,
}

TAMIL_FRACTION_STANDALONE: dict[str, str] = {
    "கால்": "1/4",
    "அரை": "1/2",
    "முக்கால்": "3/4",
}

ENGLISH_FRACTION_MAP: dict[str, str] = {
    "one half": "1/2",
    "a half": "1/2",
    "half": "1/2",
    "one quarter": "1/4",
    "a quarter": "1/4",
    "three quarters": "3/4",
}

TAMIL_SCALES: dict[str, int] = {
    "நூறு": 100,
    "நூற்று": 100,
    "நூறுகள்": 100,
    "நூத்தி": 100,
    "hundred": 100,
    "hundreds": 100,
    "ஆயிரம்": 1000,
    "ஆயிரத்து": 1000,
    "ஆயிரத்தி": 1000,
    "thousand": 1000,
    "thousands": 1000,
    "k": 1000,
    "லட்சம்": 100000,
    "லட்சத்து": 100000,
    "லட்சத்தி": 100000,
    "லட்சங்கள்": 100000,
    "இலட்சம்": 100000,
    "lakh": 100000,
    "lakhs": 100000,
    "lac": 100000,
    "lacs": 100000,
    "million": 1000000,
    "millions": 1000000,
    "கோடி": 10000000,
    "கோடிகள்": 10000000,
    "கோடியே": 10000000,
    "crore": 10000000,
    "crores": 10000000,
    "billion": 1000000000,
}

TAMIL_PROTECTED_PROSE_WORDS: set[str] = {
    "போர்",  # war / battle (e.g. முதலாம் உலகப் போர்)
    "வான்",  # sky / heaven (e.g. நீல வான், வான் மழை)
    "திரி",  # lamp wick / twist (e.g. விளக்கின் திரி)
    "தென்",  # south / southern (e.g. தென் சென்னை, தென் இந்தியா)
    "பார்ட்டி",  # party (e.g. பிறந்தநாள் பார்ட்டி)
    "து",  # grammatical suffix / particle
}


class TamilLanguage(BaseLanguage):
    """Tamil language plugin for Tamil script and spoken Tamil."""

    def __init__(self) -> None:
        """Initialize Tamil language plugin."""
        super().__init__(lang_code="ta")

    def is_num_token(self, token: str) -> bool:
        """Check if a token represents any numeric token in Tamil."""
        clean = token.strip()
        if (
            clean in TAMIL_PROTECTED_PROSE_WORDS
            or clean.lower() in TAMIL_PROTECTED_PROSE_WORDS
        ):
            return False
        return super().is_num_token(token)

    def parse_word_to_int(self, word: str) -> int | None:
        """Parse a single word token into an integer if recognized."""
        clean = word.strip()
        if (
            clean in TAMIL_PROTECTED_PROSE_WORDS
            or clean.lower() in TAMIL_PROTECTED_PROSE_WORDS
        ):
            return None
        return super().parse_word_to_int(word)

    def is_fractional_token(self, token: str) -> bool:
        """Check if a token represents a Tamil or English fraction."""
        t = token.strip().lower()
        return (
            t in TAMIL_FRACTION_BASES
            or t in TAMIL_FRACTION_STANDALONE
            or t
            in {
                "half",
                "halves",
                "quarter",
                "quarters",
                "third",
                "thirds",
                "one half",
                "three quarters",
            }
        )

    def parse_fractional_expression(self, tokens: list[str]) -> Any | None:
        """Parse spoken Tamil/English fraction expressions."""
        if not tokens:
            return None

        clean_lower = " ".join(t.lower() for t in tokens)
        if clean_lower in ENGLISH_FRACTION_MAP:
            return ENGLISH_FRACTION_MAP[clean_lower]

        clean_text = " ".join(tokens)
        if clean_text in TAMIL_FRACTION_STANDALONE:
            return TAMIL_FRACTION_STANDALONE[clean_text]

        if clean_text in TAMIL_FRACTION_BASES:
            return TAMIL_FRACTION_BASES[clean_text]

        # Check fractional base + scale: e.g. ['அரை', 'லட்சம்'] -> 50000, ['ஒன்றரை', 'கோடி'] -> 15000000
        if len(tokens) >= 2:
            first_w = tokens[0]
            if first_w in TAMIL_FRACTION_BASES:
                base_val = TAMIL_FRACTION_BASES[first_w]
                rest_tok = tokens[1].lower()
                if rest_tok in TAMIL_SCALES:
                    mult = TAMIL_SCALES[rest_tok]
                    total = int(base_val * mult)
                    if len(tokens) == 2:
                        return total
                    rest_val = super().parse_number_tokens(tokens[2:])
                    return total + rest_val

        return None

    def parse_spoken_year(self, tokens: list[str]) -> int | None:
        """Parse colloquial spoken years into four-digit years."""
        clean = [t for t in tokens if t.lower() != "and"]
        if not clean:
            return None

        # Two thousand four -> 2004
        if (
            len(clean) == 3
            and clean[0].lower() in ("two", "டூ", "இரண்டு", "ரெண்டு")
            and clean[1].lower() in ("thousand", "thousands", "ஆயிரம்", "தௌசண்ட்", "தௌசன்ட்")
        ):
            last_val = self.parse_word_to_int(clean[2])
            if last_val is not None and 1 <= last_val <= 99:
                return 2000 + last_val

        if len(clean) >= 2:
            if len(clean) == 3 and clean[1].lower() in {
                "oh",
                "zero",
                "0",
                "பூஜ்யம்",
                "ஜீரோ",
            }:
                c_val = super().parse_number_tokens([clean[0]])
                d_val = super().parse_number_tokens([clean[2]])
                if 10 <= c_val <= 99 and 0 <= d_val <= 9:
                    return c_val * 100 + d_val

            for split in range(1, len(clean)):
                c_part = clean[:split]
                d_part = clean[split:]
                c_val = super().parse_number_tokens(c_part)
                d_val = super().parse_number_tokens(d_part)
                if c_val in (19, 20) and 10 <= d_val <= 99:
                    return c_val * 100 + d_val
                if 10 <= c_val <= 99 and 10 <= d_val <= 99:
                    if 19 <= c_val <= 20:
                        return c_val * 100 + d_val

        return None

    def parse_number_tokens(self, tokens: list[str]) -> Any:
        """Parse spoken Tamil/English number tokens into an integer, fraction, or formatted sequence."""
        if not tokens:
            return 0

        # 1. Fractions
        frac = self.parse_fractional_expression(tokens)
        if frac is not None:
            return frac

        # 2. Spoken years
        year = self.parse_spoken_year(tokens)
        if year is not None:
            return year

        # 3. Check for ambiguous / non-composable sequences (e.g. 'நைன்ட்டி நைன்ட்டி 2004')
        # Two consecutive tens (e.g. 90 and 90) cannot form an additive cardinal number.
        # Or tens followed by a 4-digit number.
        if len(tokens) >= 2:
            parsed_vals = [self.parse_word_to_int(t) for t in tokens]
            int_vals: list[int] = [v for v in parsed_vals if v is not None]
            if len(int_vals) == len(tokens):
                has_incompatible_tens = False
                for idx in range(len(int_vals) - 1):
                    v1, v2 = int_vals[idx], int_vals[idx + 1]
                    # Two tens in a row: e.g. 90 and 90, 80 and 80, 20 and 30
                    if (
                        10 <= v1 <= 99
                        and v1 % 10 == 0
                        and 10 <= v2 <= 99
                        and v2 % 10 == 0
                    ):
                        has_incompatible_tens = True
                        break
                    # Tens followed by a large cardinal >= 1000 without multiplier
                    if (
                        10 <= v1 <= 99
                        and v2 >= 1000
                        and tokens[idx + 1].lower() not in self._multipliers_map
                    ):
                        has_incompatible_tens = True
                        break

                if has_incompatible_tens:
                    # Do not blindly sum into invalid cardinal (e.g. 2184)
                    # Normalize each element cleanly without guessing
                    return " ".join(str(v) for v in int_vals)

        # 4. Multi-digit non-additive sequence (e.g. '9 8 7 6 5 4 3 2 1 0' -> '9876543210')
        if len(tokens) >= 3 and all(t.isdigit() for t in tokens):
            return "".join(tokens)

        # 5. Fallback to standard BaseLanguage parser
        return super().parse_number_tokens(tokens)

    def preprocess(self, text: str) -> str:
        """Preprocess Tamil text before entity detection and tokenization.

        Handles:
            - Spoken clock time expressions: [Hour] [Minute] -> H:MM
              e.g. 'ஐந்து முப்பது' -> '5:30', 'பத்து பதினைந்து' -> '10:15',
                   'டென் ஃபிப்டீன்' -> '10:15', 'ட்வெல்வ் தர்ட்டி' -> '12:30'
            - Duration phrases with 'மணி நேரம்': e.g. 'இரண்டு மணி நேரம்' -> '2 மணி நேரம்'
            - Duration phrases with 'நிமிடம்' / 'வினாடி': e.g. 'பதினைந்து நிமிடம்' -> '15 நிமிடம்'
        """
        if not text:
            return text

        # 0. Contextual 'ஒரு' before scale/multiplier/currency
        text = re.sub(
            r"(?<![\u0B80-\u0BFF\w])ஒரு\s+(லட்சம்|லட்சத்து|லட்சத்தி|இலட்சம்|கோடி|கோடியே|ஆயிரம்|ஆயிரத்து|ஆயிரத்தி|நூறு|நூற்று|நூற்றி|ரூபாய்|ரூபாய்க்கு)(?![\u0B80-\u0BFF\w])",
            r"1 \1",
            text,
        )

        # 1. Duration with 'மணி நேரம்': preserve as duration instead of clock time
        def _repl_duration_hours(m: re.Match[str]) -> str:
            w = m.group(1).strip()
            val = self.parse_word_to_int(w)
            if val is not None:
                return f"{val} __TAMIL_DUR_HOURS__"
            return m.group(0)

        num_words_pat = (
            r"ஒன்று|ஒரு|ஒன்னு|இரண்டு|ரெண்டு|மூன்று|மூணு|நான்கு|நாலு|ஐந்து|அஞ்சு|"
            r"ஆறு|ஏழு|எட்டு|ஒன்பது|பத்து|பதினொன்று|பன்னிரண்டு|twenty|one|two|three|four|five|"
            r"six|seven|eight|nine|ten|eleven|twelve|\d+"
        )
        text = re.sub(
            rf"(?<![\u0B80-\u0BFF\w])({num_words_pat})\s+மணி\s+நேரம்(?![\u0B80-\u0BFF\w])",
            _repl_duration_hours,
            text,
            flags=re.IGNORECASE,
        )

        # 2. Duration with 'நிமிடம் / நிமிடங்கள்': e.g. 'பதினைந்து நிமிடம்' -> '15 நிமிடம்'
        def _repl_duration_mins(m: re.Match[str]) -> str:
            w = m.group(1).strip()
            unit = m.group(2)
            val = self.parse_word_to_int(w)
            if val is not None:
                return f"{val} {unit}"
            return m.group(0)

        dur_min_words = (
            r"பதினைந்து|பதினஞ்சு|பதினஞ்சி|முப்பது|நாற்பத்தைந்து|இருபது|பத்து|ஐந்து|அஞ்சு|\d+"
        )
        text = re.sub(
            rf"(?<![\u0B80-\u0BFF\w])({dur_min_words})\s+(நிமிடம்|நிமிடங்கள்|வினாடி|வினாடிகள்)(?![\u0B80-\u0BFF\w])",
            _repl_duration_mins,
            text,
        )

        # 3. Spoken time expressions: [Hour 1..12] [Minute 10..59] without period marker
        spoken_hours = {
            "ஒன்று": 1,
            "ஒரு": 1,
            "ஒன்னு": 1,
            "இரண்டு": 2,
            "ரெண்டு": 2,
            "மூன்று": 3,
            "மூணு": 3,
            "நான்கு": 4,
            "நாலு": 4,
            "ஐந்து": 5,
            "அஞ்சு": 5,
            "ஆறு": 6,
            "ஏழு": 7,
            "எட்டு": 8,
            "ஒன்பது": 9,
            "பத்து": 10,
            "பதினொன்று": 11,
            "பன்னிரண்டு": 12,
            "ஒன்": 1,
            "டூ": 2,
            "த்ரீ": 3,
            "திரீ": 3,
            "ஃபோர்": 4,
            "ஃபைவ்": 5,
            "பைவ்": 5,
            "சிக்ஸ்": 6,
            "செவன்": 7,
            "எயிட்": 8,
            "எய்ட்": 8,
            "நைன்": 9,
            "டென்": 10,
            "இலெவன்": 11,
            "ட்வெல்வ்": 12,
            "டுவெல்வ்": 12,
        }
        spoken_minutes = {
            "பத்து": 10,
            "பதினைந்து": 15,
            "பதினஞ்சு": 15,
            "பதினஞ்சி": 15,
            "இருபது": 20,
            "இருபத்தைந்து": 25,
            "இருபத்தஞ்சி": 25,
            "இருபத்தஞ்சு": 25,
            "முப்பது": 30,
            "முப்பத்தைந்து": 35,
            "முப்பத்தஞ்சு": 35,
            "முப்பத்தஞ்சி": 35,
            "நாற்பது": 40,
            "நாற்பத்தைந்து": 45,
            "நாற்பத்தஞ்சி": 45,
            "நாற்பத்தஞ்சு": 45,
            "ஐம்பது": 50,
            "ஐம்பத்தைந்து": 55,
            "ஐம்பத்தஞ்சி": 55,
            "ஃபிப்டீன்": 15,
            "பிப்டீன்": 15,
            "ட்வென்டி": 20,
            "ட்வெண்டி": 20,
            "தர்ட்டி": 30,
            "தேர்ட்டி": 30,
            "ஃபோர்ட்டி": 40,
            "ஃபார்ட்டி": 40,
            "ஃபிஃப்டி": 50,
            "ஃபிப்டி": 50,
        }
        h_pat = "|".join(re.escape(k) for k in spoken_hours.keys())
        m_pat = "|".join(re.escape(k) for k in spoken_minutes.keys())
        period_map = {
            "பிஎம்": "pm",
            "ஏஎம்": "am",
            "pm": "pm",
            "am": "am",
            "PM": "pm",
            "AM": "am",
        }

        def _repl_spoken_time(m: re.Match[str]) -> str:
            h_str = m.group(1)
            m_str = m.group(2)
            h_val = spoken_hours.get(h_str)
            m_val = spoken_minutes.get(m_str)
            period = m.group(3)
            if h_val is not None and m_val is not None:
                if period:
                    p_norm = period_map.get(period, period.lower())
                    return f"{h_val}:{m_val:02d} {p_norm}"
                return f"{h_val}:{m_val:02d}"
            return m.group(0)

        text = re.sub(
            rf"(?<![\u0B80-\u0BFF\w])({h_pat})\s+({m_pat})(?:\s+(பிஎம்|ஏஎம்|am|pm|AM|PM))?(?![\u0B80-\u0BFF\w])",
            _repl_spoken_time,
            text,
        )

        # 4. Protect date range connector 'முதல்' after a month name from being swallowed as an ordinal/year
        months_pat = (
            r"(?:ஜனவரி|பிப்ரவரி|மார்ச்|ஏப்ரல்|மே|ஜூன்|ஜூலை|ஆகஸ்ட்|செப்டம்பர்|அக்டோபர்|நவம்பர்|டிசம்பர்|"
            r"சித்திரை|வைகாசி|ஆனி|ஆடி|ஆவணி|புரட்டாசி|ஐப்பசி|கார்த்திகை|கார்திகை|மார்கழி|தை|மாசி|பங்குனி)"
        )
        text = re.sub(rf"({months_pat})\s+முதல்(?=\s|$)", r"\1 __TAMIL_MUDHAL__", text)

        return text

    def postprocess(self, text: str) -> str:
        """Postprocess Tamil text after entity normalization."""
        if not text:
            return text
        text = text.replace("__TAMIL_DUR_HOURS__", "மணி நேரம்")
        text = text.replace("__TAMIL_MUDHAL__", "முதல்")
        return text
