"""Parser for currency entities in Indic languages (Hindi, Telugu, etc.)."""

from indic_itn.base import Entity
from indic_itn.loader import load_resource
from indic_itn.parsers.base import BaseParser
from indic_itn.parsers.number import NumberParser
from indic_itn.tokenizer import IndicTokenizer


class CurrencyParser(BaseParser):
    """Parser to format spoken currency values into standard currency notation."""

    def __init__(self, lang: str = "hi") -> None:
        """Initializes CurrencyParser with language-specific indicator words.

        Args:
            lang: Language code ("hi", "te", etc.). Defaults to "hi".
        """
        self.lang = lang
        self._tokenizer = IndicTokenizer(lang=lang)
        self._number_parser = NumberParser(lang=lang)

        keywords_res = load_resource(lang, "keywords")
        curr_kw = keywords_res.get("currency", {})
        self._rupee_words = set(curr_kw.get("rupee_words", []))
        self._paise_words = set(curr_kw.get("paise_words", []))

    @property
    def entity_type(self) -> str:
        """The entity type this parser handles.

        Returns:
            The string "currency".
        """
        return "currency"

    def parse(self, entity: Entity) -> str:
        """Parse spoken currency into formatted currency string.

        Args:
            entity: The detected currency Entity.

        Returns:
            The formatted currency string.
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

        # Find rupee and paise segments using indicators
        rupee_idx = -1
        paise_idx = -1
        for idx, token in enumerate(tokens):
            token_lower = token.lower()
            if token_lower in self._rupee_words and rupee_idx == -1:
                rupee_idx = idx
            elif token_lower in self._paise_words and paise_idx == -1:
                paise_idx = idx

        rupee_tokens: list[str] = []
        paise_tokens: list[str] = []
        has_rupee_word = rupee_idx != -1

        if rupee_idx != -1 and paise_idx != -1:
            if rupee_idx == 0:
                rupee_tokens = tokens[1:paise_idx]
                paise_tokens = tokens[paise_idx + 1 :]
            elif paise_idx == 0:
                paise_tokens = tokens[1:rupee_idx]
                rupee_tokens = tokens[rupee_idx + 1 :]
            elif rupee_idx < paise_idx:
                rupee_tokens = tokens[:rupee_idx]
                paise_tokens = tokens[rupee_idx + 1 : paise_idx]
            else:
                paise_tokens = tokens[:paise_idx]
                rupee_tokens = tokens[paise_idx + 1 : rupee_idx]
        elif rupee_idx != -1:
            if rupee_idx == 0:
                rupee_tokens = tokens[1:]
            else:
                rupee_tokens = tokens[:rupee_idx]
        elif paise_idx != -1:
            if paise_idx == 0:
                paise_tokens = tokens[1:]
            else:
                paise_tokens = tokens[:paise_idx]
        else:
            rupee_tokens = tokens

        # Parse rupee and paise values
        rupee_val = 0
        paise_val = 0

        if rupee_tokens and (has_rupee_word or not paise_tokens):
            rupee_str = " ".join(rupee_tokens)
            rupee_val = int(
                self._number_parser.parse(
                    Entity(rupee_str, "number", 0, len(rupee_str))
                ).lstrip("-−–")
            )

        if paise_tokens:
            paise_str = " ".join(paise_tokens)
            paise_val = int(
                self._number_parser.parse(
                    Entity(paise_str, "number", 0, len(paise_str))
                ).lstrip("-−–")
            )

        sign = "-" if is_negative else ""
        # Format output
        if rupee_val > 0 and paise_val > 0:
            return f"{sign}₹{rupee_val}.{paise_val:02d}"
        if rupee_val > 0:
            return f"{sign}₹{rupee_val}"
        if paise_val > 0:
            return f"{sign}₹0.{paise_val:02d}"

        # Fallback if both are 0
        return f"{sign}₹0"


class HindiCurrencyParser(CurrencyParser):
    """Hindi-specific currency parser."""

    def __init__(self) -> None:
        """Initializes HindiCurrencyParser."""
        super().__init__(lang="hi")


class TeluguCurrencyParser(CurrencyParser):
    """Telugu-specific currency parser."""

    def __init__(self) -> None:
        """Initializes TeluguCurrencyParser."""
        super().__init__(lang="te")


class KannadaCurrencyParser(CurrencyParser):
    """Kannada-specific currency parser."""

    def __init__(self) -> None:
        """Initializes KannadaCurrencyParser."""
        super().__init__(lang="kn")


class TamilCurrencyParser(CurrencyParser):
    """Tamil-specific currency parser."""

    def __init__(self) -> None:
        """Initializes TamilCurrencyParser."""
        super().__init__(lang="ta")


class OdiaCurrencyParser(CurrencyParser):
    """Odia-specific currency parser."""

    def __init__(self) -> None:
        """Initializes OdiaCurrencyParser."""
        super().__init__(lang="or")


class MarathiCurrencyParser(CurrencyParser):
    """Marathi-specific currency parser."""

    def __init__(self) -> None:
        """Initializes MarathiCurrencyParser."""
        super().__init__(lang="mr")


class PunjabiCurrencyParser(CurrencyParser):
    """Punjabi-specific currency parser."""

    def __init__(self) -> None:
        """Initializes PunjabiCurrencyParser."""
        super().__init__(lang="pa")
