from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.span import Span
from indic_itn.core.tokenizer import IndicTokenizer
from indic_itn.entities.base import BaseEntityHandler
from indic_itn.languages.base import BaseLanguage


class DateEntityHandler(BaseEntityHandler):
    """Handler for DATE entity detection and rendering."""

    @property
    def entity_type(self) -> str:
        """Entity type string identifier."""
        return "date"

    def parse(
        self,
        span: Span,
        lang: BaseLanguage,
        config: PipelineConfig | None = None,
    ) -> str:
        """Parse spoken date tokens into standard format.

        Args:
            span: Detected date Span.
            lang: Language plugin instance.
            config: Optional PipelineConfig options.

        Returns:
            Normalized date string (e.g., '25 दिसंबर 2025' or '15/08/1947').
        """
        text = span.original_text.strip()
        tokenizer = IndicTokenizer(lang=lang.lang_code)
        tokens = [t.text for t in tokenizer.tokenize(text)]

        date_kw = lang.date_keywords
        months = set(date_kw.get("months", {}).keys())
        date_words = set(w.lower() for w in date_kw.get("date_words", []))

        # Find month token index
        month_idx = -1
        for idx, t in enumerate(tokens):
            if t in months or t.lower() in months:
                month_idx = idx
                break

        if month_idx == -1:
            # Standalone weekday or numeric date formatting
            return text

        left_tokens = [t for t in tokens[:month_idx] if t.lower() not in date_words]
        right_tokens = [
            t for t in tokens[month_idx + 1 :] if t.lower() not in date_words
        ]
        month_word = tokens[month_idx]

        def get_ordinal_suffix(val: int) -> str:
            last_two = val % 100
            last_digit = val % 10
            if 11 <= last_two <= 13:
                return "th"
            if last_digit == 1:
                return "st"
            if last_digit == 2:
                return "nd"
            if last_digit == 3:
                return "rd"
            return "th"

        if lang.lang_code == "en":
            # Scenario 2 for English: Day follows month (e.g. July fifth, twenty twenty four)
            if right_tokens and not left_tokens:
                if "," in right_tokens:
                    c_idx = right_tokens.index(",")
                    day_tokens = right_tokens[:c_idx]
                    year_tokens = [t for t in right_tokens[c_idx + 1 :] if t != ","]
                else:
                    two_val = lang.parse_ordinal_to_int(
                        " ".join(right_tokens[:2])
                    ) or lang.parse_number_tokens(right_tokens[:2])
                    if two_val and 1 <= two_val <= 31 and len(right_tokens) > 2:
                        day_tokens = right_tokens[:2]
                        year_tokens = right_tokens[2:]
                    else:
                        day_tokens = right_tokens[:1]
                        year_tokens = right_tokens[1:]

                d_val = None
                d_is_ord = False
                joined_day = " ".join(day_tokens)
                ord_val = lang.parse_ordinal_to_int(joined_day)
                if ord_val is not None:
                    d_val = ord_val
                    d_is_ord = True
                elif len(day_tokens) == 1 and (
                    day_tokens[0].isdigit()
                    or (
                        day_tokens[0][:-2].isdigit()
                        and day_tokens[0].endswith(("st", "nd", "rd", "th"))
                    )
                ):
                    if day_tokens[0].isdigit():
                        d_val = int(day_tokens[0])
                    else:
                        d_val = int(day_tokens[0][:-2])
                        d_is_ord = True
                else:
                    num_val = lang.parse_number_tokens(day_tokens)
                    if num_val:
                        d_val = num_val

                if d_val and 1 <= d_val <= 31:
                    d_str = (
                        f"{d_val}{get_ordinal_suffix(d_val)}"
                        if d_is_ord
                        else str(d_val)
                    )
                    if year_tokens:
                        y_val = (
                            lang.parse_spoken_year(year_tokens)
                            if hasattr(lang, "parse_spoken_year")
                            else None
                        ) or lang.parse_number_tokens(year_tokens)
                        return f"{month_word} {d_str}, {y_val}"
                    return f"{month_word} {d_str}"

            # Scenario 1 for English: Day precedes month (e.g. fifth of July 2024 or 25 December 2025)
            if left_tokens:
                clean_left = [t for t in left_tokens if t != ","]
                d_ord = lang.parse_ordinal_to_int(clean_left[0])
                d_num = lang.parse_number_tokens(clean_left)
                d_val = d_ord or d_num
                d_str = (
                    f"{d_val}{get_ordinal_suffix(d_val)}"
                    if d_ord is not None
                    else str(d_val)
                )
                clean_right = [t for t in right_tokens if t != ","]
                if clean_right:
                    y_val = (
                        lang.parse_spoken_year(clean_right)
                        if hasattr(lang, "parse_spoken_year")
                        else None
                    ) or lang.parse_number_tokens(clean_right)
                    return f"{d_str} {month_word} {y_val}"
                return f"{d_str} {month_word}"

        # Scenario 1: Day precedes month
        if left_tokens:
            day_val = lang.parse_number_tokens(left_tokens)
            if day_val == 0 and len(left_tokens) >= 1:
                day_val = lang.parse_ordinal_to_int(left_tokens[0]) or 0
            if right_tokens:
                year_val = lang.parse_number_tokens(right_tokens)
                return f"{day_val} {month_word} {year_val}"
            return f"{day_val} {month_word}"

        # Scenario 2: Day follows month
        if right_tokens:
            if getattr(lang, "lang_code", "") == "ta" and len(right_tokens) >= 2:
                for split in range(1, len(right_tokens)):
                    d_tokens = right_tokens[:split]
                    y_tokens = right_tokens[split:]
                    d_val = (
                        lang.parse_number_tokens(d_tokens)
                        if len(d_tokens) > 1 or not d_tokens[0].isdigit()
                        else int(d_tokens[0])
                    )
                    if d_val == 0 and len(d_tokens) == 1:
                        d_val = lang.parse_ordinal_to_int(d_tokens[0]) or 0
                    if d_val and 1 <= d_val <= 31:
                        y_val = (
                            lang.parse_spoken_year(y_tokens)
                            if hasattr(lang, "parse_spoken_year")
                            else None
                        ) or lang.parse_number_tokens(y_tokens)
                        if y_val and 100 <= y_val <= 9999:
                            return f"{month_word} {d_val} {y_val}"

            day_val = lang.parse_number_tokens(right_tokens)
            if day_val == 0 and len(right_tokens) >= 1:
                day_val = lang.parse_ordinal_to_int(right_tokens[0]) or 0
            return f"{month_word} {day_val}"

        return month_word
