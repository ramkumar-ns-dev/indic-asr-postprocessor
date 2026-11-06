"""Language-independent Entity Detector and Priority Overlap Resolver."""

import re
from typing import Any

from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.registry import get_language
from indic_itn.core.span import Span
from indic_itn.core.token import Token
from indic_itn.languages.base import ENGLISH_ORDINALS, BaseLanguage

ZERO_WIDTH_CHARS = re.compile(r"[\u200b\u200c\u200d\u200e\u200f\ufeff\u00ad]")


class IndicEntityDetector:
    """Detects candidate entity Spans in tokenized text and resolves overlaps deterministically."""

    def __init__(self, lang: str = "hi", config: PipelineConfig | None = None) -> None:
        """Initialize IndicEntityDetector for a language code and pipeline configuration."""
        self.lang_code = lang
        self.config = config or PipelineConfig()
        self.language: BaseLanguage = get_language(lang)

        # Load language lexicons
        self._digits = set(self.language.digits_map.keys())
        self._numbers = set(self.language.numbers_map.keys())
        self._multipliers = set(self.language.multipliers_map.keys())
        self._ordinals = set(self.language.ordinals_map.keys())

        date_kw = self.language.date_keywords
        self._months = set(date_kw.get("months", {}).keys())
        self._months_lower = {k.lower(): k for k in self._months}
        self._weekdays = set(date_kw.get("weekdays", {}).keys())
        self._date_words = set(w.lower() for w in date_kw.get("date_words", []))

        curr_kw = self.language.currency_keywords
        self._currency_words = (
            set(curr_kw.get("rupee_words", []))
            | set(curr_kw.get("paise_words", []))
            | set(curr_kw.get("dollar_words", []))
            | set(curr_kw.get("pound_words", []))
            | set(curr_kw.get("euro_words", []))
        )

        dur_kw = self.language.duration_keywords
        self._duration_units = set(dur_kw.get("duration_units", []))

        time_kw = self.language.time_keywords
        self._time_words = set(time_kw.get("time_words", []))
        self._time_modifiers = set(time_kw.get("modifiers", {}).keys())
        self._hour_connectors = set(time_kw.get("hour_connectors", []))
        self._period_singles = set(time_kw.get("period_singles", []))
        self._period_pairs = [(p[0], p[1]) for p in time_kw.get("period_pairs", [])]

        dec_kw = self.language.decimal_keywords
        self._decimal_indicators = set(dec_kw.get("indicators", []))

        pct_kw = self.language.percentage_keywords
        self._percentage_indicators = set(pct_kw.get("indicators", []))

        phone_kw = self.language.phone_keywords
        self._phone_context_words = set(phone_kw.get("context_words", [])) | {
            "போன்",
            "நம்பர்",
            "மொபைல்",
            "నంబర్",
            "ఫోన్",
            "ನಂಬರ್",
            "ಫೋನ್",
            "फोन",
            "नंबर",
            "phone",
            "mobile",
            "number",
        }
        self._double_tokens = set(phone_kw.get("double_tokens", []))
        self._triple_tokens = set(phone_kw.get("triple_tokens", []))
        self._plus_tokens = set(phone_kw.get("plus_tokens", [])) | {
            "ప్లస్",
            "प्लस",
            "plus",
            "+",
        }

        otp_kw = self.language.otp_keywords
        self._otp_context_words = set(otp_kw.get("context_words", []))
        self._otp_phrases = set(otp_kw.get("phrases", []))

        self._negative_markers = self.language.negative_keywords
        self._negative_markers_lower = {w.lower() for w in self._negative_markers}

        self._numeric_date_pattern = re.compile(r"^\d{1,4}[-/.]\d{1,2}[-/.]\d{2,4}$")
        self._numeric_time_pattern = re.compile(
            r"^\d{1,2}:\d{2}(?::\d{2})?\s*(?:am|pm|AM|PM)?$"
        )

    def _clean_tok_text(self, text: str) -> str:
        """Strip zero-width characters and formatting marks from token text."""
        return ZERO_WIDTH_CHARS.sub("", text)

    def _is_negative(self, token: Token) -> bool:
        """Check if a token represents a negative marker or minus sign."""
        t_clean = self._clean_tok_text(token.text)
        t_lower = t_clean.lower()
        if t_clean in self._negative_markers or t_lower in self._negative_markers_lower:
            return True
        return self.language.is_negative_token(t_clean)

    def _is_binary_subtraction(self, tokens: list[Token], idx: int) -> bool:
        """Check if the negative marker at idx is a binary subtraction operator."""
        if idx == 0:
            return False
        prev_tok = tokens[idx - 1]
        prev_clean = self._clean_tok_text(prev_tok.text)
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
        """Get length of time period indicator starting at idx."""
        if idx >= len(tokens):
            return 0
        t1 = self._clean_tok_text(tokens[idx].text).lower()
        t1_raw = self._clean_tok_text(tokens[idx].text)
        if t1 in self._period_singles or t1_raw in self._period_singles:
            return 1
        if idx + 1 < len(tokens):
            t2 = self._clean_tok_text(tokens[idx + 1].text).lower()
            t2_raw = self._clean_tok_text(tokens[idx + 1].text)
            for p1, p2 in self._period_pairs:
                if (t1 == p1.lower() or t1_raw == p1) and (
                    t2.replace(".", "") == p2.lower().replace(".", "")
                    or t2_raw.replace(".", "") == p2.replace(".", "")
                ):
                    return 2
        if idx + 3 < len(tokens):
            t2 = tokens[idx + 1].text
            t3 = tokens[idx + 2].text.lower()
            t4 = tokens[idx + 3].text
            is_pm_dots = (
                t1 in ("पी", "పి") and t2 == "." and t3 in ("एम", "ఎమ్") and t4 == "."
            )
            is_am_dots = (
                t1 in ("ए", "ఏ") and t2 == "." and t3 in ("एम", "ఎమ్") and t4 == "."
            )
            if is_pm_dots or is_am_dots:
                return 4
        return 0

    def _is_num(self, token: Token) -> bool:
        """Check if a token represents a digit or number word."""
        text = self._clean_tok_text(token.text)
        text_lower = text.lower()
        if (
            text in self._double_tokens
            or text_lower in self._double_tokens
            or text in self._triple_tokens
            or text_lower in self._triple_tokens
        ):
            return True

        if hasattr(self.language, "is_num_token") and self.language.is_num_token(text):
            return True
        if hasattr(
            self.language, "is_fractional_token"
        ) and self.language.is_fractional_token(text):
            return True

        clean_ord = re.sub(
            r"(st|nd|rd|th|ஆம்|ஆவது|வது|వ|వవ|నే|ನೇಯ|वां|वा|वीं|वी|वें|व्या|ତମ|ତମା|ମ|ୟ|ର୍ଥ|ଷ୍ଠ)$",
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

    def _is_ordinal(self, token: Token) -> bool:
        """Check if token is an ordinal word or formatted ordinal."""
        t_text = self._clean_tok_text(token.text)
        t_lower = t_text.lower()
        clean_ord = re.sub(
            r"(st|nd|rd|th|ஆம்|ஆவது|வது|వ|వవ|నే|ನೇಯ|वां|वा|वीं|वी|वें|व्या|ତମ|ତମା|ମ|ୟ|ର୍ଥ|ଷ୍ଠ)$",
            "",
            t_lower,
        )
        return (
            t_text in self._ordinals
            or t_lower in self._ordinals
            or (clean_ord != "" and clean_ord in self._ordinals)
        )

    def _is_date_num_or_ordinal(self, token: Token) -> bool:
        """Check if token is a number or ordinal valid in date expressions."""
        return self._is_num(token) or self._is_ordinal(token)

    def _get_date_num_sequence_len(self, tokens: list[Token], start_idx: int) -> int:
        """Get length of contiguous sequence of date number or ordinal tokens."""
        length = 0
        while start_idx + length < len(tokens):
            if self._is_date_num_or_ordinal(tokens[start_idx + length]):
                length += 1
            else:
                break
        return length

    def _is_ascii_digits(self, text: str) -> bool:
        """Check if string contains only ASCII digits 0-9."""
        return bool(text and text.isascii() and text.isdigit())

    def _get_num_sequence_len(self, tokens: list[Token], start_idx: int) -> int:
        """Get length of contiguous sequence of number tokens."""
        length = 0
        while start_idx + length < len(tokens):
            tok = tokens[start_idx + length]
            if self._is_num(tok):
                length += 1
            elif (
                self.lang_code == "en"
                and tok.text.lower() == "and"
                and length > 0
                and start_idx + length + 1 < len(tokens)
                and self._is_num(tokens[start_idx + length + 1])
            ):
                length += 1
            else:
                break
        return length

    def _make_span(
        self,
        tokens: list[Token],
        start_pos: int,
        end_pos: int,
        entity_type: str,
        confidence: float = 1.0,
        is_protected: bool = False,
        is_negative: bool = False,
        normalized_text: str | None = None,
    ) -> Span:
        """Construct Span object preserving exact original character offsets and whitespace."""
        span_tokens = tokens[start_pos:end_pos]
        start_offset = tokens[start_pos].start_idx
        end_offset = tokens[end_pos - 1].end_idx

        parts: list[str] = []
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

        norm = normalized_text
        if norm is None and is_protected:
            norm = reconstructed_text

        return Span(
            start_idx=start_offset,
            end_idx=end_offset,
            original_text=reconstructed_text,
            entity_type=entity_type,
            normalized_text=norm,
            is_protected=is_protected,
            language=self.lang_code,
            confidence=confidence,
            metadata=meta,
        )

    def _detect_existing_numeric_spans(self, tokens: list[Token]) -> list[Span]:
        """Detect existing written ASCII numeric entities (phones, dates, times, decimals, % , currency, plain numbers)."""
        spans: list[Span] = []
        n = len(tokens)
        i = 0

        while i < n:
            token = tokens[i]
            t_text = token.text
            t_lower = t_text.lower()
            # 0. Reduplicated spoken number words joined by hyphen (e.g. "एक-एक", "दो-दो", "तीन-तीन")
            if hasattr(self.language, "is_reduplicated_expression") and (
                "-" in t_text or "–" in t_text or "—" in t_text or "−" in t_text
            ):
                if self.language.is_reduplicated_expression(t_text):
                    spans.append(
                        self._make_span(tokens, i, i + 1, "number", is_protected=True)
                    )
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
                spans.append(
                    self._make_span(tokens, i, end_p, "number", is_protected=True)
                )
                i = end_p
                continue

            # 1. Existing Phone Number with leading '+' or '+91'
            if t_text == "+" or t_text.startswith("+"):
                if (
                    t_text.startswith("+")
                    and len(t_text) >= 10
                    and t_text[1:].isdigit()
                ):
                    # e.g. "+919876543210" as single token
                    if (
                        self.config.preserve_phone_numbers
                        and self.config.preserve_existing_numbers
                    ):
                        spans.append(
                            self._make_span(
                                tokens, i, i + 1, "phone", is_protected=True
                            )
                        )
                    i += 1
                    continue
                if (
                    t_text == "+"
                    and i + 1 < n
                    and self._is_ascii_digits(tokens[i + 1].text)
                ):
                    # e.g. "+ 919876543210" or "+ 91 9876543210"
                    end_p = i + 2
                    if (
                        tokens[i + 1].text in ("91", "1")
                        and i + 2 < n
                        and self._is_ascii_digits(tokens[i + 2].text)
                    ):
                        end_p = i + 3
                    if (
                        self.config.preserve_phone_numbers
                        and self.config.preserve_existing_numbers
                    ):
                        spans.append(
                            self._make_span(
                                tokens, i, end_p, "phone", is_protected=True
                            )
                        )
                    i = end_p
                    continue

            # 2. Existing Hyphenated Phone Number: e.g. "98765-43210" as single token or 3 tokens
            if "-" in t_text:
                parts = t_text.split("-")
                if (
                    len(parts) == 2
                    and all(p.isdigit() for p in parts)
                    and sum(len(p) for p in parts) == 10
                ):
                    if (
                        self.config.preserve_phone_numbers
                        and self.config.preserve_existing_numbers
                    ):
                        spans.append(
                            self._make_span(
                                tokens, i, i + 1, "phone", is_protected=True
                            )
                        )
                    i += 1
                    continue
            if (
                i + 2 < n
                and self._is_ascii_digits(tokens[i].text)
                and tokens[i + 1].text == "-"
                and self._is_ascii_digits(tokens[i + 2].text)
                and len(tokens[i].text) + len(tokens[i + 2].text) == 10
            ):
                if (
                    self.config.preserve_phone_numbers
                    and self.config.preserve_existing_numbers
                ):
                    spans.append(
                        self._make_span(tokens, i, i + 3, "phone", is_protected=True)
                    )
                i += 3
                continue

            # 3. Existing Space-separated Phone Number: e.g. "98765 43210"
            if (
                i + 1 < n
                and self._is_ascii_digits(tokens[i].text)
                and len(tokens[i].text) == 5
                and self._is_ascii_digits(tokens[i + 1].text)
                and len(tokens[i + 1].text) == 5
            ):
                if (
                    self.config.preserve_phone_numbers
                    and self.config.preserve_existing_numbers
                ):
                    spans.append(
                        self._make_span(tokens, i, i + 2, "phone", is_protected=True)
                    )
                i += 2
                continue

            # 4. Existing Date: e.g. "12/08/2026", "12-08-2026", "2026-08-12", "12.08.2026"
            if self._numeric_date_pattern.match(t_text):
                if self.config.preserve_dates and self.config.preserve_existing_numbers:
                    spans.append(
                        self._make_span(tokens, i, i + 1, "date", is_protected=True)
                    )
                i += 1
                continue
            if (
                i + 4 < n
                and self._is_ascii_digits(tokens[i].text)
                and tokens[i + 1].text in ("-", "/", ".")
                and self._is_ascii_digits(tokens[i + 2].text)
                and tokens[i + 3].text in ("-", "/", ".")
                and self._is_ascii_digits(tokens[i + 4].text)
            ):
                joined_date = "".join([t.text for t in tokens[i : i + 5]])
                if self._numeric_date_pattern.match(joined_date):
                    if (
                        self.config.preserve_dates
                        and self.config.preserve_existing_numbers
                    ):
                        spans.append(
                            self._make_span(tokens, i, i + 5, "date", is_protected=True)
                        )
                    i += 5
                    continue

            # 5. Existing Time: e.g. "5:30", "05:30", "5:30 PM", "17:30", "10:10:00", "10:10:00 AM"
            if (
                i + 2 < n
                and self._is_ascii_digits(tokens[i].text)
                and tokens[i + 1].text == ":"
                and self._is_ascii_digits(tokens[i + 2].text)
            ):
                end_t = i + 3
                if (
                    end_t + 1 < n
                    and tokens[end_t].text == ":"
                    and self._is_ascii_digits(tokens[end_t + 1].text)
                ):
                    end_t += 2
                if end_t < n and tokens[end_t].text.lower() in ("am", "pm"):
                    end_t += 1
                if self.config.preserve_times and self.config.preserve_existing_numbers:
                    spans.append(
                        self._make_span(tokens, i, end_t, "time", is_protected=True)
                    )
                i = end_t
                continue

            # 5b. Existing Signed Number/Decimal/%/Currency: e.g. "-5", "- 5", "minus 5", "-5.5", "-25%", "-₹100"
            is_signed_token = (
                t_text.startswith(("-", "−", "–"))
                and len(t_text) > 1
                and self._is_ascii_digits(t_text[1:])
            )
            is_neg = self._is_negative(token) and not self._is_binary_subtraction(
                tokens, i
            )

            if is_signed_token:
                val = f"-{t_text[1:]}"
                if self.config.preserve_existing_numbers:
                    spans.append(
                        self._make_span(
                            tokens,
                            i,
                            i + 1,
                            "number",
                            is_protected=True,
                            is_negative=True,
                            normalized_text=val,
                        )
                    )
                i += 1
                continue

            if is_neg and i + 1 < n:
                # Signed Decimal: e.g. "-12.5", "- 12.5", "minus 12.5"
                if (
                    i + 3 < n
                    and self._is_ascii_digits(tokens[i + 1].text)
                    and tokens[i + 2].text == "."
                    and self._is_ascii_digits(tokens[i + 3].text)
                ):
                    if i + 4 < n and tokens[i + 4].text == "%":
                        if (
                            self.config.preserve_percentages
                            and self.config.preserve_existing_numbers
                        ):
                            val = f"-{tokens[i + 1].text}.{tokens[i + 3].text}%"
                            spans.append(
                                self._make_span(
                                    tokens,
                                    i,
                                    i + 5,
                                    "percentage",
                                    is_protected=True,
                                    is_negative=True,
                                    normalized_text=val,
                                )
                            )
                        i += 5
                        continue
                    if (
                        self.config.preserve_decimals
                        and self.config.preserve_existing_numbers
                    ):
                        val = f"-{tokens[i + 1].text}.{tokens[i + 3].text}"
                        spans.append(
                            self._make_span(
                                tokens,
                                i,
                                i + 4,
                                "decimal",
                                is_protected=True,
                                is_negative=True,
                                normalized_text=val,
                            )
                        )
                    i += 4
                    continue

                # Signed Percentage: e.g. "-25%", "minus 25%"
                if (
                    self._is_ascii_digits(tokens[i + 1].text)
                    and i + 2 < n
                    and tokens[i + 2].text == "%"
                ):
                    if (
                        self.config.preserve_percentages
                        and self.config.preserve_existing_numbers
                    ):
                        val = f"-{tokens[i + 1].text}%"
                        spans.append(
                            self._make_span(
                                tokens,
                                i,
                                i + 3,
                                "percentage",
                                is_protected=True,
                                is_negative=True,
                                normalized_text=val,
                            )
                        )
                    i += 3
                    continue
                if tokens[i + 1].text.endswith("%") and self._is_ascii_digits(
                    tokens[i + 1].text[:-1]
                ):
                    if (
                        self.config.preserve_percentages
                        and self.config.preserve_existing_numbers
                    ):
                        val = f"-{tokens[i + 1].text}"
                        spans.append(
                            self._make_span(
                                tokens,
                                i,
                                i + 2,
                                "percentage",
                                is_protected=True,
                                is_negative=True,
                                normalized_text=val,
                            )
                        )
                    i += 2
                    continue

                # Signed Currency: e.g. "-₹500", "minus ₹500", "-$500", "minus Rs 500"
                curr_symbols = ("₹", "$", "rs", "rs.", "inr", "usd", "eur")
                t1_lower = tokens[i + 1].text.lower()
                if (
                    t1_lower in curr_symbols
                    and i + 2 < n
                    and self._is_ascii_digits(tokens[i + 2].text)
                ):
                    end_c = i + 3
                    dec_c_str = ""
                    if (
                        i + 4 < n
                        and tokens[i + 3].text == "."
                        and self._is_ascii_digits(tokens[i + 4].text)
                    ):
                        end_c = i + 5
                        dec_c_str = f".{tokens[i + 4].text}"
                    if (
                        self.config.preserve_currency_numbers
                        and self.config.preserve_existing_numbers
                    ):
                        sym = tokens[i + 1].text
                        val = f"-{sym}{tokens[i + 2].text}{dec_c_str}"
                        spans.append(
                            self._make_span(
                                tokens,
                                i,
                                end_c,
                                "currency",
                                is_protected=True,
                                is_negative=True,
                                normalized_text=val,
                            )
                        )
                    i = end_c
                    continue
                if (
                    any(tokens[i + 1].text.startswith(s) for s in ("₹", "$"))
                    and len(tokens[i + 1].text) > 1
                    and self._is_ascii_digits(tokens[i + 1].text[1:])
                ):
                    if (
                        self.config.preserve_currency_numbers
                        and self.config.preserve_existing_numbers
                    ):
                        val = f"-{tokens[i + 1].text}"
                        spans.append(
                            self._make_span(
                                tokens,
                                i,
                                i + 2,
                                "currency",
                                is_protected=True,
                                is_negative=True,
                                normalized_text=val,
                            )
                        )
                    i += 2
                    continue
                if (
                    self._is_ascii_digits(tokens[i + 1].text)
                    and i + 2 < n
                    and tokens[i + 2].text.lower() in curr_symbols
                ):
                    if (
                        self.config.preserve_currency_numbers
                        and self.config.preserve_existing_numbers
                    ):
                        val = f"-{tokens[i + 1].text} {tokens[i + 2].text}"
                        spans.append(
                            self._make_span(
                                tokens,
                                i,
                                i + 3,
                                "currency",
                                is_protected=True,
                                is_negative=True,
                                normalized_text=val,
                            )
                        )
                    i += 3
                    continue

                # Signed Plain ASCII Number: e.g. "-5", "- 5", "minus 5", "negative 5"
                if self._is_ascii_digits(tokens[i + 1].text):
                    t1_txt = tokens[i + 1].text
                    if not (
                        len(t1_txt) == 10
                        or (len(t1_txt) == 11 and t1_txt.startswith("0"))
                        or (i + 2 < n and tokens[i + 2].text == ":")
                        or (i + 2 < n and tokens[i + 2].text.lower() in ("am", "pm"))
                    ):
                        if self.config.preserve_existing_numbers:
                            val = f"-{t1_txt}"
                            spans.append(
                                self._make_span(
                                    tokens,
                                    i,
                                    i + 2,
                                    "number",
                                    is_protected=True,
                                    is_negative=True,
                                    normalized_text=val,
                                )
                            )
                        i += 2
                        continue

            # 6. Existing Decimal: e.g. "12.5", "12.50", "3.14", "99.99"
            if (
                i + 2 < n
                and self._is_ascii_digits(tokens[i].text)
                and tokens[i + 1].text == "."
                and self._is_ascii_digits(tokens[i + 2].text)
            ):
                # Check if followed by percentage sign
                if i + 3 < n and tokens[i + 3].text == "%":
                    if (
                        self.config.preserve_percentages
                        and self.config.preserve_existing_numbers
                    ):
                        spans.append(
                            self._make_span(
                                tokens, i, i + 4, "percentage", is_protected=True
                            )
                        )
                    i += 4
                    continue
                if (
                    self.config.preserve_decimals
                    and self.config.preserve_existing_numbers
                ):
                    spans.append(
                        self._make_span(tokens, i, i + 3, "decimal", is_protected=True)
                    )
                i += 3
                continue

            # 7. Existing Percentage: e.g. "25%"
            if (
                self._is_ascii_digits(t_text)
                and i + 1 < n
                and tokens[i + 1].text == "%"
            ):
                if (
                    self.config.preserve_percentages
                    and self.config.preserve_existing_numbers
                ):
                    spans.append(
                        self._make_span(
                            tokens, i, i + 2, "percentage", is_protected=True
                        )
                    )
                i += 2
                continue
            if t_text.endswith("%") and self._is_ascii_digits(t_text[:-1]):
                if (
                    self.config.preserve_percentages
                    and self.config.preserve_existing_numbers
                ):
                    spans.append(
                        self._make_span(
                            tokens, i, i + 1, "percentage", is_protected=True
                        )
                    )
                i += 1
                continue

            # 8. Existing Currency: e.g. "₹500", "Rs 500", "$500", "500 INR"
            curr_symbols = ("₹", "$", "rs", "rs.", "inr", "usd", "eur")
            if (
                t_lower in curr_symbols
                and i + 1 < n
                and self._is_ascii_digits(tokens[i + 1].text)
            ):
                end_c = i + 2
                if (
                    i + 3 < n
                    and tokens[i + 2].text == "."
                    and self._is_ascii_digits(tokens[i + 3].text)
                ):
                    end_c = i + 4
                if (
                    self.config.preserve_currency_numbers
                    and self.config.preserve_existing_numbers
                ):
                    spans.append(
                        self._make_span(tokens, i, end_c, "currency", is_protected=True)
                    )
                i = end_c
                continue
            if (
                any(t_text.startswith(s) for s in ("₹", "$"))
                and len(t_text) > 1
                and self._is_ascii_digits(t_text[1:])
            ):
                if (
                    self.config.preserve_currency_numbers
                    and self.config.preserve_existing_numbers
                ):
                    spans.append(
                        self._make_span(tokens, i, i + 1, "currency", is_protected=True)
                    )
                i += 1
                continue
            if (
                self._is_ascii_digits(t_text)
                and i + 1 < n
                and tokens[i + 1].text.lower() in curr_symbols
            ):
                if (
                    self.config.preserve_currency_numbers
                    and self.config.preserve_existing_numbers
                ):
                    spans.append(
                        self._make_span(tokens, i, i + 2, "currency", is_protected=True)
                    )
                i += 2
                continue

            # 9. Standalone ASCII Phone Number: e.g. "9876543210", "09876543210"
            if self._is_ascii_digits(t_text):
                if len(t_text) == 10 or (len(t_text) == 11 and t_text.startswith("0")):
                    if (
                        self.config.preserve_phone_numbers
                        and self.config.preserve_existing_numbers
                    ):
                        spans.append(
                            self._make_span(
                                tokens, i, i + 1, "phone", is_protected=True
                            )
                        )
                    i += 1
                    continue
                # 10. Standalone Plain ASCII Number/Code/ID/OTP: e.g. "123", "007", "25", "2026"
                if self.config.preserve_existing_numbers:
                    spans.append(
                        self._make_span(tokens, i, i + 1, "number", is_protected=True)
                    )
                i += 1
                continue

            i += 1

        return spans

    def detect(self, tokens: list[Token]) -> list[Span]:
        """Detect candidate entity Spans from tokens and resolve overlaps deterministically.

        Args:
            tokens: Tokenized input list.

        Returns:
            List of detected non-overlapping Span objects.
        """
        if not tokens:
            return []

        candidates: list[Span] = []
        n = len(tokens)

        # First, detect existing protected numeric spans
        existing_spans = self._detect_existing_numeric_spans(tokens)
        candidates.extend(existing_spans)

        # Second, detect spoken entities and mixed spoken/written entities
        def make_span(
            start_pos: int,
            end_pos: int,
            entity_type: str,
            confidence: float = 1.0,
            is_negative: bool = False,
        ) -> Span:
            return self._make_span(
                tokens,
                start_pos,
                end_pos,
                entity_type,
                confidence=confidence,
                is_protected=False,
                is_negative=is_negative,
            )

        i = 0
        while i < n:
            token = tokens[i]

            # 0. Skip reduplicated spoken number expressions (already protected from normalization)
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

            # 0. Phone check with spoken plus prefix (e.g. plus 91... / +91...)
            if (
                token.text.lower() in self._plus_tokens
                and i + 1 < n
                and self._is_num(tokens[i + 1])
            ):
                sub_num_len = self._get_num_sequence_len(tokens, i + 1)
                if sub_num_len >= 1:
                    candidates.append(make_span(i, i + 1 + sub_num_len, "phone"))
                    i += 1 + sub_num_len
                    continue

            # 0b. Spoken Negative Entities: e.g. "minus five", "minus 0.5", "minus twenty five percent", "minus 100 rupees"
            if (
                self._is_negative(token)
                and not self._is_binary_subtraction(tokens, i)
                and i + 1 < n
            ):
                # Currency: [NegativeMarker] [CurrencyKeyword] [NumSequence]
                c_tok = self._clean_tok_text(tokens[i + 1].text)
                if (
                    (
                        c_tok in self._currency_words
                        or c_tok.lower() in self._currency_words
                    )
                    and i + 2 < n
                    and self._is_num(tokens[i + 2])
                ):
                    sub_num_len = self._get_num_sequence_len(tokens, i + 2)
                    candidates.append(
                        make_span(i, i + 2 + sub_num_len, "currency", is_negative=True)
                    )
                    i = i + 2 + sub_num_len
                    continue

                sub_num_len = self._get_num_sequence_len(tokens, i + 1)
                if sub_num_len > 0:
                    next_idx = i + 1 + sub_num_len

                    # Currency: [NegativeMarker] [NumSequence] [CurrencyKeyword]
                    if next_idx < n:
                        c1 = self._clean_tok_text(tokens[next_idx].text)
                        if (
                            c1 in self._currency_words
                            or c1.lower() in self._currency_words
                        ):
                            candidates.append(
                                make_span(i, next_idx + 1, "currency", is_negative=True)
                            )
                            i = next_idx + 1
                            continue

                    # Decimal: [NegativeMarker] [NumSequence] [DecimalIndicator] [NumSequence]
                    if next_idx + 1 < n:
                        dec1 = self._clean_tok_text(tokens[next_idx].text)
                        if (
                            dec1 in self._decimal_indicators
                            or dec1.lower() in self._decimal_indicators
                        ) and self._is_num(tokens[next_idx + 1]):
                            sub_dec_len = self._get_num_sequence_len(
                                tokens, next_idx + 1
                            )
                            end_d = next_idx + 1 + sub_dec_len
                            # Decimal Percentage: e.g. "minus five point five percent"
                            if end_d < n:
                                pct_dec = self._clean_tok_text(tokens[end_d].text)
                                if (
                                    pct_dec in self._percentage_indicators
                                    or pct_dec.lower() in self._percentage_indicators
                                ):
                                    candidates.append(
                                        make_span(
                                            i, end_d + 1, "percentage", is_negative=True
                                        )
                                    )
                                    i = end_d + 1
                                    continue
                            candidates.append(
                                make_span(i, end_d, "decimal", is_negative=True)
                            )
                            i = end_d
                            continue

                    # Percentage: [NegativeMarker] [NumSequence] [PercentageIndicator]
                    if next_idx < n:
                        pct1 = self._clean_tok_text(tokens[next_idx].text)
                        if (
                            pct1 in self._percentage_indicators
                            or pct1.lower() in self._percentage_indicators
                        ):
                            candidates.append(
                                make_span(
                                    i, next_idx + 1, "percentage", is_negative=True
                                )
                            )
                            i = next_idx + 1
                            continue

                    # Plain spoken number: [NegativeMarker] [NumSequence]
                    candidates.append(
                        make_span(i, next_idx, "number", is_negative=True)
                    )
                    i = next_idx
                    continue

            # 1. Standalone Weekday
            if token.text in self._weekdays or token.text.lower() in self._weekdays:
                candidates.append(make_span(i, i + 1, "date"))
                i += 1
                continue

            # 2. Telugu "పావు తక్కువ" [NumSequence]
            if (
                token.text == "పావు"
                and i + 1 < n
                and tokens[i + 1].text == "తక్కువ"
                and i + 2 < n
                and self._is_num(tokens[i + 2])
            ):
                sub_num_len = self._get_num_sequence_len(tokens, i + 2)
                candidates.append(make_span(i, i + 2 + sub_num_len, "time"))
                i = i + 2 + sub_num_len
                continue

            # 3. Currency: [CurrencyKeyword] [NumSequence]
            c_tok = self._clean_tok_text(token.text)
            if (
                (c_tok in self._currency_words or c_tok.lower() in self._currency_words)
                and i + 1 < n
                and self._is_num(tokens[i + 1])
            ):
                sub_num_len = self._get_num_sequence_len(tokens, i + 1)
                candidates.append(make_span(i, i + 1 + sub_num_len, "currency"))
                i = i + 1 + sub_num_len
                continue

            # 4. Contextual Percentage: e.g. "अंडर परसेंट", "हंडर परसेंट", "under percent"
            c_tok_clean = self._clean_tok_text(token.text).lower()
            if c_tok_clean in {"अंडर", "हंडर", "हन्डर", "under"} and i + 1 < n:
                next_tok_c = self._clean_tok_text(tokens[i + 1].text)
                if (
                    next_tok_c in self._percentage_indicators
                    or next_tok_c.lower() in self._percentage_indicators
                ):
                    candidates.append(make_span(i, i + 2, "percentage"))
                    i += 2
                    continue

            # Date: [DateNumSequence] [Month] [DateNumSequence] / [DateNumSequence] [Month]
            date_num_len = self._get_date_num_sequence_len(tokens, i)
            if date_num_len > 0 and i + date_num_len < n:
                m_cand = self._clean_tok_text(tokens[i + date_num_len].text)
                if m_cand in self._months or m_cand.lower() in self._months:
                    next_d_idx = i + date_num_len + 1
                    if next_d_idx < n and self._is_date_num_or_ordinal(
                        tokens[next_d_idx]
                    ):
                        sub_yr_len = self._get_date_num_sequence_len(tokens, next_d_idx)
                        candidates.append(make_span(i, next_d_idx + sub_yr_len, "date"))
                        i = next_d_idx + sub_yr_len
                        continue
                    end_idx = next_d_idx
                    if (
                        end_idx < n
                        and self._clean_tok_text(tokens[end_idx].text).lower()
                        in self._date_words
                    ):
                        end_idx += 1
                    candidates.append(make_span(i, end_idx, "date"))
                    i = end_idx
                    continue

            # Class Ordinal: e.g. "பன்னிரண்டாம் வகுப்பு", "పన్నెండో తరగతి", "ಹನ್ನೆರಡನೇ ತರಗತಿ"
            if self._is_ordinal(token):
                if i + 1 < n:
                    next_w = self._clean_tok_text(tokens[i + 1].text).lower()
                    if next_w in {
                        "తరగతి",
                        "తరగతిలో",
                        "తరగతికి",
                        "వ తరగతి",
                        "వ తరగతిలో",
                        "వ తరగతికి",
                        "వ",
                        "స్థానం",
                        "స్థానంలో",
                        "ర్యాంకు",
                        "ర్యాంక్",
                        "రౌండ్",
                        "రౌండు",
                        "నంబర్",
                        "నంబరు",
                        "రోజు",
                        "రోజున",
                        "సారి",
                        "వారంలో",
                        "వారం",
                        "నెల",
                        "నెలలో",
                        "సంవత్సరం",
                        "భాగం",
                        "అధ్యాయం",
                        "పేజీ",
                        "శ్రేణి",
                        "வகுப்பு",
                        "வகுப்பில்",
                        "ತರಗತಿ",
                        "ತರಗತಿಯ",
                        "ತರಗತಿಯಲ್ಲಿ",
                        "ଶ୍ରେଣୀ",
                        "ଶ୍ରେଣୀରେ",
                        "ସ୍ଥାନ",
                        "ସ୍ଥାନରେ",
                        "ଥର",
                        "ପାହ୍ୟା",
                        "ଭାଗ",
                        "ଅଧ୍ୟାୟ",
                        "ପୃଷ୍ଠା",
                        "ମହଲା",
                        "କକ୍ଷା",
                        "इयत्ता",
                        "वर्ग",
                        "वर्गात",
                        "स्थान",
                        "स्थानावर",
                        "क्रमांक",
                        "फेरी",
                        "मजला",
                        "मजल्यावर",
                        "अध्याय",
                        "भाग",
                        "दिवस",
                        "दिवशी",
                        "वेळ",
                        "वेळी",
                        "कक्षा",
                        "ਜਮਾਤ",
                        "ਦਰਜਾ",
                        "ਥਾਂ",
                        "standard",
                        "grade",
                        "class",
                        "rank",
                        "round",
                        "position",
                        "place",
                        "floor",
                    }:
                        candidates.append(make_span(i, i + 1, "ordinal"))
                        i += 1
                        continue
                is_eng_ord = token.text.lower() in ENGLISH_ORDINALS
                if self.lang_code == "en" or (self.lang_code == "te" and is_eng_ord):
                    is_ordinary_second = False
                    if token.text.lower() == "second":
                        if i > 0 and tokens[i - 1].text.lower() in {
                            "a",
                            "one",
                            "per",
                            "every",
                            "each",
                        }:
                            is_ordinary_second = True
                        elif i + 1 < n and tokens[i + 1].text.lower() in {
                            "hand",
                            "hands",
                        }:
                            is_ordinary_second = True
                    if not is_ordinary_second:
                        candidates.append(make_span(i, i + 1, "ordinal"))
                        i += 1
                        continue

            num_len = self._get_num_sequence_len(tokens, i)

            if num_len > 0:
                next_idx = i + num_len

                # English compound ordinal: e.g. "twenty first", "one hundred and twenty first"
                if (
                    self.lang_code == "en"
                    and next_idx < n
                    and self._is_ordinal(tokens[next_idx])
                ):
                    candidates.append(make_span(i, next_idx + 1, "ordinal"))
                    i = next_idx + 1
                    continue

                # Currency: [NumSequence] [CurrencyKeyword] and? [NumSequence] [CurrencyKeyword]
                if next_idx + 2 < n:
                    c1 = self._clean_tok_text(tokens[next_idx].text)
                    if c1 in self._currency_words or c1.lower() in self._currency_words:
                        sec_num_idx = next_idx + 1
                        if (
                            tokens[sec_num_idx].text.lower() == "and"
                            and sec_num_idx + 1 < n
                            and self._is_num(tokens[sec_num_idx + 1])
                        ):
                            sec_num_idx += 1
                        if self._is_num(tokens[sec_num_idx]):
                            sub_num_len = self._get_num_sequence_len(
                                tokens, sec_num_idx
                            )
                            curr2_idx = sec_num_idx + sub_num_len
                            if curr2_idx < n:
                                c2 = self._clean_tok_text(tokens[curr2_idx].text)
                                if (
                                    c2 in self._currency_words
                                    or c2.lower() in self._currency_words
                                ):
                                    candidates.append(
                                        make_span(i, curr2_idx + 1, "currency")
                                    )
                                    i = curr2_idx + 1
                                    continue

                # Currency: [NumSequence] [CurrencyKeyword]
                if next_idx < n:
                    c1 = self._clean_tok_text(tokens[next_idx].text)
                    if c1 in self._currency_words or c1.lower() in self._currency_words:
                        candidates.append(make_span(i, next_idx + 1, "currency"))
                        i = next_idx + 1
                        continue

                # Duration: [NumSequence] [DurationUnit]
                if next_idx < n:
                    dw = self._clean_tok_text(tokens[next_idx].text)
                    if dw in self._duration_units or dw.lower() in self._duration_units:
                        candidates.append(make_span(i, next_idx + 1, "duration"))
                        i = next_idx + 1
                        continue

                # Time: [NumSequence] [HourConnector] [NumSequence] [MinuteUnit]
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
                        "ನಿಮಿಷ",
                        "ನಿಮಿಷಗಳು",
                        "ನಿಮಿಷದ",
                        "ನಿಮಿಷಗಳ",
                        "ମିନିଟ",
                        "ମିନିଟ୍",
                        "मिनिट",
                        "मिनिटे",
                        "मिनिटात",
                    ):
                        if tokens[min_idx].text in ("నిమిషాలకు", "నిమిషానికి"):
                            candidates.append(make_span(i, min_idx, "time"))
                            i = min_idx
                        else:
                            candidates.append(make_span(i, min_idx + 1, "time"))
                            i = min_idx + 1
                        continue

                # Time: [NumSequence] [TimeModifierSuffix]
                if next_idx < n and tokens[next_idx].text in ("నర", "పావు", "ముప్పావు"):
                    candidates.append(make_span(i, next_idx + 1, "time"))
                    i = next_idx + 1
                    continue

                # Time: [NumSequence] [ClockTimeWord]
                if next_idx < n:
                    tw = self._clean_tok_text(tokens[next_idx].text)
                    if tw in self._hour_connectors or tw in {
                        "बजे",
                        "बजकर",
                        "am",
                        "pm",
                        "AM",
                        "PM",
                        "పీఎం",
                        "ఎమ్",
                        "ఏఎం",
                        "పిఎమ్",
                        "సాయంత్రం",
                        "ఉదయం",
                        "రాత్రి",
                    }:
                        candidates.append(make_span(i, next_idx + 1, "time"))
                        i = next_idx + 1
                        continue

                # Date: [NumSequence] [Month] [NumSequence]
                if next_idx + 1 < n:
                    m1 = self._clean_tok_text(tokens[next_idx].text)
                    if (
                        m1 in self._months or m1.lower() in self._months
                    ) and self._is_num(tokens[next_idx + 1]):
                        sub_num_len = self._get_num_sequence_len(tokens, next_idx + 1)
                        candidates.append(
                            make_span(i, next_idx + 1 + sub_num_len, "date")
                        )
                        i = next_idx + 1 + sub_num_len
                        continue

                # Date: [NumSequence] [Month] (optional DateWord)
                if next_idx < n:
                    m1 = self._clean_tok_text(tokens[next_idx].text)
                    if m1 in self._months or m1.lower() in self._months:
                        end_idx = next_idx + 1
                        if end_idx < n:
                            dw = self._clean_tok_text(tokens[end_idx].text).lower()
                            if dw in self._date_words:
                                end_idx += 1
                        candidates.append(make_span(i, end_idx, "date"))
                        i = end_idx
                        continue

                # Decimal: [NumSequence] [DecimalIndicator] [NumSequence]
                if next_idx + 1 < n:
                    dec1 = self._clean_tok_text(tokens[next_idx].text)
                    if (
                        dec1 in self._decimal_indicators
                        or dec1.lower() in self._decimal_indicators
                    ) and self._is_num(tokens[next_idx + 1]):
                        sub_num_len = self._get_num_sequence_len(tokens, next_idx + 1)
                        end_d = next_idx + 1 + sub_num_len
                        # Check if followed by percentage indicator (e.g. 'five point five percent')
                        if end_d < n:
                            pct_dec = self._clean_tok_text(tokens[end_d].text)
                            if (
                                pct_dec in self._percentage_indicators
                                or pct_dec.lower() in self._percentage_indicators
                            ):
                                candidates.append(make_span(i, end_d + 1, "percentage"))
                                i = end_d + 1
                                continue
                        candidates.append(make_span(i, end_d, "decimal"))
                        i = end_d
                        continue

                # Percentage: [NumSequence] [PercentageIndicator]
                if next_idx < n:
                    pct1 = self._clean_tok_text(tokens[next_idx].text)
                    if (
                        pct1 in self._percentage_indicators
                        or pct1.lower() in self._percentage_indicators
                    ):
                        candidates.append(make_span(i, next_idx + 1, "percentage"))
                        i = next_idx + 1
                        continue

                # Time: [NumSequence] [Period]
                period_len = self._get_period_len(tokens, next_idx)
                if period_len > 0:
                    candidates.append(make_span(i, next_idx + period_len, "time"))
                    i = next_idx + period_len
                    continue

            # Check time modifiers at current position
            if token.text in self._time_modifiers:
                if i + 1 < n and self._is_num(tokens[i + 1]):
                    sub_num_len = self._get_num_sequence_len(tokens, i + 1)
                    t_idx = i + 1 + sub_num_len
                    if t_idx < n:
                        tw_clean = self._clean_tok_text(tokens[t_idx].text)
                        if (
                            tw_clean in self._duration_units
                            or tw_clean.lower() in self._duration_units
                        ):
                            candidates.append(make_span(i, t_idx + 1, "duration"))
                            i = t_idx + 1
                            continue
                        if (
                            tw_clean in self._time_words
                            or tw_clean.lower() in self._time_words
                        ):
                            candidates.append(make_span(i, t_idx + 1, "time"))
                            i = t_idx + 1
                            continue

                if i + 1 < n:
                    tw_clean = self._clean_tok_text(tokens[i + 1].text)
                    if (
                        tw_clean in self._duration_units
                        or tw_clean.lower() in self._duration_units
                    ):
                        candidates.append(make_span(i, i + 2, "duration"))
                        i = i + 2
                        continue
                    if (
                        tw_clean in self._time_words
                        or tw_clean.lower() in self._time_words
                    ):
                        candidates.append(make_span(i, i + 2, "time"))
                        i = i + 2
                        continue

                if (
                    token.text in {"సాడే", "సాడె", "పౌనే"}
                    and i + 1 < n
                    and self._is_num(tokens[i + 1])
                ):
                    sub_num_len = self._get_num_sequence_len(tokens, i + 1)
                    candidates.append(make_span(i, i + 1 + sub_num_len, "time"))
                    i = i + 1 + sub_num_len
                    continue

            # Date: [Month] [DateNumSequence]
            if (
                (token.text in self._months or token.text.lower() in self._months)
                and i + 1 < n
                and self._is_date_num_or_ordinal(tokens[i + 1])
            ):
                sub_num_len = self._get_date_num_sequence_len(tokens, i + 1)
                end_idx = i + 1 + sub_num_len
                if (
                    end_idx < n
                    and tokens[end_idx].text == ","
                    and end_idx + 1 < n
                    and self._is_date_num_or_ordinal(tokens[end_idx + 1])
                ):
                    yr_len = self._get_date_num_sequence_len(tokens, end_idx + 1)
                    end_idx = end_idx + 1 + yr_len
                elif (
                    end_idx < n
                    and self._clean_tok_text(tokens[end_idx].text).lower()
                    in self._date_words
                ):
                    end_idx += 1
                candidates.append(make_span(i, end_idx, "date"))
                i = end_idx
                continue

            # Fallback: process plain number sequence (for spoken numbers / native script / mixed)
            if num_len > 0:
                span_tokens = tokens[i : i + num_len]
                digit_count = 0
                all_single_digits = True
                repeat = 1
                has_double_or_triple = False

                for t in span_tokens:
                    t_text = t.text
                    t_lower = t_text.lower()
                    if t_text in self._double_tokens or t_lower in self._double_tokens:
                        repeat = 2
                        has_double_or_triple = True
                        continue
                    if t_text in self._triple_tokens or t_lower in self._triple_tokens:
                        repeat = 3
                        has_double_or_triple = True
                        continue
                    if t_text.isdigit():
                        digit_count += len(t_text) * repeat
                        if len(t_text) > 1:
                            all_single_digits = False
                    elif t_text in self._digits or t_lower in self._digits:
                        digit_count += 1 * repeat
                    else:
                        digit_count += 1 * repeat
                        all_single_digits = False
                    repeat = 1

                # Check phone context
                has_phone_context = False
                for check_idx in (i - 1, i - 2, i - 3):
                    if check_idx >= 0:
                        if tokens[check_idx].text.lower() in self._phone_context_words:
                            has_phone_context = True
                            break

                # Check OTP context
                has_otp_context = False
                for check_idx in (i - 1, i - 2):
                    if check_idx >= 0:
                        if tokens[check_idx].text.lower() in self._otp_context_words:
                            has_otp_context = True
                            break
                if not has_otp_context and i - 2 >= 0:
                    phrase = (
                        f"{tokens[i - 2].text.lower()} {tokens[i - 1].text.lower()}"
                    )
                    if phrase in self._otp_phrases:
                        has_otp_context = True

                # Classification heuristic
                if (
                    digit_count == 10
                    or (
                        has_phone_context
                        and (
                            8 <= digit_count <= 13
                            or num_len >= 3
                            or has_double_or_triple
                        )
                    )
                    or (has_double_or_triple and digit_count >= 8)
                ):
                    candidates.append(make_span(i, i + num_len, "phone"))
                elif (4 <= digit_count <= 8 and all_single_digits) or (
                    has_otp_context and 4 <= digit_count <= 8
                ):
                    candidates.append(make_span(i, i + num_len, "otp"))
                else:
                    candidates.append(make_span(i, i + num_len, "number"))

                i += num_len
                continue

            i += 1

        return self._resolve_overlaps(candidates)

    def _resolve_overlaps(self, candidates: list[Span]) -> list[Span]:
        """Resolve overlapping candidate spans using deterministic length, priority, and protection criteria."""
        if not candidates:
            return []

        priority_rank = {
            entity_type: rank
            for rank, entity_type in enumerate(self.config.entity_priority)
        }

        # Sort candidates primarily by start_idx ascending,
        # then by length descending (longer spans win),
        # then by entity priority rank ascending,
        # then by is_protected (protected spans prioritized over raw token fragments).
        sorted_candidates = sorted(
            candidates,
            key=lambda s: (
                s.start_idx,
                -(s.end_idx - s.start_idx),
                priority_rank.get(s.entity_type, 99),
                0 if s.is_protected else 1,
            ),
        )

        resolved: list[Span] = []
        for cand in sorted_candidates:
            # Check overlap with already selected spans
            overlaps = False
            for selected in resolved:
                if max(cand.start_idx, selected.start_idx) < min(
                    cand.end_idx, selected.end_idx
                ):
                    overlaps = True
                    break
            if not overlaps:
                resolved.append(cand)

        return sorted(resolved, key=lambda s: s.start_idx)


class BaseIndicEntityDetector(IndicEntityDetector):
    """Alias for IndicEntityDetector for backward compatibility."""

    pass


class HindiEntityDetector(IndicEntityDetector):
    """Devanagari-aware entity detector for Hindi ITN."""

    def __init__(self) -> None:
        """Initialize HindiEntityDetector."""
        super().__init__(lang="hi")


class TeluguEntityDetector(IndicEntityDetector):
    """Telugu-script-aware entity detector for Telugu ITN."""

    def __init__(self) -> None:
        """Initialize TeluguEntityDetector."""
        super().__init__(lang="te")


class KannadaEntityDetector(IndicEntityDetector):
    """Kannada-script-aware entity detector for Kannada ITN."""

    def __init__(self) -> None:
        """Initialize KannadaEntityDetector."""
        super().__init__(lang="kn")


class TamilEntityDetector(IndicEntityDetector):
    """Tamil-script-aware entity detector for Tamil ITN."""

    def __init__(self) -> None:
        """Initialize TamilEntityDetector."""
        super().__init__(lang="ta")


class OdiaEntityDetector(IndicEntityDetector):
    """Odia-script-aware entity detector for Odia ITN."""

    def __init__(self) -> None:
        """Initialize OdiaEntityDetector."""
        super().__init__(lang="or")


class MarathiEntityDetector(IndicEntityDetector):
    """Devanagari-script-aware entity detector for Marathi ITN."""

    def __init__(self) -> None:
        """Initialize MarathiEntityDetector."""
        super().__init__(lang="mr")


class PunjabiEntityDetector(IndicEntityDetector):
    """Gurmukhi-script-aware entity detector for Punjabi ITN."""

    def __init__(self) -> None:
        """Initialize PunjabiEntityDetector."""
        super().__init__(lang="pa")
