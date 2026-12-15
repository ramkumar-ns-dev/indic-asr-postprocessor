"""Parser for date entities in Indic languages (Hindi, Telugu, etc.)."""

from indic_itn.base import Entity
from indic_itn.loader import load_resource
from indic_itn.parsers.base import BaseParser
from indic_itn.parsers.number import NumberParser
from indic_itn.tokenizer import IndicTokenizer


class DateParser(BaseParser):
    """Parser to format spoken dates into standardized representations."""

    def __init__(self, lang: str = "hi") -> None:
        """Initializes DateParser by loading temporal resources.

        Args:
            lang: Language code ("hi", "te", etc.). Defaults to "hi".
        """
        self.lang = lang
        self._tokenizer = IndicTokenizer(lang=lang)
        self._number_parser = NumberParser(lang=lang)

        temporal_res = load_resource(lang, "temporal")
        self._months = set(temporal_res.get("months", {}).keys())
        self._date_words = set(w.lower() for w in temporal_res.get("date_words", []))

    @property
    def entity_type(self) -> str:
        """The entity type this parser handles.

        Returns:
            The string "date".
        """
        return "date"

    def parse(self, entity: Entity) -> str:
        """Parse spoken date representations to standardized format.

        Args:
            entity: The detected date Entity.

        Returns:
            The normalized date string.
        """
        tokens = [t.text for t in self._tokenizer.tokenize(entity.text)]

        # Find month token index
        month_idx = -1
        for idx, t in enumerate(tokens):
            if t in self._months or t.lower() in self._months:
                month_idx = idx
                break

        if month_idx == -1:
            # Standalone weekday or numeric date formatting
            return entity.text

        left_tokens = [
            t for t in tokens[:month_idx] if t.lower() not in self._date_words
        ]
        right_tokens = [
            t for t in tokens[month_idx + 1 :] if t.lower() not in self._date_words
        ]
        month_word = tokens[month_idx]

        # Scenario 1: Month is preceded by Day (e.g. పచ్చిస్ డిసెంబర్ రెండు వేల ఇరవై ఐదు)
        if left_tokens:
            day_str = " ".join(left_tokens)
            day_num = self._number_parser.parse(
                Entity(day_str, "number", 0, len(day_str))
            )
            if day_num == "0":
                from indic_itn.core.registry import get_language

                day_val = get_language(self.lang).parse_ordinal_to_int(day_str)
                if day_val is not None and day_val > 0:
                    day_num = str(day_val)

            if right_tokens:
                year_str = " ".join(right_tokens)
                year_num = self._number_parser.parse(
                    Entity(year_str, "number", 0, len(year_str))
                )
                return f"{day_num} {month_word} {year_num}"
            return f"{day_num} {month_word}"

        # Scenario 2: Month is followed by Day (e.g. డిసెంబర్ ఇరవై ఐదు)
        if right_tokens:
            if getattr(self, "lang", "") == "ta" and len(right_tokens) >= 2:
                for split in range(1, len(right_tokens)):
                    d_tokens = right_tokens[:split]
                    y_tokens = right_tokens[split:]
                    d_str = " ".join(d_tokens)
                    day_num = self._number_parser.parse(
                        Entity(d_str, "number", 0, len(d_str))
                    )
                    if day_num == "0":
                        from indic_itn.core.registry import get_language

                        day_val = get_language(self.lang).parse_ordinal_to_int(d_str)
                        if day_val is not None and day_val > 0:
                            day_num = str(day_val)
                    if day_num and day_num.isdigit() and 1 <= int(day_num) <= 31:
                        y_str = " ".join(y_tokens)
                        year_num = self._number_parser.parse(
                            Entity(y_str, "number", 0, len(y_str))
                        )
                        if (
                            year_num
                            and year_num.isdigit()
                            and 100 <= int(year_num) <= 9999
                        ):
                            return f"{month_word} {day_num} {year_num}"

            day_str = " ".join(right_tokens)
            day_num = self._number_parser.parse(
                Entity(day_str, "number", 0, len(day_str))
            )
            if day_num == "0":
                from indic_itn.core.registry import get_language

                day_val = get_language(self.lang).parse_ordinal_to_int(day_str)
                if day_val is not None and day_val > 0:
                    day_num = str(day_val)
            return f"{month_word} {day_num}"

        return month_word


class HindiDateParser(DateParser):
    """Hindi-specific date parser."""

    def __init__(self) -> None:
        """Initializes HindiDateParser."""
        super().__init__(lang="hi")


class TeluguDateParser(DateParser):
    """Telugu-specific date parser."""

    def __init__(self) -> None:
        """Initializes TeluguDateParser."""
        super().__init__(lang="te")


class KannadaDateParser(DateParser):
    """Kannada-specific date parser."""

    def __init__(self) -> None:
        """Initializes KannadaDateParser."""
        super().__init__(lang="kn")


class TamilDateParser(DateParser):
    """Tamil-specific date parser."""

    def __init__(self) -> None:
        """Initializes TamilDateParser."""
        super().__init__(lang="ta")


class OdiaDateParser(DateParser):
    """Odia-specific date parser."""

    def __init__(self) -> None:
        """Initializes OdiaDateParser."""
        super().__init__(lang="or")


class MarathiDateParser(DateParser):
    """Marathi-specific date parser."""

    def __init__(self) -> None:
        """Initializes MarathiDateParser."""
        super().__init__(lang="mr")


class PunjabiDateParser(DateParser):
    """Punjabi-specific date parser."""

    def __init__(self) -> None:
        """Initializes PunjabiDateParser."""
        super().__init__(lang="pa")
