"""Postprocessing entry point for final output formatting."""

from indic_itn.normalization.punctuation import clean_punctuation_spacing
from indic_itn.normalization.whitespace import normalize_whitespace


def postprocess_text(text: str) -> str:
    """Apply final whitespace and punctuation postprocessing.

    Args:
        text: Normalized transcript string.

    Returns:
        Final clean text.
    """
    if not text:
        return text

    step1 = normalize_whitespace(text)
    step2 = clean_punctuation_spacing(step1)
    return step2
