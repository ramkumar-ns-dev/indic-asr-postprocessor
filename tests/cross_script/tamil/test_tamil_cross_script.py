"""Dedicated test suite for Tamil Cross-Script English ITN normalization."""

import pytest
from indic_itn import TamilITN
from indic_itn.config.defaults import PipelineConfig


@pytest.fixture
def itn() -> TamilITN:
    """Fixture providing a TamilITN normalizer."""
    return TamilITN()


def test_tamil_percentage_mandatory(itn: TamilITN) -> None:
    """Test: நான் பள்ளியில் ஹண்ட்ரட் பர்செண்ட் மார்க்கெடுத்தேன் -> நான் பள்ளியில் 100% மார்க்கெடுத்தேன்."""
    text = "நான் பள்ளியில் ஹண்ட்ரட் பர்செண்ட் மார்க்கெடுத்தேன்"
    expected = "நான் பள்ளியில் 100% மார்க்கெடுத்தேன்"
    assert itn.normalize(text) == expected


def test_tamil_phone_number_mandatory(itn: TamilITN) -> None:
    """Test: என் போன் நம்பர் நைன் ஃபைவ் டபுள் சிக்ஸ் எயிட் ஃபைவ் 0 த்ரீ ஒன் டூ -> என் போன் நம்பர் 9566850312."""
    text = "என் போன் நம்பர் நைன் ஃபைவ் டபுள் சிக்ஸ் எயிட் ஃபைவ் 0 த்ரீ ஒன் டூ"
    expected = "என் போன் நம்பர் 9566850312"
    assert itn.normalize(text) == expected


def test_tamil_age_number(itn: TamilITN) -> None:
    """Test: எனக்கு ட்வென்டி ஃபைவ் வயது -> எனக்கு 25 வயது."""
    text = "எனக்கு ட்வென்டி ஃபைவ் வயது"
    expected = "எனக்கு 25 வயது"
    assert itn.normalize(text) == expected


def test_tamil_currency(itn: TamilITN) -> None:
    """Test: விலை ஃபைவ் ஹண்ட்ரட் ரூபீஸ் -> விலை ₹500."""
    text = "விலை ஃபைவ் ஹண்ட்ரட் ரூபீஸ்"
    expected = "விலை ₹500"
    assert itn.normalize(text) == expected


def test_tamil_decimal_percentage(itn: TamilITN) -> None:
    """Test: நைன் பாயிண்ட் ஃபைவ் பர்செண்ட் -> 9.5%."""
    text = "நைன் பாயிண்ட் ஃபைவ் பர்செண்ட்"
    expected = "9.5%"
    assert itn.normalize(text) == expected


def test_tamil_double_triple(itn: TamilITN) -> None:
    """Test double and triple modifiers."""
    assert itn.normalize("டபுள் சிக்ஸ்") == "66"
    assert itn.normalize("டிரிபிள் ஃபைவ்") == "555"


def test_tamil_time_expressions(itn: TamilITN) -> None:
    """Test time expressions with cross-script periods."""
    res1 = itn.normalize("ஃபைவ் பிஎம்")
    assert res1 in ("5 pm", "5:00 pm")
    res2 = itn.normalize("ஃபைவ் தர்ட்டி பிஎம்")
    assert res2 == "5:30 pm"
    res3 = itn.normalize("டென் ஏஎம்")
    assert res3 in ("10 am", "10:00 am")


def test_tamil_date_expressions(itn: TamilITN) -> None:
    """Test cross-script date phrases."""
    assert "25 ஆகஸ்ட்" in itn.normalize("ட்வெண்டி ஃபைவ் ஆகஸ்ட்")
    assert "ஆகஸ்ட் 25" in itn.normalize("ஆகஸ்ட் ட்வெண்டி ஃபைவ்")


def test_tamil_unrelated_words_unchanged(itn: TamilITN) -> None:
    """Verify non-target transliterated English words remain unchanged."""
    text = "ஹலோ டீம் மீட்டிங் மார்க்கெட்"
    assert itn.normalize(text) == text


def test_tamil_percentage_format_word() -> None:
    """Test configurable percentage formatting with 'word' setting."""
    word_itn = TamilITN(config=PipelineConfig(percentage_format="word"))
    text = "நான் பள்ளியில் ஹண்ட்ரட் பர்செண்ட் மார்க்கெடுத்தேன்"
    expected = "நான் பள்ளியில் 100 percent மார்க்கெடுத்தேன்"
    assert word_itn.normalize(text) == expected
