"""Parser for time entities in Hindi."""

from indic_itn.base import Entity
from indic_itn.parsers.base import BaseParser
from indic_itn.parsers.number import NumberParser
from indic_itn.tokenizer import HindiTokenizer


class TimeParser(BaseParser):
    """Parser to format spoken time expressions into HH:MM format."""

    def __init__(self) -> None:
        """Initializes the TimeParser by loading helper tools."""
        self._number_parser = NumberParser()
        self._modifiers = {
            "साढ़े": 30,
            "साढ़े": 30,
            "सवा": 15,
            "पौने": 45,
            "डेढ़": 30,
            "डेढ़": 30,
            "ढाई": 30,
        }
        self._period_words = {
            "सुबह",
            "शाम",
            "दोपहर",
            "रात",
            "am",
            "pm",
            "AM",
            "PM",
        }
        self._unit_words = {
            "बजे",
            "बजकर",
            "मिनट",
            "सेकंड",
            "सेकण्ड",
            "घंटे",
            "घण्टे",
            "घंटा",
            "घण्टा",
        }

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
        tokenizer = HindiTokenizer()
        tokens = [t.text for t in tokenizer.tokenize(entity.text)]

        # Extract period word if any (handling 1, 2, or 4 tokens)
        period_word = None
        period_is_prefix = False
        period_idx = -1
        period_tokens_count = 0

        for idx in range(len(tokens)):
            t1 = tokens[idx].lower()
            if t1 in self._period_words or t1 in {"पीएम", "एएम"}:
                period_word = tokens[idx]
                period_idx = idx
                period_tokens_count = 1
                period_is_prefix = period_idx == 0
                break
            if idx + 1 < len(tokens):
                t2 = tokens[idx + 1].lower()
                if (t1 == "पी" and t2 == "एम") or (t1 == "ए" and t2 == "एम"):
                    period_word = f"{tokens[idx]} {tokens[idx + 1]}"
                    period_idx = idx
                    period_tokens_count = 2
                    period_is_prefix = period_idx == 0
                    break
            if idx + 3 < len(tokens):
                t2 = tokens[idx + 1]
                t3 = tokens[idx + 2].lower()
                t4 = tokens[idx + 3]
                if (t1 == "पी" and t2 == "." and t3 == "एम" and t4 == ".") or (
                    t1 == "ए" and t2 == "." and t3 == "एम" and t4 == "."
                ):
                    period_word = "".join(tokens[idx : idx + 4])
                    period_idx = idx
                    period_tokens_count = 4
                    period_is_prefix = period_idx == 0
                    break

        # Map to normalized English AM/PM suffix if it matches devanagari period strings
        normalized_period = period_word
        if period_word:
            p_clean = period_word.lower().replace(" ", "").replace(".", "")
            if p_clean in ("pm", "पीएम"):
                normalized_period = "pm"
            elif p_clean in ("am", "एएम"):
                normalized_period = "am"

        # Helper to filter tokens excluding unit words and the period word tokens range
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
                if tok.lower() in self._unit_words:
                    continue
                res.append(tok)
            return res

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

            if modifier in ("डेढ़", "डेढ़"):
                hour = 1
            elif modifier == "ढाई":
                hour = 2
            else:
                # E.g. साढ़े पांच, सवा पांच, पौने छह
                # Hour is the next number token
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
                    if modifier == "पौने":
                        hour = next_hour - 1
                        if hour <= 0:
                            hour = 12
                    else:
                        hour = next_hour

            formatted_time = f"{hour}:{minute:02d}"
            if normalized_period:
                if period_is_prefix:
                    return f"{normalized_period} {formatted_time}"
                return f"{formatted_time} {normalized_period}"
            return formatted_time

        # Check for "बजकर" or "बजे" segmenting
        has_bajkar = "बजकर" in tokens
        has_baje = "बजे" in tokens

        if has_bajkar:
            bajkar_idx = tokens.index("बजकर")
            left_tokens = get_clean_num_tokens(tokens[:bajkar_idx])
            right_tokens = get_clean_num_tokens(
                tokens[bajkar_idx + 1 :], bajkar_idx + 1
            )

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

            formatted_time = f"{hour_val}:{minute_val:02d}"
            if normalized_period:
                if period_is_prefix:
                    return f"{normalized_period} {formatted_time}"
                return f"{formatted_time} {normalized_period}"
            return formatted_time

        if has_baje:
            baje_idx = tokens.index("बजे")
            left_tokens = get_clean_num_tokens(tokens[:baje_idx])

            hour_str = " ".join(left_tokens)
            hour_val = int(
                self._number_parser.parse(Entity(hour_str, "number", 0, len(hour_str)))
            )

            formatted_time = f"{hour_val}:00"
            if normalized_period:
                if period_is_prefix:
                    return f"{normalized_period} {formatted_time}"
                return f"{formatted_time} {normalized_period}"
            return formatted_time
        # Check for period + number clock time fallback
        # (e.g., 5 pm, सुबह पांच, पाँच बीस पी एम)
        num_tokens = get_clean_num_tokens(tokens)
        if num_tokens and period_word:
            # Case 1: [Hour] [Minute] [Period] (e.g. पाँच बीस पी एम -> 5:20 pm)
            if len(num_tokens) == 2 and not has_bajkar and not has_baje:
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
                formatted_time = f"{hour_val}:{minute_val:02d}"
                if period_is_prefix:
                    return f"{normalized_period} {formatted_time}"
                return f"{formatted_time} {normalized_period}"

            # Case 2: [Hour] [Period] (e.g. पांच पी एम -> 5:00 pm)
            num_str = " ".join(num_tokens)
            hour_val = int(
                self._number_parser.parse(Entity(num_str, "number", 0, len(num_str)))
            )
            formatted_time = f"{hour_val}:00"
            if period_is_prefix:
                return f"{normalized_period} {formatted_time}"
            return f"{formatted_time} {normalized_period}"

        # Check for duration fallback (e.g. पांच मिनट)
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
