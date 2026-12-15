"""Integration tests for the HindiITN processor pipeline."""

from indic_itn import HindiITN
from indic_itn.base import BaseEntityDetector, Entity, Token


class UnknownEntityDetector(BaseEntityDetector):
    """Detector that returns an entity of an unregistered type for testing fallback."""

    def detect(self, tokens: list[Token]) -> list[Entity]:
        """Returns a dummy entity of unknown type."""
        return [Entity("कक्षा दो", "unknown", 0, len("कक्षा दो"))]


def test_hindi_itn_pipeline_integration() -> None:
    """Test full HindiITN pipeline normalization across all entity types."""
    itn = HindiITN()

    # Numbers
    assert itn.normalize("कक्षा दो") == "कक्षा 2"
    assert itn.normalize("दो करोड़ पाँच लाख दस हजार") == "20510000"

    # Phone Numbers
    assert (
        itn.normalize("मेरा नंबर नौ आठ सात छह पाँच चार तीन दो एक शून्य है")
        == "मेरा नंबर 9876543210 है"
    )

    # OTPs
    assert itn.normalize("मेरा ओटीपी छह पाँच चार तीन दो एक है") == "मेरा ओटीपी 654321 है"

    # Currency
    assert itn.normalize("पाँच लाख साठ हजार रुपये") == "₹5,60,000"
    assert itn.normalize("दो सौ रुपये") == "₹200"

    # Date
    assert itn.normalize("पच्चीस दिसंबर दो हजार पच्चीस") == "25 दिसंबर 2025"

    # Time
    assert itn.normalize("पाँच बजकर तीस मिनट") == "5:30"
    assert itn.normalize("सात बजे") == "7:00 बजे"

    # Percentage
    assert itn.normalize("पच्चीस प्रतिशत") == "25%"
    assert itn.normalize("सौ प्रतिशत") == "100%"

    # Decimal
    assert itn.normalize("नौ दशमलव पाँच") == "9.5"
    assert itn.normalize("तीन दशमलव एक चार") == "3.14"


def test_hindi_itn_pipeline_mixed_entities() -> None:
    """Test full pipeline normalization on sentences containing multiple entities."""
    itn = HindiITN()

    text = (
        "मेरा जन्म पच्चीस दिसंबर दो हजार पच्चीस को हुआ था और "
        "मेरा फोन नंबर नौ आठ सात छह पाँच चार तीन दो एक शून्य है"
    )
    expected = "मेरा जन्म 25 दिसंबर 2025 को हुआ था और मेरा फोन नंबर 9876543210 है"
    assert itn.normalize(text) == expected


def test_hindi_itn_pipeline_edge_cases() -> None:
    """Test boundary and edge conditions in the normalization pipeline."""
    itn = HindiITN()

    # Empty string
    assert itn.normalize("") == ""

    # Unknown parser type fallback
    custom_itn = HindiITN(detector=UnknownEntityDetector())
    assert custom_itn.normalize("कक्षा दो") == "कक्षा दो"
