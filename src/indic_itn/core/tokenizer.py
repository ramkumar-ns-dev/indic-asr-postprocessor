"""Tokenizer implementation for Indic text (Hindi, Telugu, Kannada, Tamil, etc.)."""

import re

from indic_itn.core.registry import get_language
from indic_itn.core.token import Token


class RegexTokenizer:
    """Script-aware tokenizer using compiled regex patterns."""

    def __init__(self, pattern: re.Pattern[str] | str) -> None:
        """Initialize RegexTokenizer with a pattern string or compiled regex."""
        if isinstance(pattern, str):
            self._pattern = re.compile(pattern)
        else:
            self._pattern = pattern

    def tokenize(self, text: str) -> list[Token]:
        """Tokenize text into Token objects preserving character offsets.

        Args:
            text: The input string.

        Returns:
            List of Token objects with start_idx and end_idx offsets.
        """
        tokens: list[Token] = []
        if not text:
            return tokens

        for match in self._pattern.finditer(text):
            val = match.group()
            start = match.start()
            end = match.end()
            tok_type = "digit" if val.isdigit() else "word"
            tokens.append(
                Token(
                    text=val,
                    start_idx=start,
                    end_idx=end,
                    token_type=tok_type,
                )
            )

        return tokens


class IndicTokenizer(RegexTokenizer):
    """Language-aware tokenizer for Indic scripts and English code-mixing."""

    def __init__(self, lang: str = "hi") -> None:
        """Initialize IndicTokenizer for specified language code."""
        self.lang = lang
        language_plugin = get_language(lang)
        raw_pattern = language_plugin._keywords_res.get(
            "script_range", r"[\u0900-\u0963\u0966-\u0D7F\w]+|[^\s]"
        )
        if r"\u200c" not in raw_pattern:
            script_pattern = raw_pattern.replace(
                r"\w]+", r"\w\u200b-\u200f\ufeff\u00ad]+"
            )
        else:
            script_pattern = raw_pattern
        super().__init__(re.compile(script_pattern))


class HindiTokenizer(IndicTokenizer):
    """Devanagari-aware tokenizer for Hindi ASR text."""

    def __init__(self) -> None:
        """Initialize HindiTokenizer."""
        super().__init__(lang="hi")


class TeluguTokenizer(IndicTokenizer):
    """Telugu-script-aware tokenizer for Telugu ASR text."""

    def __init__(self) -> None:
        """Initialize TeluguTokenizer."""
        super().__init__(lang="te")


class KannadaTokenizer(IndicTokenizer):
    """Kannada-script-aware tokenizer for Kannada ASR text."""

    def __init__(self) -> None:
        """Initialize KannadaTokenizer."""
        super().__init__(lang="kn")


class TamilTokenizer(IndicTokenizer):
    """Tamil-script-aware tokenizer for Tamil ASR text."""

    def __init__(self) -> None:
        """Initialize TamilTokenizer."""
        super().__init__(lang="ta")


class OdiaTokenizer(IndicTokenizer):
    """Odia-script-aware tokenizer for Odia ASR text."""

    def __init__(self) -> None:
        """Initialize OdiaTokenizer."""
        super().__init__(lang="or")


class MarathiTokenizer(IndicTokenizer):
    """Devanagari-script-aware tokenizer for Marathi ASR text."""

    def __init__(self) -> None:
        """Initialize MarathiTokenizer."""
        super().__init__(lang="mr")


class PunjabiTokenizer(IndicTokenizer):
    """Gurmukhi-script-aware tokenizer for Punjabi ASR text."""

    def __init__(self) -> None:
        """Initialize PunjabiTokenizer."""
        super().__init__(lang="pa")
