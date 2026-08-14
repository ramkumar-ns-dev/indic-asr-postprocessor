"""Tests for fuzzy matching bounds, safety invariants, and Unicode variations."""

from indic_itn import TamilITN
from indic_itn.core.cross_script import CrossScriptEnglishLexiconResolver


def test_zero_width_character_handling() -> None:
    """Ensure tokens with zero-width spaces, ZWNJ, and formatting marks resolve cleanly."""
    ta = TamilITN()
    # "ஹண்ட்ரட்" with embedded zero-width space and joiners
    dirty_text = "நான் பள்ளியில் ஹண்\u200cட்ரட் பர்செ\u200dண்ட் மார்க்கெடுத்தேன்"
    expected = "நான் பள்ளியில் 100% மார்க்கெடுத்தேன்"
    assert ta.normalize(dirty_text) == expected


def test_unknown_words_never_converted() -> None:
    """Ensure arbitrary native words are never destructive-guessed as numbers."""
    ta = TamilITN()
    resolver = CrossScriptEnglishLexiconResolver.get_instance("ta")

    native_words = ["வணக்கம்", "பள்ளி", "ஆசிரியர்", "தமிழ்", "சென்னை", "வீடு", "நாடு"]
    for w in native_words:
        res = resolver.resolve(w)
        assert res.canonical_token is None
        assert ta.normalize(w) == w


def test_preserved_existing_numeric_spans_invariants() -> None:
    """Ensure existing written numeric patterns are never corrupted."""
    ta = TamilITN()
    test_cases = [
        "100",
        "25",
        "5.5",
        "9876543210",
        "25%",
        "₹500",
        "12/08/2026",
        "5:30 PM",
    ]
    for text in test_cases:
        assert ta.normalize(text) == text
