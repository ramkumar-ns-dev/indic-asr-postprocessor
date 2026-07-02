"""Unit tests for the PercentageParser and percentage normalization flow."""

from indic_itn import HindiITN
from indic_itn.base import Entity
from indic_itn.parsers.percentage import PercentageParser


def test_percentage_parser_standalone() -> None:
    """Verify PercentageParser formats spoken percentage quantities correctly."""
    parser = PercentageParser()

    # Basic percentage
    entity1 = Entity("पच्चीस प्रतिशत", "percentage", 0, 15)
    assert parser.parse(entity1) == "25%"

    # Large number percentage
    entity2 = Entity("सौ प्रतिशत", "percentage", 0, 11)
    assert parser.parse(entity2) == "100%"

    # Alternative indicator "फीसदी"
    entity3 = Entity("तीस फीसदी", "percentage", 0, 10)
    assert parser.parse(entity3) == "30%"

    # Fallback when indicator is missing
    entity4 = Entity("पच्चीस", "percentage", 0, 6)
    assert parser.parse(entity4) == "25%"

    # Empty fallback
    entity5 = Entity("", "percentage", 0, 0)
    assert parser.parse(entity5) == "0%"


def test_percentage_normalization_pipeline() -> None:
    """Verify percentage normalization matches in full sentence contexts."""
    processor = HindiITN()

    text1 = "उसे सौ प्रतिशत अंक मिले"
    assert processor.normalize(text1) == "उसे 100% अंक मिले"

    text2 = "ब्याज दर सात प्रतिशत है"
    assert processor.normalize(text2) == "ब्याज दर 7% है"
