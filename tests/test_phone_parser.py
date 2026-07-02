"""Unit tests for the PhoneParser and phone normalization flow."""

from indic_itn import HindiITN
from indic_itn.base import Entity
from indic_itn.parsers.phone import PhoneParser


def test_phone_parser_standalone() -> None:
    """Verify PhoneParser maps spoken digit words and repeat modifiers."""
    parser = PhoneParser()

    # Spoken digits
    entity = Entity("नौ आठ सात छह पाँच चार तीन दो एक शून्य", "phone", 0, 36)
    assert parser.parse(entity) == "9876543210"

    # Double modifier
    entity = Entity("डबल नौ आठ सात छह पाँच चार तीन दो एक", "phone", 0, 35)
    assert parser.parse(entity) == "9987654321"

    # Triple modifier
    entity = Entity("ट्रिपल नौ आठ सात छह पाँच चार तीन दो", "phone", 0, 35)
    assert parser.parse(entity) == "9998765432"

    # Plus sign country code
    entity = Entity("प्लस नौ एक नौ आठ सात छह पाँच चार तीन दो एक शून्य", "phone", 0, 48)
    assert parser.parse(entity) == "+919876543210"

    # Devanagari raw digits
    entity = Entity("९८७६५४३२१०", "phone", 0, 10)
    assert parser.parse(entity) == "9876543210"


def test_phone_normalization_contexts() -> None:
    """Verify phone normalization matches in various sentence context phrases."""
    processor = HindiITN()

    # 1. Context: "नंबर"
    text1 = "मेरा नंबर नौ आठ सात छह पाँच चार तीन दो एक शून्य है"
    assert processor.normalize(text1) == "मेरा नंबर 9876543210 है"

    # 2. Context: "फोन"
    text2 = "मेरा फोन नौ आठ सात छह पाँच चार तीन दो एक शून्य है"
    assert processor.normalize(text2) == "मेरा फोन 9876543210 है"

    # 3. Context: "मोबाइल"
    text3 = "उसका मोबाइल नौ आठ सात छह पाँच चार तीन दो एक शून्य है"
    assert processor.normalize(text3) == "उसका मोबाइल 9876543210 है"

    # 4. Context: "संपर्क"
    text4 = "हमसे संपर्क नौ आठ सात छह पाँच चार तीन दो एक शून्य पर करें"
    assert processor.normalize(text4) == "हमसे संपर्क 9876543210 पर करें"

    # 5. Empty and direct numbers
    assert processor.normalize("मेरा नंबर 9876543210 है") == "मेरा नंबर 9876543210 है"
