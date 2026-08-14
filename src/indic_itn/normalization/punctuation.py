"""Punctuation preservation utilities."""

import re


def clean_punctuation_spacing(text: str) -> str:
    """Ensure spaces around punctuation mark bounds are clean.

    Args:
        text: Input string.

    Returns:
        String with clean punctuation formatting.
    """
    if not text:
        return text

    # Remove extra spaces before closing punctuation
    text = re.sub(r"\s+([,.:;?!%])", r"\1", text)
    # Fix spaces around rupee symbol
    text = re.sub(r"₹\s+(\d)", r"₹\1", text)

    return text
