"""Entity detector implementation for Indic languages (Hindi, Telugu, etc.)."""

import re
from typing import Any

from indic_itn.base import BaseEntityDetector, Entity, Token
from indic_itn.loader import load_resource


class IndicEntityDetector(BaseEntityDetector):
    """Data-driven entity detector for any Indic ITN pipeline.

    Identifies candidate spans for numbers, phone numbers, OTP, currency,
    dates, and time from a list of tokens using language resources.
    """

    def __init__(self, lang: str = "hi") -> None:
        """Initializes IndicEntityDetector by loading language resources.

        Args:
            lang: Language code ("hi", "te", etc.). Defaults to "hi".
        """
        self.lang = lang
        from indic_itn.core.registry import get_language

        self.language = get_language(lang)

        # Load resources
        numbers_res = load_resource(lang, "numbers")
        temporal_res = load_resource(lang, "temporal")
        ordinals_res = load_resource(lang, "ordinals")
        keywords_res = load_resource(lang, "keywords")

        # Classify vocabulary sets
        self._digits = set(numbers_res.get("digits", {}).keys())
        self._numbers = (
            set(numbers_res.get("digits", {}).keys())
            | set(numbers_res.get("numbers", {}).keys())
            | set(numbers_res.get("tens", {}).keys())
            | set(numbers_res.get("hundreds", {}).keys())
            | set(numbers_res.get("multipliers", {}).keys())
            | set(numbers_res.get("lakh", {}).keys())
            | set(numbers_res.get("crore", {}).keys())
        )

        self._ordinals = set(ordinals_res.get("ordinals", {}).keys())
        self._months = set(temporal_res.get("months", {}).keys())
        self._months_lower = {k.lower(): k for k in self._months}
        self._weekdays = set(temporal_res.get("weekdays", {}).keys())
        self._date_words = set(w.lower() for w in temporal_res.get("date_words", []))

        # Load keyword sets from keywords.json (data-driven, 0 hardcoded if/else logic)
        curr_kw = keywords_res.get("currency", {})
        self._currency_words = set(curr_kw.get("rupee_words", [])) | set(
            curr_kw.get("paise_words", [])
        )

        time_kw = keywords_res.get("time", {})
        self._time_words = set(time_kw.get("time_words", []))
        self._time_modifiers = set(time_kw.get("modifiers", {}).keys())
        self._hour_connectors = set(time_kw.get("hour_connectors", []))
        self._period_singles = set(time_kw.get("period_singles", []))
        self._period_pairs = [(p[0], p[1]) for p in time_kw.get("period_pairs", [])]

        dec_kw = keywords_res.get("decimal", {})
        self._decimal_indicators = set(dec_kw.get("indicators", []))

        pct_kw = keywords_res.get("percentage", {})
        self._percentage_indicators = set(pct_kw.get("indicators", []))

        phone_kw = keywords_res.get("phone", {})
        self._phone_context_words = set(phone_kw.get("context_words", []))
        self._plus_tokens = set(phone_kw.get("plus_tokens", [])) | {
            "ప్లస్",
            "प्लस",
            "plus",
            "+",
        }

        otp_kw = keywords_res.get("otp", {})
        self._otp_context_words = set(otp_kw.get("context_words", []))
        self._otp_phrases = set(otp_kw.get("phrases", []))

        self._negative_markers = self.language.negative_keywords
        self._negative_markers_lower = {w.lower() for w in self._negative_markers}

        # Numeric regex patterns
        self._numeric_date_pattern = re.compile(r"^\d{1,4}[-/.]\d{1,2}[-/.]\d{2,4}$")
        self._numeric_time_pattern = re.compile(
            r"^\d{1,2}:\d{2}(?::\d{2})?\s*(?:am|pm|AM|PM)?$"
        )

    def _is_negative(self, token: Token) -> bool:
        """Check if a token represents a negative marker or minus sign."""
        t_clean = token.text.strip()
        t_lower = t_clean.lower()
        if t_clean in self._negative_markers or t_lower in self._negative_markers_lower:
            return True
        return self.language.is_negative_token(t_clean)

    def _is_binary_subtraction(self, tokens: list[Token], idx: int) -> bool:
        """Check if the negative marker at idx is a binary subtraction operator."""
        if idx == 0:
            return False
        prev_tok = tokens[idx - 1]
        prev_clean = prev_tok.text.strip()
        prev_lower = prev_clean.lower()

        range_connectors = {
            "to",
            "from",
            "between",
            "through",
            "and",
            "or",
            "से",
            "तक",
            "और",
            "या",
            "ते",
            "पर्यन्त",
            "किंवा",
            "आणि",
            "నుండి",
            "నుంచి",
            "వరకు",
            "దాకా",
            "మరియు",
            "లేదా",
            "ರಿಂದ",
            "ವರೆಗೆ",
            "ಮತ್ತು",
            "ಅಥವಾ",
            "முதல்",
            "வரை",
            "மற்றும்",
            "அல்லது",
            "ରୁ",
            "ଯାଏଁ",
            "ଏବଂ",
            "କିମ୍ବା",
            ",",
            ";",
            ":",
            "(",
            "[",
            "{",
            "=",
            "<",
            ">",
            "/",
            "\\",
            "is",
            "was",
            "be",
            "are",
            "equals",
            "at",
            "by",
            "in",
            "of",
        }
        if prev_lower in range_connectors or prev_clean in range_connectors:
            return False

        # Safeguard: Hyphen preceded by AM/PM or followed by a time expression is a range connector, not negation
        if prev_lower in ("am", "pm", "a.m.", "p.m.", "am.", "pm."):
            return True
        if idx + 2 < len(tokens) and tokens[idx + 2].text == ":":
            return True
        if idx + 2 < len(tokens) and tokens[idx + 2].text.lower() in ("am", "pm"):
            return True

        return self._is_num(prev_tok)

    def _get_period_len(self, tokens: list[Token], idx: int) -> int:
        """Get the length of the period indicator starting at idx."""
        if idx >= len(tokens):
            return 0
        t1 = tokens[idx].text.lower()
        if t1 in self._period_singles:
            return 1
        if idx + 1 < len(tokens):
            t2 = tokens[idx + 1].text.lower()
            for p1, p2 in self._period_pairs:
                if t1 == p1.lower() and t2 == p2.lower():
                    return 2
        if idx + 3 < len(tokens):
            t2 = tokens[idx + 1].text
            t3 = tokens[idx + 2].text.lower()
            t4 = tokens[idx + 3].text
            for p1, p2 in self._period_pairs:
                if t1 == p1.lower() and t2 == "." and t3 == p2.lower() and t4 == ".":
                    return 4
        return 0

    def _is_num(self, token: Token) -> bool:
        """Check if a token represents a digit or a number word."""
        text = token.text
        text_lower = text.lower()

        if hasattr(self.language, "is_num_token") and self.language.is_num_token(text):
            return True
        if hasattr(
            self.language, "is_fractional_token"
        ) and self.language.is_fractional_token(text):
            return True

        clean_ord = re.sub(
            r"(st|nd|rd|th|ஆம்|ஆவது|வது|వ|వవ|నే|ನೇಯ|वां|वा|वीं|वी|वें)$",
            "",
            text_lower,
        )
        return (
            text.isdigit()
            or text in self._numbers
            or text_lower in self._numbers
            or text in self._digits
            or text_lower in self._digits
            or text.replace(".", "", 1).isdigit()
            or (clean_ord != "" and (clean_ord.isdigit() or clean_ord in self._numbers))
        )

    def _get_num_sequence_len(self, tokens: list[Token], start_idx: int) -> int:
        """Get the length of a contiguous sequence of number tokens."""
        length = 0
        while start_idx + length < len(tokens):
            if self._is_num(tokens[start_idx + length]):
                length += 1
            else:
                break
        return length

    def detect(self, tokens: list[Token]) -> list[Entity]:
        """Detect entities from the list of tokens."""
        entities: list[Entity] = []
        n = len(tokens)
        i = 0

        def make_entity(
            start_pos: int,
            end_pos: int,
            entity_type: str,
            confidence: float = 1.0,
            is_negative: bool = False,
        ) -> Entity:
            span_tokens = tokens[start_pos:end_pos]
            start_offset = tokens[start_pos].start_idx
            end_offset = tokens[end_pos - 1].end_idx

            parts = []
            for k, t in enumerate(span_tokens):
                parts.append(t.text)
                if k < len(span_tokens) - 1:
                    gap = span_tokens[k + 1].start_idx - t.end_idx
                    if gap > 0:
                        parts.append(" " * gap)
            reconstructed_text = "".join(parts)
            meta: dict[str, Any] = {}
            if is_negative:
                meta["is_negative"] = True

            return Entity(
                text=reconstructed_text,
                entity_type=entity_type,
                start_idx=start_offset,
                end_idx=end_offset,
                metadata=meta,
            )

        while i < n:
            token = tokens[i]

            # Skip reduplicated spoken number expressions
            if hasattr(self.language, "is_reduplicated_expression") and (
                "-" in token.text
                or "–" in token.text
                or "—" in token.text
                or "−" in token.text
            ):
                if self.language.is_reduplicated_expression(token.text):
                    i += 1
                    continue

            if (
                hasattr(self.language, "is_reduplicated_number")
                and i + 2 < n
                and tokens[i + 1].text in ("-", "–", "—", "−")
                and self.language.is_reduplicated_number(
                    tokens[i].text, tokens[i + 2].text
                )
            ):
                end_p = i + 3
                while (
                    end_p + 1 < n
                    and tokens[end_p].text in ("-", "–", "—", "−")
                    and self.language.is_reduplicated_number(
                        tokens[i].text, tokens[end_p + 1].text
                    )
                ):
                    end_p += 2
                i = end_p
                continue

            # Spoken Negative Entities: e.g. "minus five", "minus 0.5", "minus twenty five percent", "minus 100 rupees"
            if (
                self._is_negative(token)
                and not self._is_binary_subtraction(tokens, i)
                and i + 1 < n
            ):
                # Currency: [NegativeMarker] [CurrencyKeyword] [NumSequence]
                next_c_tok = tokens[i + 1].text.strip().lower()
                if (
                    (next_c_tok in self._currency_words)
                    and i + 2 < n
                    and self._is_num(tokens[i + 2])
                ):
                    sub_num_len = self._get_num_sequence_len(tokens, i + 2)
                    entities.append(
                        make_entity(
                            i, i + 2 + sub_num_len, "currency", is_negative=True
                        )
                    )
                    i = i + 2 + sub_num_len
                    continue

                sub_num_len = self._get_num_sequence_len(tokens, i + 1)
                if sub_num_len > 0:
                    next_idx = i + 1 + sub_num_len

                    # Currency: [NegativeMarker] [NumSequence] [CurrencyKeyword]
                    if next_idx < n:
                        c1 = tokens[next_idx].text.strip().lower()
                        if c1 in self._currency_words:
                            entities.append(
                                make_entity(
                                    i, next_idx + 1, "currency", is_negative=True
                                )
                            )
                            i = next_idx + 1
                            continue

                    # Decimal: [NegativeMarker] [NumSequence] [DecimalIndicator] [NumSequence]
                    if next_idx + 1 < n:
                        dec1 = tokens[next_idx].text.strip().lower()
                        if (dec1 in self._decimal_indicators) and self._is_num(
                            tokens[next_idx + 1]
                        ):
                            sub_dec_len = self._get_num_sequence_len(
                                tokens, next_idx + 1
                            )
                            end_d = next_idx + 1 + sub_dec_len
                            # Decimal Percentage: e.g. "minus five point five percent"
                            if end_d < n:
                                pct_dec = tokens[end_d].text.strip().lower()
                                if pct_dec in self._percentage_indicators:
                                    entities.append(
                                        make_entity(
                                            i, end_d + 1, "percentage", is_negative=True
                                        )
                                    )
                                    i = end_d + 1
                                    continue
                            entities.append(
                                make_entity(i, end_d, "decimal", is_negative=True)
                            )
                            i = end_d
                            continue

                    # Percentage: [NegativeMarker] [NumSequence] [PercentageIndicator]
                    if next_idx < n:
                        pct1 = tokens[next_idx].text.strip().lower()
                        if pct1 in self._percentage_indicators:
                            entities.append(
                                make_entity(
                                    i, next_idx + 1, "percentage", is_negative=True
                                )
                            )
                            i = next_idx + 1
                            continue

                    # Plain spoken number: [NegativeMarker] [NumSequence]
                    entities.append(
                        make_entity(i, next_idx, "number", is_negative=True)
                    )
                    i = next_idx
                    continue

            # 0. Phone check with plus prefix (e.g. plus 91... or ప్లస్ 91...)
            if (
                token.text.lower() in self._plus_tokens
                and i + 1 < n
                and self._is_num(tokens[i + 1])
            ):
                sub_num_len = self._get_num_sequence_len(tokens, i + 1)
                if sub_num_len >= 2:
                    entities.append(make_entity(i, i + 1 + sub_num_len, "phone"))
                    i += 1 + sub_num_len
                    continue

            # 1. Numeric Date check (e.g. 15-08-1947 or 15/08/47)
            if self._numeric_date_pattern.match(token.text):
                entities.append(make_entity(i, i + 1, "date"))
                i += 1
                continue
            if (
                i + 4 < n
                and tokens[i].text.isdigit()
                and tokens[i + 1].text in ("-", "/", ".")
                and tokens[i + 2].text.isdigit()
                and tokens[i + 3].text in ("-", "/", ".")
                and tokens[i + 4].text.isdigit()
            ):
                joined_date = "".join([t.text for t in tokens[i : i + 5]])
                if self._numeric_date_pattern.match(joined_date):
                    entities.append(make_entity(i, i + 5, "date"))
                    i += 5
                    continue

            # 2. Standalone Weekday
            if token.text in self._weekdays or token.text.lower() in self._weekdays:
                entities.append(make_entity(i, i + 1, "date"))
                i += 1
                continue

            # 3. Numeric Time check (e.g. 10:30 or 10:30 pm)
            if (
                i + 2 < n
                and tokens[i].text.isdigit()
                and tokens[i + 1].text == ":"
                and tokens[i + 2].text.isdigit()
            ):
                end_idx = i + 3
                if (
                    end_idx + 1 < n
                    and tokens[end_idx].text == ":"
                    and tokens[end_idx + 1].text.isdigit()
                ):
                    end_idx += 2
                joined_time = "".join([t.text for t in tokens[i:end_idx]])
                if end_idx < n and tokens[end_idx].text.lower() in ("am", "pm"):
                    joined_time_am_pm = f"{joined_time} {tokens[end_idx].text.lower()}"
                    if self._numeric_time_pattern.match(joined_time_am_pm):
                        entities.append(make_entity(i, end_idx + 1, "time"))
                        i = end_idx + 1
                        continue
                if self._numeric_time_pattern.match(joined_time):
                    entities.append(make_entity(i, end_idx, "time"))
                    i = end_idx
                    continue

            # Check for Telugu "పావు తక్కువ" [NumSequence]
            if (
                token.text == "పావు"
                and i + 1 < n
                and tokens[i + 1].text == "తక్కువ"
                and i + 2 < n
                and self._is_num(tokens[i + 2])
            ):
                sub_num_len = self._get_num_sequence_len(tokens, i + 2)
                entities.append(make_entity(i, i + 2 + sub_num_len, "time"))
                i = i + 2 + sub_num_len
                continue

            # Currency: [Currency] [NumSequence] (e.g. "rs 500", "rupees 500", "₹ 500")
            if (
                token.text.lower() in self._currency_words
                and i + 1 < n
                and self._is_num(tokens[i + 1])
            ):
                sub_num_len = self._get_num_sequence_len(tokens, i + 1)
                entities.append(make_entity(i, i + 1 + sub_num_len, "currency"))
                i = i + 1 + sub_num_len
                continue

            # Contextual Percentage: e.g. "अंडर परसेंट", "हंडर परसेंट", "under percent"
            c_tok_clean = token.text.lower()
            if c_tok_clean in {"अंडर", "हंडर", "हन्डर", "under"} and i + 1 < n:
                next_tok_c = tokens[i + 1].text.lower()
                if next_tok_c in self._percentage_indicators:
                    entities.append(make_entity(i, i + 2, "percentage"))
                    i += 2
                    continue

            # Retrieve number sequences
            num_len = self._get_num_sequence_len(tokens, i)

            # Check for patterns starting with a number sequence
            if num_len > 0:
                next_idx = i + num_len

                # A. Currency: [NumSequence] [Currency] [NumSequence] [Currency]
                if (
                    next_idx + 2 < n
                    and tokens[next_idx].text.lower() in self._currency_words
                    and self._is_num(tokens[next_idx + 1])
                ):
                    sub_num_len = self._get_num_sequence_len(tokens, next_idx + 1)
                    curr2_idx = next_idx + 1 + sub_num_len
                    if (
                        curr2_idx < n
                        and tokens[curr2_idx].text.lower() in self._currency_words
                    ):
                        entities.append(make_entity(i, curr2_idx + 1, "currency"))
                        i = curr2_idx + 1
                        continue

                # B. Currency: [NumSequence] [Currency]
                if (
                    next_idx < n
                    and tokens[next_idx].text.lower() in self._currency_words
                ):
                    entities.append(make_entity(i, next_idx + 1, "currency"))
                    i = next_idx + 1
                    continue

                # C. Time: [NumSequence] [HourConnector] [NumSequence] [MinuteUnit]
                if (
                    next_idx + 2 < n
                    and tokens[next_idx].text in self._hour_connectors
                    and self._is_num(tokens[next_idx + 1])
                ):
                    sub_num_len = self._get_num_sequence_len(tokens, next_idx + 1)
                    min_idx = next_idx + 1 + sub_num_len
                    if min_idx < n and tokens[min_idx].text in (
                        "मिनट",
                        "నిమిషాలు",
                        "నిమిషము",
                        "నిమిషాలకు",
                        "నిమిషానికి",
                        "నిమిషాల",
                        "నిమిషం",
                    ):
                        if tokens[min_idx].text in ("నిమిషాలకు", "నిమిషానికి"):
                            entities.append(make_entity(i, min_idx, "time"))
                            i = min_idx
                        else:
                            entities.append(make_entity(i, min_idx + 1, "time"))
                            i = min_idx + 1
                        continue

                # C2. Time: [NumSequence] [TimeModifierSuffix] (e.g. ఒకటి నర, ఐదు పావు)
                if next_idx < n and tokens[next_idx].text in ("నర", "పావు", "ముప్పావు"):
                    entities.append(make_entity(i, next_idx + 1, "time"))
                    i = next_idx + 1
                    continue

                # D. Time: [NumSequence] [TimeWord]
                if next_idx < n and tokens[next_idx].text.lower() in self._time_words:
                    entities.append(make_entity(i, next_idx + 1, "time"))
                    i = next_idx + 1
                    continue

                # E. Date: [NumSequence] [Month] [NumSequence]
                if (
                    next_idx + 1 < n
                    and (
                        tokens[next_idx].text in self._months
                        or tokens[next_idx].text.lower() in self._months
                    )
                    and self._is_num(tokens[next_idx + 1])
                ):
                    sub_num_len = self._get_num_sequence_len(tokens, next_idx + 1)
                    entities.append(make_entity(i, next_idx + 1 + sub_num_len, "date"))
                    i = next_idx + 1 + sub_num_len
                    continue

                # F. Date: [NumSequence] [Month] (optional DateWord)
                if next_idx < n and (
                    tokens[next_idx].text in self._months
                    or tokens[next_idx].text.lower() in self._months
                ):
                    end_idx = next_idx + 1
                    if end_idx < n and tokens[end_idx].text.lower() in self._date_words:
                        end_idx += 1
                    entities.append(make_entity(i, end_idx, "date"))
                    i = end_idx
                    continue

                # G. Decimal: [NumSequence] [DecimalIndicator] [NumSequence]
                if (
                    next_idx + 1 < n
                    and tokens[next_idx].text.lower() in self._decimal_indicators
                    and self._is_num(tokens[next_idx + 1])
                ):
                    sub_num_len = self._get_num_sequence_len(tokens, next_idx + 1)
                    entities.append(
                        make_entity(i, next_idx + 1 + sub_num_len, "decimal")
                    )
                    i = next_idx + 1 + sub_num_len
                    continue

                # H. Percentage: [NumSequence] [PercentageIndicator]
                if (
                    next_idx < n
                    and tokens[next_idx].text.lower() in self._percentage_indicators
                ):
                    entities.append(make_entity(i, next_idx + 1, "percentage"))
                    i = next_idx + 1
                    continue

                # I. Time: [NumSequence] [Period]
                period_len = self._get_period_len(tokens, next_idx)
                if period_len > 0:
                    entities.append(make_entity(i, next_idx + period_len, "time"))
                    i = next_idx + period_len
                    continue

            # Check for patterns starting with a modifier or keyword
            if token.text in self._time_modifiers:
                # Case A: [Modifier] [NumSequence] [TimeWord]
                if i + 1 < n and self._is_num(tokens[i + 1]):
                    sub_num_len = self._get_num_sequence_len(tokens, i + 1)
                    t_idx = i + 1 + sub_num_len
                    if t_idx < n and tokens[t_idx].text.lower() in self._time_words:
                        entities.append(make_entity(i, t_idx + 1, "time"))
                        i = t_idx + 1
                        continue

                # Case B: [Modifier] [TimeWord]
                if i + 1 < n and tokens[i + 1].text.lower() in self._time_words:
                    entities.append(make_entity(i, i + 2, "time"))
                    i = i + 2
                    continue

                # Case C: [Modifier] [NumSequence] only
                if (
                    token.text in {"साढ़े", "साढ़े", "सवा", "पौने", "సాడే", "సాడె", "పౌనే"}
                    and i + 1 < n
                    and self._is_num(tokens[i + 1])
                ):
                    sub_num_len = self._get_num_sequence_len(tokens, i + 1)
                    entities.append(make_entity(i, i + 1 + sub_num_len, "time"))
                    i = i + 1 + sub_num_len
                    continue

            # Date: [Month] [NumSequence] (optional DateWord)
            if (
                (token.text in self._months or token.text.lower() in self._months)
                and i + 1 < n
                and self._is_num(tokens[i + 1])
            ):
                sub_num_len = self._get_num_sequence_len(tokens, i + 1)
                end_idx = i + 1 + sub_num_len
                if end_idx < n and tokens[end_idx].text.lower() in self._date_words:
                    end_idx += 1
                entities.append(make_entity(i, end_idx, "date"))
                i = end_idx
                continue

            # 4. Fallback: process plain number sequences
            if num_len > 0:
                span_tokens = tokens[i : i + num_len]
                digit_count = 0
                all_single_digits = True

                for t in span_tokens:
                    if t.text.isdigit():
                        digit_count += len(t.text)
                        if len(t.text) > 1:
                            all_single_digits = False
                    elif t.text in self._digits:
                        digit_count += 1
                    else:
                        digit_count += 1
                        all_single_digits = False

                # Check for phone context
                has_phone_context = False
                for check_idx in (i - 1, i - 2):
                    if check_idx >= 0:
                        context_word = tokens[check_idx].text.lower()
                        if context_word in self._phone_context_words:
                            has_phone_context = True
                            break

                # Check for OTP context
                has_otp_context = False
                for check_idx in (i - 1, i - 2):
                    if check_idx >= 0:
                        word = tokens[check_idx].text.lower()
                        if word in self._otp_context_words:
                            has_otp_context = True
                            break
                if not has_otp_context and i - 2 >= 0:
                    phrase = (
                        f"{tokens[i - 2].text.lower()} {tokens[i - 1].text.lower()}"
                    )
                    if phrase in self._otp_phrases:
                        has_otp_context = True

                # Apply length classification heuristic
                if digit_count == 10 or (has_phone_context and 8 <= digit_count <= 13):
                    entities.append(make_entity(i, i + num_len, "phone"))
                elif (4 <= digit_count <= 8 and all_single_digits) or (
                    has_otp_context and 4 <= digit_count <= 8
                ):
                    entities.append(make_entity(i, i + num_len, "otp"))
                else:
                    entities.append(make_entity(i, i + num_len, "number"))

                i += num_len
                continue

            i += 1

        return entities


class BaseIndicEntityDetector(IndicEntityDetector):
    """Alias for IndicEntityDetector for backward compatibility."""

    pass


class HindiEntityDetector(IndicEntityDetector):
    """Devanagari-aware entity detector for Hindi ITN."""

    def __init__(self) -> None:
        """Initializes HindiEntityDetector."""
        super().__init__(lang="hi")


class TeluguEntityDetector(IndicEntityDetector):
    """Telugu-script-aware entity detector for Telugu ITN."""

    def __init__(self) -> None:
        """Initializes TeluguEntityDetector."""
        super().__init__(lang="te")


class KannadaEntityDetector(IndicEntityDetector):
    """Kannada-script-aware entity detector for Kannada ITN."""

    def __init__(self) -> None:
        """Initializes KannadaEntityDetector."""
        super().__init__(lang="kn")


class TamilEntityDetector(IndicEntityDetector):
    """Tamil-script-aware entity detector for Tamil ITN."""

    def __init__(self) -> None:
        """Initializes TamilEntityDetector."""
        super().__init__(lang="ta")


class EnglishEntityDetector(IndicEntityDetector):
    """Latin-script-aware entity detector for English ITN."""

    def __init__(self) -> None:
        """Initializes EnglishEntityDetector."""
        super().__init__(lang="en")


class OdiaEntityDetector(IndicEntityDetector):
    """Odia-script-aware entity detector for Odia ITN."""

    def __init__(self) -> None:
        """Initializes OdiaEntityDetector."""
        super().__init__(lang="or")


class MarathiEntityDetector(IndicEntityDetector):
    """Devanagari-script-aware entity detector for Marathi ITN."""

    def __init__(self) -> None:
        """Initializes MarathiEntityDetector."""
        super().__init__(lang="mr")


class PunjabiEntityDetector(IndicEntityDetector):
    """Gurmukhi-script-aware entity detector for Punjabi ITN."""

    def __init__(self) -> None:
        """Initializes PunjabiEntityDetector."""
        super().__init__(lang="pa")
