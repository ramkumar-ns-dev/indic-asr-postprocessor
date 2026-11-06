"""Unit tests for Punjabi-specific parser implementations."""

from indic_itn.base import Entity
from indic_itn.parsers import (
    PunjabiCurrencyParser,
    PunjabiDateParser,
    PunjabiDecimalParser,
    PunjabiNumberParser,
    PunjabiOtpParser,
    PunjabiPercentageParser,
    PunjabiPhoneParser,
    PunjabiTimeParser,
)


def test_punjabi_number_parser() -> None:
    """Test PunjabiNumberParser converting Punjabi word numbers to digits."""
    parser = PunjabiNumberParser()
    assert parser.entity_type == "number"

    entity = Entity("ਦੋ ਕਰੋੜ ਪੰਜ ਲੱਖ ਦਸ ਹਜ਼ਾਰ", "number", 0, 24)
    assert parser.parse(entity) == "20510000"


def test_punjabi_currency_parser() -> None:
    """Test PunjabiCurrencyParser formatting currency expressions."""
    parser = PunjabiCurrencyParser()
    assert parser.entity_type == "currency"

    entity = Entity("ਪੰਜ ਲੱਖ ਰੁਪਏ", "currency", 0, 12)
    assert parser.parse(entity) == "₹500000"


def test_punjabi_date_parser() -> None:
    """Test PunjabiDateParser formatting spoken dates."""
    parser = PunjabiDateParser()
    assert parser.entity_type == "date"

    entity = Entity("ਪੱਚੀ ਦਸੰਬਰ ਦੋ ਹਜ਼ਾਰ ਪੱਚੀ", "date", 0, 24)
    assert parser.parse(entity) == "25 ਦਸੰਬਰ 2025"


def test_punjabi_time_parser() -> None:
    """Test PunjabiTimeParser formatting spoken time expressions."""
    parser = PunjabiTimeParser()
    assert parser.entity_type == "time"

    entity = Entity("ਪੰਜ ਵਜ ਕੇ ਤੀਹ ਮਿੰਟ", "time", 0, 19)
    assert parser.parse(entity) == "5:30"


def test_punjabi_percentage_parser() -> None:
    """Test PunjabiPercentageParser formatting percentage expressions."""
    parser = PunjabiPercentageParser()
    assert parser.entity_type == "percentage"

    entity = Entity("ਪੰਝੱਤਰ ਪ੍ਰਤੀਸ਼ਤ", "percentage", 0, 15)
    assert parser.parse(entity) == "75%"


def test_punjabi_decimal_parser() -> None:
    """Test PunjabiDecimalParser formatting decimal expressions."""
    parser = PunjabiDecimalParser()
    assert parser.entity_type == "decimal"

    entity = Entity("ਤਿੰਨ ਦਸ਼ਮਲਵ ਪੰਜ", "decimal", 0, 15)
    assert parser.parse(entity) == "3.5"


def test_punjabi_phone_parser() -> None:
    """Test PunjabiPhoneParser formatting phone digit sequences."""
    parser = PunjabiPhoneParser()
    assert parser.entity_type == "phone"

    entity = Entity("ਨੌਂ ਅੱਠ ਸੱਤ ਛੇ ਪੰਜ ਚਾਰ ਤਿੰਨ ਦੋ ਇੱਕ ਸਿਫ਼ਰ", "phone", 0, 39)
    assert parser.parse(entity) == "9876543210"


def test_punjabi_otp_parser() -> None:
    """Test PunjabiOtpParser formatting OTP sequences."""
    parser = PunjabiOtpParser()
    assert parser.entity_type == "otp"

    entity = Entity("੪ ੮ ੨ ੧", "otp", 0, 7)
    assert parser.parse(entity) == "4821"
