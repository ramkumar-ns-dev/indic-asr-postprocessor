import re

from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.canonical import CanonicalToken
from indic_itn.core.span import Span
from indic_itn.core.tokenizer import IndicTokenizer
from indic_itn.entities.base import BaseEntityHandler
from indic_itn.languages.base import BaseLanguage


class TimeEntityHandler(BaseEntityHandler):
    """Handler for TIME entity parsing and rendering (e.g. HH:MM format)."""

    @property
    def entity_type(self) -> str:
        """Entity type string identifier."""
        return "time"

    def parse(
        self,
        span: Span,
        lang: BaseLanguage,
        config: PipelineConfig | None = None,
    ) -> str:
        """Parse spoken time expressions into HH:MM or standard time format.

        Args:
            span: Detected time Span.
            lang: Language plugin instance.
            config: Optional PipelineConfig options.

        Returns:
            Formatted time string (e.g., '5:30', '5:30 pm', '7:00', '5:00 pm').
        """
        text = span.original_text.strip()
        numeric_time_pattern = re.compile(
            r"^\d{1,2}:\d{2}(?::\d{2})?\s*(?:am|pm|AM|PM)?$"
        )
        if numeric_time_pattern.match(text):
            m = re.match(r"^(\d{1,2}:\d{2}(?::\d{2})?)\s*([a-zA-Z.]+)?$", text)
            if m:
                t_part = m.group(1)
                p_part = m.group(2)
                if p_part:
                    return f"{t_part} {p_part}"
                return t_part
            return text

        tokenizer = IndicTokenizer(lang=lang.lang_code)
        tokens = [t.text for t in tokenizer.tokenize(text)]

        time_kw = lang.time_keywords
        modifiers: dict[str, int] = time_kw.get("modifiers", {})
        period_words = set(time_kw.get("period_words", []))
        unit_words = set(time_kw.get("unit_words", []))
        hour_markers = set(time_kw.get("hour_connectors", []))
        period_singles = set(time_kw.get("period_singles", []))
        period_pairs = [(p[0], p[1]) for p in time_kw.get("period_pairs", [])]

        # Extract period word if any (handling 1, 2, or 4 tokens)
        period_word = None
        period_is_prefix = False
        period_idx = -1
        period_tokens_count = 0

        for idx in range(len(tokens)):
            t1 = tokens[idx].lower()
            if t1 in period_singles or t1 in period_words:
                period_word = tokens[idx]
                period_idx = idx
                period_tokens_count = 1
                period_is_prefix = period_idx == 0
                break
            if idx + 1 < len(tokens):
                t2 = tokens[idx + 1].lower()
                for p1, p2 in period_pairs:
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

        is_spoken_words = not any(c.isdigit() for c in text)
        normalized_period = period_word
        if period_word:
            p_clean = period_word.lower().replace(" ", "").replace(".", "")
            pm_set = {
                "pm",
                "पीएम",
                "పిఎమ్",
                "పిఎం",
                "సాయంత్రం",
                "మధ్యాహ్నం",
                "రాత్రి",
                "பிஎம்",
                "பி.எம்",
                "பி எம்",
                "ಪಿಎಂ",
                "ಪಿ.ಎಂ",
            }
            am_set = {
                "am",
                "एएम",
                "ఎఎమ్",
                "ఏఎం",
                "ఉదయం",
                "ஏஎம்",
                "ஏ.எம்",
                "ஏ எம்",
                "ಎಎಂ",
                "ಎ.ಎಂ",
            }
            if hasattr(lang, "cross_script_resolver"):
                for a in lang.cross_script_resolver.get_aliases_for_token(
                    CanonicalToken.PM
                ):
                    pm_set.add(a.lower().replace(" ", "").replace(".", ""))
                for a in lang.cross_script_resolver.get_aliases_for_token(
                    CanonicalToken.AM
                ):
                    am_set.add(a.lower().replace(" ", "").replace(".", ""))

            if p_clean in pm_set:
                normalized_period = (
                    "pm" if (is_spoken_words or period_word.islower()) else "PM"
                )
            elif p_clean in am_set:
                normalized_period = (
                    "am" if (is_spoken_words or period_word.islower()) else "AM"
                )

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
                if tok.lower() in unit_words or tok in {"తక్కువ"}:
                    continue
                res.append(tok)
            return res

        has_baje = any(t == "बजे" for t in tokens) or "बजे" in text

        def render_time_safe(h: int, m: int) -> str:
            # Validate ranges: hour 0..23, minute 0..59
            if not (0 <= h <= 23 and 0 <= m <= 59):
                # Fail safely: reject invalid hour/minute and preserve original text
                return text
            time_part = f"{h}:{m:02d}"
            if normalized_period:
                if period_is_prefix:
                    suffix = " बजे" if has_baje else ""
                    return f"{normalized_period} {time_part}{suffix}"
                return f"{time_part} {normalized_period}"
            if has_baje:
                return f"{time_part} बजे"
            return time_part

        # Check for Telugu "పావు తక్కువ" (quarter to) phrase
        has_paavu_takkuva = False
        paavu_idx = -1
        for idx in range(len(tokens) - 1):
            if tokens[idx] == "పావు" and tokens[idx + 1] == "తక్కువ":
                has_paavu_takkuva = True
                paavu_idx = idx
                break

        if has_paavu_takkuva:
            right_num_tokens = get_clean_num_tokens(
                tokens[paavu_idx + 2 :], paavu_idx + 2
            )
            if right_num_tokens:
                next_hour = lang.parse_number_tokens(right_num_tokens)
                hour = next_hour - 1 if next_hour > 1 else 12
                return render_time_safe(hour, 45)

        # Check for modifiers (साढ़े, सवा, पौने, etc.)
        modifier = None
        modifier_idx = -1
        for idx, t in enumerate(tokens):
            if t in modifiers:
                modifier = t
                modifier_idx = idx
                break

        if modifier is not None:
            hour = 0
            minute = modifiers[modifier]
            if modifier in ("डेढ़", "डेढ़", "డేఢ్", "ଦେଢ଼", "ଦେଢ", "दीड", "ਡੇਢ", "ਡੇਢ਼"):
                hour = 1
            elif modifier in ("ढाई", "ఢాయ్", "ଅଢ଼େଇ", "ଅଢେଇ", "अडीच", "ਢਾਈ"):
                hour = 2
            elif modifier in ("సాడే", "సాడె"):
                num_tokens = get_clean_num_tokens(
                    tokens[modifier_idx + 1 :], modifier_idx + 1
                )
                if num_tokens:
                    hour = lang.parse_number_tokens(num_tokens)
            elif modifier == "నర":
                left_tokens = get_clean_num_tokens(tokens[:modifier_idx])
                if left_tokens:
                    hour = lang.parse_number_tokens(left_tokens)
            elif modifier in ("పావు", "సవా", "ముప్పाవు", "ముప్పావు", "सव्वा"):
                left_tokens = get_clean_num_tokens(tokens[:modifier_idx])
                if left_tokens:
                    hour = lang.parse_number_tokens(left_tokens)
                else:
                    right_tokens = get_clean_num_tokens(
                        tokens[modifier_idx + 1 :], modifier_idx + 1
                    )
                    if right_tokens:
                        hour = lang.parse_number_tokens(right_tokens)
            else:
                num_tokens = get_clean_num_tokens(
                    tokens[modifier_idx + 1 :], modifier_idx + 1
                )
                if num_tokens:
                    next_hour = lang.parse_number_tokens(num_tokens)
                    if modifier in ("पौने", "पवणे", "पावणे", "పౌనే", "ପୌଣେ", "ਪੌਣੇ"):
                        hour = next_hour - 1 if next_hour > 1 else 12
                    else:
                        hour = next_hour

            if hour > 0:
                return render_time_safe(hour, minute)

        # Check for hour marker segmenting (बजकर, बजे)
        hour_token_idx = -1
        for idx, t in enumerate(tokens):
            if t in hour_markers:
                hour_token_idx = idx
                break

        if hour_token_idx != -1:
            left_tokens = get_clean_num_tokens(tokens[:hour_token_idx])
            right_tokens = get_clean_num_tokens(
                tokens[hour_token_idx + 1 :], hour_token_idx + 1
            )

            if not left_tokens:
                return text

            hour_val = lang.parse_number_tokens(left_tokens)
            minute_val = lang.parse_number_tokens(right_tokens) if right_tokens else 0
            if isinstance(hour_val, float):
                h = int(hour_val)
                minute_val = round((hour_val - h) * 60)
                hour_val = h

            return render_time_safe(hour_val, minute_val)

        # Period + number clock time fallback
        num_tokens = get_clean_num_tokens(tokens)
        if num_tokens and period_word:
            if len(num_tokens) == 2:
                hour_val = lang.parse_number_tokens([num_tokens[0]])
                minute_val = lang.parse_number_tokens([num_tokens[1]])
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

            hour_val = lang.parse_number_tokens(num_tokens)
            return render_time_safe(hour_val, 0)

        # Duration fallback (e.g. 5 minutes)
        num_tokens = get_clean_num_tokens(tokens)
        unit_toks = [t for t in tokens if t.lower() in unit_words]
        if num_tokens and unit_toks:
            parsed_num = lang.parse_number_tokens(num_tokens)
            unit_str = " ".join(unit_toks)
            return f"{parsed_num} {unit_str}"

        return text
