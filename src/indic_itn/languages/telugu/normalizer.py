"""Telugu language plugin implementation for Indic ITN."""

import re
from typing import Any

from indic_itn.languages.base import BaseLanguage


class TeluguLanguage(BaseLanguage):
    """Telugu language plugin for Telugu script and spoken Telugu."""

    def __init__(self) -> None:
        """Initialize Telugu language plugin."""
        super().__init__(lang_code="te")

    def parse_number_tokens(self, tokens: list[str]) -> Any:
        """Parse a list of spoken Telugu number tokens into an integer or safe string.

        Handles:
            - Ambiguous/invalid large multiplier combinations like ['3004', 'వందలు'] -> '3004 వందలు'
            - Valid hundred combinations like ['15', 'వందలు'] -> 1500, ['3', 'వందలు'] -> 300
            - Spoken four-digit year expressions:
                e.g., ['పంతొమ్మిది', 'తొంభై', 'ఎనిమిది'] -> 1998,
                      ['పంతొమ్మిద', 'తొంభై', 'ఎనిమిది'] -> 1998,
                      ['పంతొమ్మిది', 'తొంబై', 'ఎనిమిది'] -> 1998,
                      ['19', '98'] -> 1998,
                      ['ఇరవై', 'ఇరవై', 'నాలుగు'] -> 2024
            - General number tokens via super().parse_number_tokens()
        """
        if not tokens:
            return 0

        # Check for [count, 'వందలు'] or [count, 'hundreds']
        if len(tokens) == 2 and tokens[1] in ("వందలు", "hundreds"):
            val = self.parse_word_to_int(tokens[0])
            if val is not None:
                if val < 100:
                    return val * 100
                # Ambiguous / invalid count of hundreds (e.g. 3004 వందలు) -> preserve safely
                return " ".join(tokens)

        # Spoken four-digit century years: e.g. [19, 98] -> 1998, [19, 90, 8] -> 1998, [20, 24] -> 2024
        if len(tokens) >= 2:
            first_val = self.parse_word_to_int(tokens[0])
            if first_val in (19, 20):
                rest_val = super().parse_number_tokens(tokens[1:])
                if isinstance(rest_val, int) and 10 <= rest_val <= 99:
                    return first_val * 100 + rest_val

        return super().parse_number_tokens(tokens)

    def preprocess(self, text: str) -> str:
        """Preprocess Telugu text before entity detection and tokenization.

        Handles:
            - Normalizing candidate ASR number-five variants ('అఐదు', 'యిదు') to standard 'ఐదు'
            - Hybrid ASR year transcripts (e.g., 'పంతొమ్మిద తొంభై 8లో' -> '1998 లో')
            - Spoken years with partial numeric transcript (e.g., '2000 3లో' -> '2000 3 __TELO__')
            - Spoken colloquial time expressions (e.g., 'పదీ పదికి' -> '10:10 కి')
            - Spoken Telugu number words with attached locative suffix 'లో'
              (e.g., 'మూడులో' -> 'మూడు __TELO__', 'ఒకటిలో' -> 'ఒకటి __TELO__')
              while preserving 4-digit numeric years like '2003లో', '1998లో', '2000లో', '2025లో'.
        """
        if not text:
            return text

        # 1. Candidate ASR variants for number 5
        text = re.sub(
            r"(?<![\u0C00-\u0C7F\w])(అఐదు|యిదు)(?![\u0C00-\u0C7F\w])", "ఐదు", text
        )

        # 2. Hybrid ASR year transcripts: e.g. "పంతొమ్మిద తొంభై 8లో" -> "1998 లో"
        def _normalize_hybrid_year_lo(match: re.Match[str]) -> str:
            d_val = int(match.group(3))
            tens_str = match.group(2)
            tens_map = {
                "తొంభై": 90,
                "తొంబై": 90,
                "ఎనభై": 80,
                "డెబ్బై": 70,
                "దెబ్బై": 70,
                "అరవై": 60,
                "యాభై": 50,
            }
            tens_val = tens_map.get(tens_str, 90)
            year = 1900 + tens_val + d_val
            return f"{year} లో"

        text = re.sub(
            r"(?<![\u0C00-\u0C7F\w])(పంతొమ్మిద|పంతొమ్మిది|19)\s+(తొంభై|తొంబై|ఎనభై|డెబ్బై|దెబ్బై|అరవై|యాభై)\s+(\d{1,2})\s*లో(?![\u0C00-\u0C7F\w])",
            _normalize_hybrid_year_lo,
            text,
        )

        # 3. Spoken years with partial numeric transcript: e.g. "2000 3లో" -> "2000 3 __TELO__"
        text = re.sub(
            r"\b(\d{4})\s+(\d{1,2})లో(?![\u0C00-\u0C7F\w])",
            r"\1 \2 __TELO__",
            text,
        )

        # 4. Spoken colloquial Telugu time expressions: e.g. "పదీ పదికి" -> "10:10 కి"
        # [Hour-elongated] [Minute]కి
        hours_map = {
            "ఒకటీ": 1,
            "రెండూ": 2,
            "మూడూ": 3,
            "నాలుగూ": 4,
            "ఐదీ": 5,
            "ఆరూ": 6,
            "ఏడీ": 7,
            "ఎనిమిదీ": 8,
            "తొమ్మిదీ": 9,
            "పదీ": 10,
            "పదకొండూ": 11,
            "పన్నెండూ": 12,
        }
        minutes_map = {
            "ఐదు": 5,
            "అయిదు": 5,
            "పది": 10,
            "పదిహేను": 15,
            "ఇరవై": 20,
            "ఇరవై ఐదు": 25,
            "ఇరవై అయిదు": 25,
            "ఇరవైఐదు": 25,
            "ముప్పై": 30,
            "ముప్పై ఐదు": 35,
            "ముప్పై అయిదు": 35,
            "ముప్పైఐదు": 35,
            "నలభై": 40,
            "నలభై ఐదు": 45,
            "నలభై అయిదు": 45,
            "నలభైఐదు": 45,
            "యాభై": 50,
            "యాభై ఐదు": 55,
            "యాభై అయిదు": 55,
            "యాభైఐదు": 55,
        }
        elongated_hours = "ఒకటీ|రెండూ|మూడూ|నాలుగూ|ఐదీ|ఆరూ|ఏడీ|ఎనిమిదీ|తొమ్మిదీ|పదీ|పదకొండూ|పన్నెండూ"
        minutes_pat = (
            "ఇరవై\\s*(?:ఐదు|అయిదు)|ముప్పై\\s*(?:ఐదు|అయిదు)|"
            "నలభై\\s*(?:ఐదు|అయిదు)|యాభై\\s*(?:ఐదు|అయిదు)|"
            "పది|ఇరవై|ముప్పై|నలభై|యాభై|ఐదు|అయిదు|పదిహేను"
        )

        def _repl_spoken_time(m: re.Match[str]) -> str:
            h = hours_map[m.group(1)]
            m_clean = re.sub(r"\s+", " ", m.group(2))
            mins = minutes_map.get(m_clean, 0)
            return f"{h}:{mins:02d} కి"

        text = re.sub(
            rf"(?<![\u0C00-\u0C7F\w])({elongated_hours})\s+({minutes_pat})కి(?![\u0C00-\u0C7F\w])",
            _repl_spoken_time,
            text,
        )

        # 5. Spoken Telugu word numbers ending in bound locative suffix 'లో'
        # e.g., 'మూడులో' -> 'మూడు __TELO__', 'ఒకటిలో' -> 'ఒకటి __TELO__'
        def _detach_num_lo(match: re.Match[str]) -> str:
            stem = match.group(1)
            if (
                self.is_num_token(stem)
                or stem in self._numbers_map
                or stem in self._digits_map
            ):
                return f"{stem} __TELO__"
            return match.group(0)

        text = re.sub(
            r"(?<![\u0C00-\u0C7F\w])([\u0C00-\u0C7F]+)లో(?![\u0C00-\u0C7F\w])",
            _detach_num_lo,
            text,
        )

        return text

    def postprocess(self, text: str) -> str:
        """Postprocess Telugu text after entity normalization.

        Re-attaches the Telugu locative suffix 'లో' to normalized numerals.
        """
        if not text:
            return text

        # Re-attach 'లో' to the normalized number digits: e.g. "2003 __TELO__" -> "2003లో"
        text = re.sub(r"(\d+)\s*__TELO__", r"\1లో", text)

        # If __TELO__ remains for any un-normalized word, restore 'లో'
        text = re.sub(r"\s*__TELO__", "లో", text)

        return text
