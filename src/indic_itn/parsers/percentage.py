"""Parser for percentage entities in Indic languages (Hindi, Telugu, etc.)."""

from indic_itn.base import Entity
from indic_itn.loader import load_resource
from indic_itn.parsers.base import BaseParser
from indic_itn.parsers.number import NumberParser
from indic_itn.tokenizer import IndicTokenizer


class PercentageParser(BaseParser):
    """Parser to format spoken percentage expressions into '%' notation."""

    def __init__(self, lang: str = "hi") -> None:
        """Initializes PercentageParser by loading number parser and indicators.

        Args:
            lang: Language code ("hi", "te", etc.). Defaults to "hi".
        """
        self.lang = lang
        self._tokenizer = IndicTokenizer(lang=lang)
        self._number_parser = NumberParser(lang=lang)

        keywords_res = load_resource(lang, "keywords")
        pct_kw = keywords_res.get("percentage", {})
        self._percentage_indicators = set(pct_kw.get("indicators", []))

    @property
    def entity_type(self) -> str:
        """The entity type this parser handles.

        Returns:
            The string "percentage".
        """
        return "percentage"

    def parse(self, entity: Entity) -> str:
        """Parse spoken percentage to '%' formatted expression.

        Args:
            entity: The detected percentage Entity.

        Returns:
            The normalized percentage string.
        """
        tokens = [t.text for t in self._tokenizer.tokenize(entity.text)]

        from indic_itn.core.registry import get_language

        lang_obj = get_language(self.lang)
        is_negative = bool(entity.metadata.get("is_negative"))
        if tokens and lang_obj.is_negative_token(tokens[0]):
            is_negative = True
            tokens = tokens[1:]
        elif is_negative and tokens and lang_obj.is_negative_token(tokens[0]):
            tokens = tokens[1:]

        # Find the indicator token index
        split_idx = -1
        for idx, t in enumerate(tokens):
            if t.lower() in self._percentage_indicators:
                split_idx = idx
                break

        num_tokens = tokens[:split_idx] if split_idx != -1 else tokens

        if not num_tokens:
            return "-0%" if is_negative else "0%"

        asr_hundred_variants = {"अंडर", "हंडर", "हन्डर", "under"}
        if len(num_tokens) == 1 and num_tokens[0].lower() in asr_hundred_variants:
            parsed_num = "100"
        else:
            num_str = " ".join(num_tokens)
            parsed_num = self._number_parser.parse(
                Entity(num_str, "number", 0, len(num_str))
            ).lstrip("-−–")
        sign = "-" if is_negative else ""
        return f"{sign}{parsed_num}%"


class HindiPercentageParser(PercentageParser):
    """Hindi-specific percentage parser."""

    def __init__(self) -> None:
        """Initializes HindiPercentageParser."""
        super().__init__(lang="hi")


class TeluguPercentageParser(PercentageParser):
    """Telugu-specific percentage parser."""

    def __init__(self) -> None:
        """Initializes TeluguPercentageParser."""
        super().__init__(lang="te")


class KannadaPercentageParser(PercentageParser):
    """Kannada-specific percentage parser."""

    def __init__(self) -> None:
        """Initializes KannadaPercentageParser."""
        super().__init__(lang="kn")


class TamilPercentageParser(PercentageParser):
    """Tamil-specific percentage parser."""

    def __init__(self) -> None:
        """Initializes TamilPercentageParser."""
        super().__init__(lang="ta")


class OdiaPercentageParser(PercentageParser):
    """Odia-specific percentage parser."""

    def __init__(self) -> None:
        """Initializes OdiaPercentageParser."""
        super().__init__(lang="or")


class MarathiPercentageParser(PercentageParser):
    """Marathi-specific percentage parser."""

    def __init__(self) -> None:
        """Initializes MarathiPercentageParser."""
        super().__init__(lang="mr")


class PunjabiPercentageParser(PercentageParser):
    """Punjabi-specific percentage parser."""

    def __init__(self) -> None:
        """Initializes PunjabiPercentageParser."""
        super().__init__(lang="pa")
