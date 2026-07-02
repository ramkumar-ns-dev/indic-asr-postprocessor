"""Tokenizer implementation for Hindi text."""

import re

from indic_itn.base import BaseTokenizer, Token


class HindiTokenizer(BaseTokenizer):
    """Devanagari-aware tokenizer for Hindi ASR text.

    Splits the text into words and punctuation while preserving character
    offsets. Diacritics and combining marks (matras and virama) are kept
    attached to their base characters.
    """

    def __init__(self) -> None:
        """Initializes the HindiTokenizer with Devanagari regex pattern."""
        # \u0900-\u0963 and \u0966-\u097F match all Devanagari chars except the
        # Dandis (U+0964 and U+0965), which are split off as separate
        # punctuation tokens.
        self._pattern = re.compile(r"[\u0900-\u0963\u0966-\u097F\w]+|[^\s]")

    def tokenize(self, text: str) -> list[Token]:
        """Tokenize raw Hindi text into Token objects preserving character offsets.

        Args:
            text: The spoken Hindi ASR text to tokenize.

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
