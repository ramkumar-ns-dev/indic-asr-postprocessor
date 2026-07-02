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

        # Extract period word if any
        period_word = None
        period_is_prefix = False
        for idx, t in enumerate(tokens):
            if t.lower() in self._period_words:
                period_word = t
                if idx < len(tokens) / 2:
                    period_is_prefix = True
                break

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
                num_tokens = [
                    tok
                    for tok in tokens[modifier_idx + 1 :]
                    if tok.lower() not in self._unit_words
                    and tok.lower() not in self._period_words
                ]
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
            if period_word:
                if period_is_prefix:
                    return f"{period_word} {formatted_time}"
                return f"{formatted_time} {period_word}"
            return formatted_time

        # Check for "बजकर" or "बजे" segmenting
        has_bajkar = "बजकर" in tokens
        has_baje = "बजे" in tokens

        if has_bajkar:
            bajkar_idx = tokens.index("बजकर")
            left_tokens = [
                t for t in tokens[:bajkar_idx] if t.lower() not in self._period_words
            ]
            right_tokens = [
                t
                for t in tokens[bajkar_idx + 1 :]
                if t.lower() not in self._unit_words
                and t.lower() not in self._period_words
            ]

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
            if period_word:
                if period_is_prefix:
                    return f"{period_word} {formatted_time}"
                return f"{formatted_time} {period_word}"
            return formatted_time

        if has_baje:
            baje_idx = tokens.index("बजे")
            left_tokens = [
                t for t in tokens[:baje_idx] if t.lower() not in self._period_words
            ]

            hour_str = " ".join(left_tokens)
            hour_val = int(
                self._number_parser.parse(Entity(hour_str, "number", 0, len(hour_str)))
            )

            formatted_time = f"{hour_val}:00"
            if period_word:
                if period_is_prefix:
                    return f"{period_word} {formatted_time}"
                return f"{formatted_time} {period_word}"
            return formatted_time

        # Check for period + number clock time fallback (e.g., 5 pm, सुबह पांच)
        num_tokens = [
            t
            for t in tokens
            if t.lower() not in self._unit_words and t.lower() not in self._period_words
        ]
        if num_tokens and period_word:
            num_str = " ".join(num_tokens)
            hour_val = int(
                self._number_parser.parse(Entity(num_str, "number", 0, len(num_str)))
            )
            formatted_time = f"{hour_val}:00"
            if period_is_prefix:
                return f"{period_word} {formatted_time}"
            return f"{formatted_time} {period_word}"

        # Check for duration fallback (e.g. पांच मिनट)
        num_tokens = [
            t
            for t in tokens
            if t.lower() not in self._unit_words and t.lower() not in self._period_words
        ]
        unit_toks = [t for t in tokens if t.lower() in self._unit_words]

        if num_tokens and unit_toks:
            num_str = " ".join(num_tokens)
            parsed_num = self._number_parser.parse(
                Entity(num_str, "number", 0, len(num_str))
            )
            unit_str = " ".join(unit_toks)
            return f"{parsed_num} {unit_str}"

        return entity.text
