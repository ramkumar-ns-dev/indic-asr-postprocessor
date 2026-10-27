"""Unit tests for the CurrencyParser and currency normalization flow."""

from indic_itn import HindiITN
from indic_itn.base import Entity
from indic_itn.parsers.currency import CurrencyParser


def test_currency_parser_standalone() -> None:
    """Verify CurrencyParser formats spoken rupee and paise quantities."""
    parser = CurrencyParser()

    # Spoken Rupees
    entity1 = Entity("दो सौ रुपये", "currency", 0, 12)
    assert parser.parse(entity1) == "₹200"

    # Spoken large Rupees
    entity2 = Entity("पाँच लाख साठ हजार रुपये", "currency", 0, 24)
    assert parser.parse(entity2) == "₹560000"

    # Spoken Rupees and Paise
    entity3 = Entity("पांच रुपये पचास पैसे", "currency", 0, 21)
    assert parser.parse(entity3) == "₹5.50"

    # Spoken Paise only
    entity4 = Entity("पचास पैसे", "currency", 0, 9)
    assert parser.parse(entity4) == "₹0.50"

    # Zero Rupees fallback
    entity5 = Entity("शून्य रुपये", "currency", 0, 11)
    assert parser.parse(entity5) == "₹0"

    # Mixed indicators order (ungrammatical but branch coverage)
    entity6 = Entity("पचास पैसे पांच रुपये", "currency", 0, 20)
    assert parser.parse(entity6) == "₹5.50"

    # No indicators (fallback branch)
    entity7 = Entity("दो सौ", "currency", 0, 6)
    assert parser.parse(entity7) == "₹200"


def test_currency_normalization_pipeline() -> None:
    """Verify currency normalization matches in full sentence contexts."""
    processor = HindiITN()

    text1 = "वह मुझे दो सौ रुपये देगा"
    assert processor.normalize(text1) == "वह मुझे ₹200 देगा"

    text2 = "इसकी कीमत पाँच लाख साठ हजार रुपये है"
    assert processor.normalize(text2) == "इसकी कीमत ₹5,60,000 है"

    text3 = "इसकी कीमत पांच रुपये पचास पैसे है"
    assert processor.normalize(text3) == "इसकी कीमत ₹5.50 है"
