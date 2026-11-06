"""Tokenizer implementation for Indic text (Hindi, Telugu, Kannada, etc.)."""

import re

from indic_itn.base import BaseTokenizer, Token
from indic_itn.loader import load_resource


class RegexTokenizer(BaseTokenizer):
    """Script-aware tokenizer using regex patterns."""

    def __init__(self, pattern: re.Pattern[str]) -> None:
        """Initializes RegexTokenizer with a compiled regex pattern.

        Args:
            pattern: The compiled regex pattern for matching word tokens.
        """
        self._pattern = pattern

    def tokenize(self, text: str) -> list[Token]:
        """Tokenize text into Token objects preserving character offsets.

        Args:
            text: The spoken ASR text to tokenize.

        Returns:
            A list of Token objects.
        """
        tokens: list[Token] = []
        if not text:
            return tokens

        for match in self._pattern.finditer(text):
            val = match.group()
            start = match.start()
            end = match.end()
            tokens.append(Token(text=val, start_idx=start, end_idx=end))

        return tokens


class IndicTokenizer(RegexTokenizer):
    """Data-driven tokenizer for any Indic language based on resource keywords."""

    def __init__(self, lang: str = "hi") -> None:
        """Initializes IndicTokenizer for the specified language.

        Args:
            lang: Language code ("hi", "te", "kn", etc.). Defaults to "hi".
        """
        self.lang = lang
        keywords_res = load_resource(lang, "keywords")
        script_pattern = keywords_res.get(
            "script_range", r"[\u0900-\u0963\u0966-\u0D7F\w]+|[^\s]"
        )
        super().__init__(re.compile(script_pattern))


class HindiTokenizer(IndicTokenizer):
    """Devanagari-aware tokenizer for Hindi ASR text."""

    def __init__(self) -> None:
        """Initializes HindiTokenizer."""
        super().__init__(lang="hi")


class TeluguTokenizer(IndicTokenizer):
    """Telugu-script-aware tokenizer for Telugu ASR text."""

    def __init__(self) -> None:
        """Initializes TeluguTokenizer."""
        super().__init__(lang="te")


class KannadaTokenizer(IndicTokenizer):
    """Kannada-script-aware tokenizer for Kannada ASR text."""

    def __init__(self) -> None:
        """Initializes KannadaTokenizer."""
        super().__init__(lang="kn")


class TamilTokenizer(IndicTokenizer):
    """Tamil-script-aware tokenizer for Tamil ASR text."""

    def __init__(self) -> None:
        """Initializes TamilTokenizer."""
        super().__init__(lang="ta")


class EnglishTokenizer(IndicTokenizer):
    """Latin-script-aware tokenizer for English ASR text."""

    def __init__(self) -> None:
        """Initializes EnglishTokenizer."""
        super().__init__(lang="en")


class OdiaTokenizer(IndicTokenizer):
    """Odia-script-aware tokenizer for Odia ASR text."""

    def __init__(self) -> None:
        """Initializes OdiaTokenizer."""
        super().__init__(lang="or")


class MarathiTokenizer(IndicTokenizer):
    """Devanagari-script-aware tokenizer for Marathi ASR text."""

    def __init__(self) -> None:
        """Initializes MarathiTokenizer."""
        super().__init__(lang="mr")


class PunjabiTokenizer(IndicTokenizer):
    """Gurmukhi-script-aware tokenizer for Punjabi ASR text."""

    def __init__(self) -> None:
        """Initializes PunjabiTokenizer."""
        super().__init__(lang="pa")
