"""Tests for mixed written/spoken numbers, code-mixing, and context preservation."""

from indic_itn import HindiITN, KannadaITN, TamilITN, TeluguITN


def test_mixed_written_and_spoken_tamil() -> None:
    """Test: 'என் phone number 9876543210, வயது ட்வென்டி ஃபைவ்'."""
    ta = TamilITN()
    text = "என் phone number 9876543210, வயது ட்வென்டி ஃபைவ்"
    expected = "என் phone number 9876543210, வயது 25"
    assert ta.normalize(text) == expected


def test_mixed_phone_digits_and_words_tamil() -> None:
    """Test: 'என் phone number நைன் எட்டு 7 சிக்ஸ் 5'."""
    ta = TamilITN()
    text = "என் phone number நைன் எட்டு 7 சிக்ஸ் 5"
    expected = "என் phone number 98765"
    assert ta.normalize(text) == expected


def test_mixed_written_and_spoken_hindi() -> None:
    """Test mixed written phone and cross-script age in Hindi."""
    hi = HindiITN()
    text = "मेरा phone number 9876543210, उम्र ट्वेंटी फाइव"
    expected = "मेरा phone number 9876543210, उम्र 25"
    assert hi.normalize(text) == expected


def test_surrounding_words_never_deleted_across_all() -> None:
    """Verify zero deletion of surrounding context words."""
    for itn_cls, text, expected_part in [
        (
            TamilITN,
            "நான் பள்ளியில் ஹண்ட்ரட் பர்செண்ட் மார்க்கெடுத்தேன்",
            "நான் பள்ளியில் 100% மார்க்கெடுத்தேன்",
        ),
        (HindiITN, "कक्षा में हंड्रेड परसेंट अंक मिले", "कक्षा में 100% अंक मिले"),
        (TeluguITN, "నాకు హండ్రెడ్ పర్సెంట్ మార్కులు వచ్చాయి", "నాకు 100% మార్కులు వచ్చాయి"),
        (KannadaITN, "ನನಗೆ ಹಂಡ್ರೆಡ್ ಪರ್ಸೆಂಟ್ ಅಂಕಗಳು ಬಂದಿವೆ", "ನನಗೆ 100% ಅಂಕಗಳು ಬಂದಿವೆ"),
    ]:
        itn = itn_cls()
        res = itn.normalize(text)
        assert res == expected_part
