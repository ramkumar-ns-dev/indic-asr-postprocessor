"""Unit tests for the DateParser and date normalization flow."""

from indic_itn import HindiITN
from indic_itn.base import Entity
from indic_itn.parsers.date import DateParser


def test_date_parser_standalone() -> None:
    """Verify DateParser formats spoken dates correctly."""
    parser = DateParser()

    # Full date: Day Month Year
    entity1 = Entity("पच्चीस दिसंबर दो हजार पच्चीस", "date", 0, 29)
    assert parser.parse(entity1) == "25 दिसंबर 2025"

    # Ordinal date: Day Month Year
    entity2 = Entity("पहली जनवरी दो हजार पच्चीस", "date", 0, 27)
    assert parser.parse(entity2) == "1 जनवरी 2025"

    # Day Month only
    entity3 = Entity("पच्चीस दिसंबर", "date", 0, 13)
    assert parser.parse(entity3) == "25 दिसंबर"

    # Month Day only
    entity4 = Entity("दिसंबर पच्चीस", "date", 0, 13)
    assert parser.parse(entity4) == "दिसंबर 25"

    # Weekday standalone (stays as is)
    entity5 = Entity("सोमवार", "date", 0, 6)
    assert parser.parse(entity5) == "सोमवार"

    # Numeric date standalone (stays as is)
    entity6 = Entity("15-08-1947", "date", 0, 10)
    assert parser.parse(entity6) == "15-08-1947"

    # Month name standalone
    entity7 = Entity("दिसंबर", "date", 0, 6)
    assert parser.parse(entity7) == "दिसंबर"


def test_date_normalization_pipeline() -> None:
    """Verify date normalization matches in full sentence contexts."""
    processor = HindiITN()

    text1 = "मेरा जन्म पच्चीस दिसंबर दो हजार पच्चीस को हुआ"
    assert processor.normalize(text1) == "मेरा जन्म 25 दिसंबर 2025 को हुआ"

    text2 = "पहली जनवरी दो हजार पच्चीस को नया साल है"
    assert processor.normalize(text2) == "1 जनवरी 2025 को नया साल है"

    text3 = "आज सोमवार है"
    assert processor.normalize(text3) == "आज सोमवार है"
