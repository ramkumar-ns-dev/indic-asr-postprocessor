"""Parser for time entities in Indic languages (Hindi, Telugu, etc.)."""

from indic_itn.base import Entity
from indic_itn.loader import load_resource
from indic_itn.parsers.base import BaseParser
from indic_itn.parsers.number import NumberParser
from indic_itn.tokenizer import IndicTokenizer


class TimeParser(BaseParser):
    """Parser to format spoken time expressions into HH:MM format."""

    def __init__(self, lang: str = "hi") -> None:
        """Initializes TimeParser by loading helper tools and language keywords.

        Args:
            lang: Language code ("hi", "te", etc.). Defaults to "hi".
        """
        self.lang = lang
        self._tokenizer = IndicTokenizer(lang=lang)
        self._number_parser = NumberParser(lang=lang)

        keywords_res = load_resource(lang, "keywords")
        time_kw = keywords_res.get("time", {})
        self._modifiers: dict[str, int] = time_kw.get("modifiers", {})
        self._period_words = set(time_kw.get("period_words", []))
        self._unit_words = set(time_kw.get("unit_words", []))
        self._hour_markers = set(time_kw.get("hour_connectors", []))
        self._period_singles = set(time_kw.get("period_singles", []))
        self._period_pairs = [(p[0], p[1]) for p in time_kw.get("period_pairs", [])]

    @property
    def entity_type(self) -> str:
        """The entity type this parser handles.

        Returns:
            The string "time".
        """
        return "time"

    def parse(self, entity: Entity) -> str:
        """Parse spoken time to standard format.

        Args:
            entity: The detected time Entity.

        Returns:
            The normalized time string.
        """
        import re

        numeric_time_pattern = re.compile(
            r"^\d{1,2}:\d{2}(?::\d{2})?\s*(?:am|pm|AM|PM)?$"
        )
        if numeric_time_pattern.match(entity.text.strip()):
            m = re.match(
                r"^(\d{1,2}:\d{2}(?::\d{2})?)\s*([a-zA-Z.]+)?$",
                entity.text.strip(),
            )
            if m:
                t_part = m.group(1)
                p_part = m.group(2)
                if p_part:
                    return f"{t_part} {p_part}"
                return t_part
            return entity.text.strip()

        tokens = [t.text for t in self._tokenizer.tokenize(entity.text)]

        # Extract period word if any (handling 1, 2, or 4 tokens)
        period_word = None
        period_is_prefix = False
        period_idx = -1
        period_tokens_count = 0

        for idx in range(len(tokens)):
            t1 = tokens[idx].lower()
            if t1 in self._period_singles or t1 in self._period_words:
                period_word = tokens[idx]
                period_idx = idx
                period_tokens_count = 1
                period_is_prefix = period_idx == 0
                break
            if idx + 1 < len(tokens):
                t2 = tokens[idx + 1].lower()
                for p1, p2 in self._period_pairs:
                    if t1 == p1.lower() and t2.replace(".", "") == p2.lower().replace(
                        ".", ""
                    ):
                        period_word = f"{tokens[idx]} {tokens[idx + 1]}"
                        period_idx = idx
                        period_tokens_count = 2
                        period_is_prefix = period_idx == 0
                        break
                if period_word:
                    break
            if idx + 3 < len(tokens):
                t2 = tokens[idx + 1]
                t3 = tokens[idx + 2].lower()
                t4 = tokens[idx + 3]
                is_pm_dots = (
                    t1 in ("पी", "పి") and t2 == "." and t3 in ("एम", "ఎమ్") and t4 == "."
                )
                is_am_dots = (
                    t1 in ("ए", "ఏ") and t2 == "." and t3 in ("एम", "ఎమ్") and t4 == "."
                )
                if is_pm_dots or is_am_dots:
                    period_word = "".join(tokens[idx : idx + 4])
                    period_idx = idx
                    period_tokens_count = 4
                    period_is_prefix = period_idx == 0
                    break

        # Map to normalized AM/PM suffix if it matches explicit period strings
        is_spoken_words = not any(c.isdigit() for c in entity.text)
        normalized_period = period_word
        if period_word:
            p_clean = period_word.lower().replace(" ", "").replace(".", "")
            if p_clean in (
                "pm",
                "पीएम",
                "పిఎమ్",
                "పిఎం",
                "సాయంత్రం",
                "మధ్యాహ్నం",
                "రాత్రి",
            ):
                normalized_period = (
                    "pm" if (is_spoken_words or period_word.islower()) else "PM"
                )
            elif p_clean in ("am", "एएम", "ఎఎమ్", "ఏఎం", "ఉదయం"):
                normalized_period = (
                    "am" if (is_spoken_words or period_word.islower()) else "AM"
                )

        # Helper to filter tokens excluding unit words and period word tokens range
        def get_clean_num_tokens(
            tok_list: list[str], start_offset: int = 0
        ) -> list[str]:
            res = []
            for i, tok in enumerate(tok_list):
                actual_idx = start_offset + i
                if period_word and (
                    period_idx <= actual_idx < period_idx + period_tokens_count
                ):
                    continue
                if tok.lower() in self._unit_words or tok in {"తక్కువ"}:
                    continue
                res.append(tok)
            return res

        has_baje = any(t == "बजे" for t in tokens) or "बजे" in entity.text

        def render_time_safe(h: int, m: int) -> str:
            # Validate ranges: hour 0..23, minute 0..59
            if not (0 <= h <= 23 and 0 <= m <= 59):
                # Fail safely: reject invalid hour/minute and preserve original text
                return entity.text
            time_part = f"{h}:{m:02d}"
            if normalized_period:
                if period_is_prefix:
                    suffix = " बजे" if has_baje else ""
                    return f"{normalized_period} {time_part}{suffix}"
                return f"{time_part} {normalized_period}"
            if has_baje:
                return f"{time_part} बजे"
            return time_part

        # Check for "పావు తక్కువ" (quarter to) phrase in Telugu
        has_paavu_takkuva = False
        for idx in range(len(tokens) - 1):
            if tokens[idx] == "పావు" and tokens[idx + 1] == "తక్కువ":
                has_paavu_takkuva = True
                paavu_idx = idx
                break

        if has_paavu_takkuva:
            # E.g. "పావు తక్కువ ఆరు" -> 5:45
            right_num_tokens = get_clean_num_tokens(
                tokens[paavu_idx + 2 :], paavu_idx + 2
            )
            if right_num_tokens:
                num_str = " ".join(right_num_tokens)
                next_hour = int(
                    self._number_parser.parse(
                        Entity(num_str, "number", 0, len(num_str))
                    )
                )
                hour = next_hour - 1 if next_hour > 1 else 12
                return render_time_safe(hour, 45)

        # Check for special modifiers
        modifier = None
        modifier_idx = -1
        for idx, t in enumerate(tokens):
            if t in self._modifiers:
                modifier = t
                modifier_idx = idx
                break

        if modifier is not None:
            hour = 0
            minute = self._modifiers[modifier]

            if modifier in ("डेढ़", "डेढ़", "డేఢ్", "ਦੇଢ଼", "ਦੇଢ", "दीड", "ਡੇਢ", "ਡੇਢ਼"):
                hour = 1
            elif modifier in ("ढाई", "ఢాయ్", "ଅଢ଼ੇଇ", "ଅଢੇଇ", "अडीच", "ਢਾਈ"):
                hour = 2
            elif modifier in ("సాడే", "సాడె"):
                num_tokens = get_clean_num_tokens(
                    tokens[modifier_idx + 1 :], modifier_idx + 1
                )
                if num_tokens:
                    num_str = " ".join(num_tokens)
                    hour = int(
                        self._number_parser.parse(
                            Entity(num_str, "number", 0, len(num_str))
                        )
                    )
            elif modifier == "నర":
                left_tokens = get_clean_num_tokens(tokens[:modifier_idx])
                if left_tokens:
                    num_str = " ".join(left_tokens)
                    hour = int(
                        self._number_parser.parse(
                            Entity(num_str, "number", 0, len(num_str))
                        )
                    )
            elif modifier in ("పావు", "సవా", "ముప్పావు"):
                left_tokens = get_clean_num_tokens(tokens[:modifier_idx])
                if left_tokens:
                    num_str = " ".join(left_tokens)
                    hour = int(
                        self._number_parser.parse(
                            Entity(num_str, "number", 0, len(num_str))
                        )
                    )
                else:
                    right_tokens = get_clean_num_tokens(
                        tokens[modifier_idx + 1 :], modifier_idx + 1
                    )
                    if right_tokens:
                        num_str = " ".join(right_tokens)
                        hour = int(
                            self._number_parser.parse(
                                Entity(num_str, "number", 0, len(num_str))
                            )
                        )
            else:
                num_tokens = get_clean_num_tokens(
                    tokens[modifier_idx + 1 :], modifier_idx + 1
                )
                if num_tokens:
                    num_str = " ".join(num_tokens)
                    next_hour = int(
                        self._number_parser.parse(
                            Entity(num_str, "number", 0, len(num_str))
                        )
                    )
                    if modifier in ("पौने", "पवणे", "पावणे", "పౌనే", "ପୌଣେ", "ਪੌਣੇ"):
                        hour = next_hour - 1 if next_hour > 1 else 12
                    else:
                        hour = next_hour

            if hour > 0:
                return render_time_safe(hour, minute)

        # Check for hour marker segmenting
        hour_token_idx = -1
        for idx, t in enumerate(tokens):
            if t in self._hour_markers:
                hour_token_idx = idx
                break

        if hour_token_idx != -1:
            left_tokens = get_clean_num_tokens(tokens[:hour_token_idx])
            right_tokens = get_clean_num_tokens(
                tokens[hour_token_idx + 1 :], hour_token_idx + 1
            )

            if not left_tokens:
                return entity.text

            hour_str = " ".join(left_tokens)
            hour_val = int(
                self._number_parser.parse(Entity(hour_str, "number", 0, len(hour_str)))
            )

            minute_val = 0
            if right_tokens:
                min_str = " ".join(right_tokens)
                minute_val = int(
                    self._number_parser.parse(
                        Entity(min_str, "number", 0, len(min_str))
                    )
                )

            return render_time_safe(hour_val, minute_val)

        # Check for period + number clock time fallback
        num_tokens = get_clean_num_tokens(tokens)
        if num_tokens and period_word:
            if len(num_tokens) == 2:
                hour_str = num_tokens[0]
                min_str = num_tokens[1]
                hour_val = int(
                    self._number_parser.parse(
                        Entity(hour_str, "number", 0, len(hour_str))
                    )
                )
                minute_val = int(
                    self._number_parser.parse(
                        Entity(min_str, "number", 0, len(min_str))
                    )
                )
                return render_time_safe(hour_val, minute_val)

            tok = num_tokens[0]
            if len(num_tokens) == 1 and tok.isdigit() and len(tok) in (3, 4):
                if len(tok) == 3:
                    compact_h = int(tok[0])
                    compact_m = int(tok[1:])
                else:
                    compact_h = int(tok[:2])
                    compact_m = int(tok[2:])
                max_hour = 12 if normalized_period in ("am", "pm", "AM", "PM") else 23
                if 0 <= compact_h <= max_hour and 0 <= compact_m <= 59:
                    return render_time_safe(compact_h, compact_m)

            num_str = " ".join(num_tokens)
            hour_val = int(
                self._number_parser.parse(Entity(num_str, "number", 0, len(num_str)))
            )
            return render_time_safe(hour_val, 0)

        # Check for duration fallback
        num_tokens = get_clean_num_tokens(tokens)
        unit_toks = [t for t in tokens if t.lower() in self._unit_words]

        if num_tokens and unit_toks:
            num_str = " ".join(num_tokens)
            parsed_num = self._number_parser.parse(
                Entity(num_str, "number", 0, len(num_str))
            )
            unit_str = " ".join(unit_toks)
            return f"{parsed_num} {unit_str}"

        return entity.text


class HindiTimeParser(TimeParser):
    """Hindi-specific time parser."""

    def __init__(self) -> None:
        """Initializes HindiTimeParser."""
        super().__init__(lang="hi")


class TeluguTimeParser(TimeParser):
    """Telugu-specific time parser."""

    def __init__(self) -> None:
        """Initializes TeluguTimeParser."""
        super().__init__(lang="te")


class KannadaTimeParser(TimeParser):
    """Kannada-specific time parser."""

    def __init__(self) -> None:
        """Initializes KannadaTimeParser."""
        super().__init__(lang="kn")


class TamilTimeParser(TimeParser):
    """Tamil-specific time parser."""

    def __init__(self) -> None:
        """Initializes TamilTimeParser."""
        super().__init__(lang="ta")


class OdiaTimeParser(TimeParser):
    """Odia-specific time parser."""

    def __init__(self) -> None:
        """Initializes OdiaTimeParser."""
        super().__init__(lang="or")


class MarathiTimeParser(TimeParser):
    """Marathi-specific time parser."""

    def __init__(self) -> None:
        """Initializes MarathiTimeParser."""
        super().__init__(lang="mr")


class PunjabiTimeParser(TimeParser):
    """Punjabi-specific time parser."""

    def __init__(self) -> None:
        """Initializes PunjabiTimeParser."""
        super().__init__(lang="pa")
