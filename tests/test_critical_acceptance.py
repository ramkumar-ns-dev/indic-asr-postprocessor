"""Critical Acceptance Tests verifying zero context deletion, span accuracy, and multi-entity handling."""

import pytest
from indic_itn import HindiITN, KannadaITN, TamilITN, TeluguITN, normalize_text


def test_acceptance_1_phone_number_in_sentence() -> None:
    """Test 1: 'my phone number is nine eight seven six five four three two one zero'."""
    text = "my phone number is nine eight seven six five four three two one zero"
    expected = "my phone number is 9876543210"
    assert normalize_text(text, language="hi") == expected


def test_acceptance_2_phone_number_with_suffix_word() -> None:
    """Test 2: 'call me on nine eight seven six five four three two one zero tomorrow'."""
    text = "call me on nine eight seven six five four three two one zero tomorrow"
    expected = "call me on 9876543210 tomorrow"
    assert normalize_text(text, language="hi") == expected


def test_acceptance_3_currency_preserves_words() -> None:
    """Test 3: 'I have five hundred rupees'."""
    text = "I have five hundred rupees"
    res = normalize_text(text, language="hi")
    assert res == "I have 500 rupees" or res == "I have ₹500"


def test_acceptance_4_time_expression() -> None:
    """Test 4: 'meeting is at five thirty pm'."""
    text = "meeting is at five thirty pm"
    expected = "meeting is at 5:30 pm"
    assert normalize_text(text, language="hi") == expected


def test_acceptance_5_date_preserves_surrounding_text() -> None:
    """Test 5: 'my appointment is on twenty fifth August'."""
    text = "my appointment is on twenty fifth August"
    res = normalize_text(text, language="hi")
    assert "my appointment is on" in res
    assert "25" in res or "25th" in res
    assert "August" in res


def test_acceptance_6_two_numeric_entities_same_sentence() -> None:
    """Test 6: 'call nine eight seven six five four three two one zero at five pm'."""
    text = "call nine eight seven six five four three two one zero at five pm"
    res = normalize_text(text, language="hi")
    assert res == "call 9876543210 at 5 pm" or res == "call 9876543210 at 5:00 pm"


def test_acceptance_7_unrelated_numbers_not_merged() -> None:
    """Test 7: 'I have one phone and five books' -> separate numeric expressions."""
    text = "I have one phone and five books"
    expected = "I have 1 phone and 5 books"
    assert normalize_text(text, language="hi") == expected


def test_acceptance_8_number_at_beginning() -> None:
    """Test 8: 'nine hundred people attended'."""
    text = "nine hundred people attended"
    expected = "900 people attended"
    assert normalize_text(text, language="hi") == expected


def test_acceptance_9_number_at_end() -> None:
    """Test 9: 'There are nine hundred'."""
    text = "There are nine hundred"
    expected = "There are 900"
    assert normalize_text(text, language="hi") == expected


def test_acceptance_10_mixed_language() -> None:
    """Test 10: 'mera phone number hai nine eight seven six five four three two one zero'."""
    text = "mera phone number hai nine eight seven six five four three two one zero"
    expected = "mera phone number hai 9876543210"
    assert normalize_text(text, language="hi") == expected


@pytest.mark.parametrize(
    ("itn_cls", "lang_code", "phone_text", "expected_digits"),
    [
        (
            HindiITN,
            "hi",
            "मेरा फोन नंबर नौ आठ सात छह पाँच चार तीन दो एक शून्य है",
            "9876543210",
        ),
        (
            TamilITN,
            "ta",
            "என் போன் நம்பர் ஒன்பது எட்டு ஏழு ஆறு ஐந்து நான்கு மூன்று இரண்டு ஒன்று பூஜ்யம்",
            "9876543210",
        ),
        (
            TeluguITN,
            "te",
            "నా ఫోన్ నంబర్ తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా ఉంది",
            "9876543210",
        ),
        (
            KannadaITN,
            "kn",
            "ನನ್ನ ಫೋನ್ ನಂಬರ್ ಒಂಬತ್ತು ಎಂಟು ಏಳು ಆರು ಐದು ನಾಲ್ಕು ಮೂರು ಎರಡು ಒಂದು ಶೂನ್ಯ",
            "9876543210",
        ),
    ],
)
def test_all_languages_phone_context_preservation(
    itn_cls: type, lang_code: str, phone_text: str, expected_digits: str
) -> None:
    """Verify phone number context preservation across all 4 Indian languages."""
    itn = itn_cls()
    result = itn.normalize(phone_text)
    assert expected_digits in result
    prefix_word = phone_text.split()[0]
    assert prefix_word in result
