"""Whitespace normalization utilities."""

import re


def normalize_whitespace(text: str) -> str:
    """Normalize internal multiple spaces while preserving single spaces and punctuation.

    Args:
        text: Input string.

    Returns:
        String with extra spaces cleaned.
    """
    if not text:
        return text
    # Replace multiple contiguous spaces with a single space
    cleaned = re.sub(r"[ \t]+", " ", text)
    return cleaned.strip()
