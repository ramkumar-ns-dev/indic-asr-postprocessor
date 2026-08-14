"""Invariant and property-based test suite verifying surrounding text preservation."""

import pytest
from indic_itn import IndicITNEngine


@pytest.mark.parametrize(
    ("prefix", "numeric_phrase", "suffix", "lang"),
    [
        (
            "please call me at",
            "nine eight seven six five four three two one zero",
            "tomorrow morning",
            "hi",
        ),
        ("I have paid", "five hundred rupees", "for the subscription", "hi"),
        ("appointment scheduled for", "twenty fifth August", "at the clinic", "hi"),
        (
            "என் போன் நம்பர்",
            "ஒன்பது எட்டு ஏழு ஆறு ஐந்து நான்கு மூன்று இரண்டு ஒன்று பூஜ்யம்",
            "நாளை",
            "ta",
        ),
        (
            "నా ఫోన్ నంబర్",
            "తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా",
            "రేపు",
            "te",
        ),
        (
            "ನನ್ನ ಫೋನ್ ನಂಬರ್",
            "ಒಂಬತ್ತು ಎಂಟು ಏಳು ಆರು ಐದು ನಾಲ್ಕು ಮೂರು ಎರಡು ಒಂದು ಶೂನ್ಯ",
            "ನಾಳೆ",
            "kn",
        ),
    ],
)
def test_prefix_suffix_preservation_invariant(
    prefix: str, numeric_phrase: str, suffix: str, lang: str
) -> None:
    """Verify strictly that prefix and suffix words surrounding any numeric expression remain 100% untouched."""
    engine = IndicITNEngine(lang=lang)
    full_text = f"{prefix} {numeric_phrase} {suffix}"

    result = engine.normalize(full_text)

    # Prefix must be preserved at start
    assert result.startswith(
        prefix
    ), f"Prefix '{prefix}' was mutated or removed! Result: '{result}'"
    # Suffix must be preserved at end
    assert result.endswith(
        suffix
    ), f"Suffix '{suffix}' was mutated or removed! Result: '{result}'"


def test_non_numeric_sentence_invariance() -> None:
    """Verify that sentences with zero numeric entities are returned 100% unchanged."""
    engine = IndicITNEngine(lang="hi")
    sentence = "यह साधारण वाक्य है जिसमें कोई संख्या नहीं है।"
    assert engine.normalize(sentence) == sentence
