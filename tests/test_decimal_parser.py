"""Unit tests for the DecimalParser and decimal normalization flow."""

from indic_itn import HindiITN
from indic_itn.base import Entity
from indic_itn.parsers.decimal import DecimalParser


def test_decimal_parser_standalone() -> None:
    """Verify DecimalParser formats spoken decimal components correctly."""
    parser = DecimalParser()

    # Spoken single digit fractional
    entity1 = Entity("नौ दशमलव पाँच", "decimal", 0, 14)
    assert parser.parse(entity1) == "9.5"

    # Spoken multi digit fractional
    entity2 = Entity("तीन दशमलव एक चार", "decimal", 0, 18)
    assert parser.parse(entity2) == "3.14"

    # Spoken large integer part and alternative point word
    entity3 = Entity("एक सौ पचास पॉइंट दो पांच", "decimal", 0, 25)
    assert parser.parse(entity3) == "150.25"

    # Fallback to whole number if indicator is missing
    entity4 = Entity("दो सौ", "decimal", 0, 6)
    assert parser.parse(entity4) == "200"

    # Fractional part with ASCII digits
    entity5 = Entity("नौ दशमलव 5", "decimal", 0, 10)
    assert parser.parse(entity5) == "9.5"

    # Fractional part with Devanagari numerals
    entity6 = Entity("नौ दशमलव ५", "decimal", 0, 10)
    assert parser.parse(entity6) == "9.5"


def test_decimal_normalization_pipeline() -> None:
    """Verify decimal normalization matches in full sentence contexts."""
    processor = HindiITN()

    text1 = "उसका स्कोर नौ दशमलव पाँच है"
    assert processor.normalize(text1) == "उसका स्कोर 9.5 है"

    text2 = "पाई का मान तीन दशमलव एक चार है"
    assert processor.normalize(text2) == "पाई का मान 3.14 है"
