"""Unit tests for Hindi-specific parser implementations."""

from indic_itn.base import Entity
from indic_itn.parsers import (
    HindiCurrencyParser,
    HindiDateParser,
    HindiDecimalParser,
    HindiNumberParser,
    HindiOtpParser,
    HindiPercentageParser,
    HindiPhoneParser,
    HindiTimeParser,
)


def test_hindi_number_parser() -> None:
    """Test HindiNumberParser converting Hindi word numbers to digits."""
    parser = HindiNumberParser()
    assert parser.entity_type == "number"

    entity = Entity("दो करोड़ पाँच लाख दस हजार", "number", 0, 24)
    assert parser.parse(entity) == "20510000"


def test_hindi_currency_parser() -> None:
    """Test HindiCurrencyParser formatting currency expressions."""
    parser = HindiCurrencyParser()
    assert parser.entity_type == "currency"

    entity = Entity("पाँच लाख रुपये", "currency", 0, 14)
    assert parser.parse(entity) == "₹500000"


def test_hindi_date_parser() -> None:
    """Test HindiDateParser formatting spoken dates."""
    parser = HindiDateParser()
    assert parser.entity_type == "date"

    entity = Entity("पच्चीस दिसंबर दो हजार पच्चीस", "date", 0, 26)
    assert parser.parse(entity) == "25 दिसंबर 2025"


def test_hindi_time_parser() -> None:
    """Test HindiTimeParser formatting spoken time expressions."""
    parser = HindiTimeParser()
    assert parser.entity_type == "time"

    entity = Entity("पाँच बजकर तीस मिनट", "time", 0, 19)
    assert parser.parse(entity) == "5:30"


def test_hindi_decimal_parser() -> None:
    """Test HindiDecimalParser formatting spoken decimals."""
    parser = HindiDecimalParser()
    assert parser.entity_type == "decimal"

    entity = Entity("नौ दशमलव पाँच", "decimal", 0, 13)
    assert parser.parse(entity) == "9.5"


def test_hindi_percentage_parser() -> None:
    """Test HindiPercentageParser formatting spoken percentages."""
    parser = HindiPercentageParser()
    assert parser.entity_type == "percentage"

    entity = Entity("पच्चीस प्रतिशत", "percentage", 0, 14)
    assert parser.parse(entity) == "25%"


def test_hindi_phone_parser() -> None:
    """Test HindiPhoneParser formatting spoken phone numbers."""
    parser = HindiPhoneParser()
    assert parser.entity_type == "phone"

    entity = Entity("नौ आठ सात छह पाँच चार तीन दो एक शून्य", "phone", 0, 37)
    assert parser.parse(entity) == "9876543210"


def test_hindi_otp_parser() -> None:
    """Test HindiOtpParser formatting spoken OTP codes."""
    parser = HindiOtpParser()
    assert parser.entity_type == "otp"

    entity = Entity("छह पाँच चार तीन दो एक", "otp", 0, 21)
    assert parser.parse(entity) == "654321"
