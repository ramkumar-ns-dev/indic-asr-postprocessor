"""Unit tests for the OtpParser and OTP normalization flow."""

from indic_itn import HindiITN
from indic_itn.base import Entity
from indic_itn.parsers.otp import OtpParser


def test_otp_parser_standalone() -> None:
    """Verify OtpParser maps spoken digit words to digit sequence."""
    parser = OtpParser()

    # Spoken digits
    entity = Entity("छह पाँच चार तीन दो एक", "otp", 0, 21)
    assert parser.parse(entity) == "654321"

    # Larger numbers spoken
    entity = Entity("बारह चौंतीस", "otp", 0, 11)
    assert parser.parse(entity) == "1234"

    # Raw Devanagari digits
    entity = Entity("९८७६", "otp", 0, 4)
    assert parser.parse(entity) == "9876"

    # Raw ASCII digits
    entity = Entity("1234", "otp", 0, 4)
    assert parser.parse(entity) == "1234"


def test_otp_normalization_contexts() -> None:
    """Verify OTP normalization matches in various sentence context phrases."""
    processor = HindiITN()

    # 1. Context: "ओटीपी"
    text1 = "मेरा ओटीपी छह पाँच चार तीन दो एक है"
    assert processor.normalize(text1) == "मेरा ओटीपी 654321 है"

    # 2. Context: "OTP"
    text2 = "आपका OTP छह पाँच चार तीन दो एक है"
    assert processor.normalize(text2) == "आपका OTP 654321 है"

    # 3. Context: "verification code"
    text3 = "Enter verification code एक दो तीन चार पाँच छह"
    assert processor.normalize(text3) == "Enter verification code 123456"

    # 4. Context: "वेरिफिकेशन कोड"
    text4 = "आपका वेरिफिकेशन कोड छह पाँच चार तीन दो एक है"
    assert processor.normalize(text4) == "आपका वेरिफिकेशन कोड 654321 है"

    # 5. Context: "Security Code"
    text5 = "Your security code is एक दो तीन चार पाँच छह"
    assert processor.normalize(text5) == "Your security code is 123456"

    # 6. Context: "पिन"
    text6 = "मेरा पिन एक दो तीन चार है"
    assert processor.normalize(text6) == "मेरा पिन 1234 है"

    # 7. Context: "PIN"
    text7 = "अपना PIN एक दो तीन चार दर्ज करें"
    assert processor.normalize(text7) == "अपना PIN 1234 दर्ज करें"
