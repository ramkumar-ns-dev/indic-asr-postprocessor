"""Unit tests for the NumberParser."""

from indic_itn.base import Entity
from indic_itn.parsers.number import NumberParser


def test_number_parser_simple_digits() -> None:
    """Test parsing simple digit expressions."""
    parser = NumberParser()

    assert parser.parse(Entity("शून्य", "number", 0, 5)) == "0"
    assert parser.parse(Entity("एक", "number", 0, 3)) == "1"
    assert parser.parse(Entity("दो", "number", 0, 2)) == "2"
    assert parser.parse(Entity("पाँच", "number", 0, 4)) == "5"
    assert parser.parse(Entity("पांच", "number", 0, 4)) == "5"


def test_number_parser_tens() -> None:
    """Test parsing tens and numbers up to 99."""
    parser = NumberParser()

    assert parser.parse(Entity("दस", "number", 0, 2)) == "10"
    assert parser.parse(Entity("बीस", "number", 0, 3)) == "20"
    assert parser.parse(Entity("इक्कीस", "number", 0, 6)) == "21"
    assert parser.parse(Entity("बावन", "number", 0, 4)) == "52"
    assert parser.parse(Entity("निन्यानवे", "number", 0, 9)) == "99"


def test_number_parser_hundreds_and_thousands() -> None:
    """Test parsing hundreds and thousands combinations."""
    parser = NumberParser()

    assert parser.parse(Entity("सौ", "number", 0, 2)) == "100"
    assert parser.parse(Entity("एक सौ", "number", 0, 6)) == "100"
    assert parser.parse(Entity("तीन सौ बावन", "number", 0, 11)) == "352"
    assert parser.parse(Entity("एक हजार", "number", 0, 8)) == "1000"
    assert parser.parse(Entity("पाँच हज़ार", "number", 0, 10)) == "5000"
    assert parser.parse(Entity("दस हजार", "number", 0, 8)) == "10000"
    assert parser.parse(Entity("एक हजार पांच सौ पचास", "number", 0, 21)) == "1550"


def test_number_parser_lakh_and_crore() -> None:
    """Test parsing larger quantities including lakhs and crores."""
    parser = NumberParser()

    assert parser.parse(Entity("पाँच लाख", "number", 0, 8)) == "500000"
    assert parser.parse(Entity("एक लाख पचास हजार", "number", 0, 17)) == "150000"
    assert (
        parser.parse(Entity("दो करोड़ पाँच लाख दस हजार", "number", 0, 26)) == "20510000"
    )


def test_number_parser_numeric_digits_and_mix() -> None:
    """Test parsing raw digit inputs and mixed text-digit formats."""
    parser = NumberParser()

    assert parser.parse(Entity("5", "number", 0, 1)) == "5"
    assert parser.parse(Entity("100", "number", 0, 3)) == "100"
    assert parser.parse(Entity("5 लाख", "number", 0, 5)) == "500000"
    assert parser.parse(Entity("50 हजार", "number", 0, 7)) == "50000"


def test_number_parser_devanagari_digits() -> None:
    """Test parsing Devanagari digit representations directly."""
    parser = NumberParser()

    assert parser.parse(Entity("१२३", "number", 0, 3)) == "123"
    assert parser.parse(Entity("०", "number", 0, 1)) == "0"


def test_number_parser_empty_and_noise() -> None:
    """Test fallback on empty string or unrecognized noise words."""
    parser = NumberParser()

    assert parser.parse(Entity("", "number", 0, 0)) == "0"
    # Unrecognized text returns 0, and doesn't crash
    assert parser.parse(Entity("अपरिचित शब्द", "number", 0, 12)) == "0"
