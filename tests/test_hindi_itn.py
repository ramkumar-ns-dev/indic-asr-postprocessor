"""Integration and unit tests for the HindiITN processor pipeline."""

from indic_itn import HindiEntityDetector, HindiITN, HindiTokenizer, IndicITN
from indic_itn.base import BaseEntityDetector, Entity, Token
from indic_itn.loader import load_hindi_resource


class UnknownEntityDetector(BaseEntityDetector):
    """Detector that returns an entity of an unregistered type for testing fallback."""

    def detect(self, tokens: list[Token]) -> list[Entity]:
        """Returns a dummy entity of unknown type."""
        return [Entity("कक्षा दो", "unknown", 0, len("कक्षा दो"))]


def test_hindi_resources() -> None:
    """Verify that Hindi resource files load correctly."""
    numbers = load_hindi_resource("numbers")
    assert numbers["digits"]["शून्य"] == 0
    assert numbers["numbers"]["बीस"] == 20
    assert numbers["hundreds"]["सौ"] == 100

    ordinals = load_hindi_resource("ordinals")
    assert ordinals["ordinals"]["पहला"] == 1

    temporal = load_hindi_resource("temporal")
    assert temporal["weekdays"]["सोमवार"] == 1
    assert temporal["months"]["जनवरी"] == 1


def test_hindi_itn_pipeline_integration() -> None:
    """Test full HindiITN pipeline normalization across all entity types."""
    itn = HindiITN()

    # Numbers
    assert itn.normalize("कक्षा दो") == "कक्षा 2"
    assert itn.normalize("दो करोड़ पाँच लाख दस हजार") == "20510000"
    assert itn.normalize("छप्पन") == "56"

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
    assert itn.normalize("पचास रुपये बीस पैसे") == "₹50.20"
    assert itn.normalize("500 rupees") == "₹500"
    assert itn.normalize("₹1000") == "₹1,000"

    # Date
    assert itn.normalize("पच्चीस दिसंबर दो हजार पच्चीस") == "25 दिसंबर 2025"
    assert itn.normalize("25th December 2025") == "25 December 2025"
    assert itn.normalize("पंद्रह अप्रैल तारीख") == "15 अप्रैल"

    # Time
    assert itn.normalize("पाँच बजकर तीस मिनट") == "5:30"
    assert itn.normalize("सात बजे") == "7:00 बजे"
    assert itn.normalize("साढ़े पांच बजे") == "5:30 बजे"
    assert itn.normalize("10:30 am") == "10:30 am"

    # Percentage
    assert itn.normalize("पच्चीस प्रतिशत") == "25%"
    assert itn.normalize("सौ प्रतिशत") == "100%"
    assert itn.normalize("50 percent") == "50%"

    # Decimal
    assert itn.normalize("नौ दशमलव पाँच") == "9.5"
    assert itn.normalize("तीन दशमलव एक चार") == "3.14"
    assert itn.normalize("9 point 5") == "9.5"


def test_indic_itn_factory_hindi() -> None:
    """Test unified IndicITN factory initialized with Hindi."""
    itn = IndicITN(lang="hi")
    assert itn.normalize("कक्षा दो") == "कक्षा 2"
    assert itn.normalize("दो सौ रुपये") == "₹200"


def test_hindi_itn_pipeline_mixed_entities() -> None:
    """Test full pipeline normalization on sentences containing multiple entities."""
    itn = HindiITN()

    text = (
        "मेरा जन्म पच्चीस दिसंबर दो हजार पच्चीस को हुआ था और "
        "मेरा फोन नंबर नौ आठ सात छह पाँच चार तीन दो एक शून्य है"
    )
    expected = "मेरा जन्म 25 दिसंबर 2025 को हुआ था और मेरा फोन नंबर 9876543210 है"
    assert itn.normalize(text) == expected


def test_hindi_detector_and_tokenizer_direct() -> None:
    """Test direct instantiation of HindiEntityDetector and HindiTokenizer."""
    tokenizer = HindiTokenizer()
    detector = HindiEntityDetector()

    tokens = tokenizer.tokenize("पच्चीस प्रतिशत")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "percentage"


def test_hindi_itn_pipeline_edge_cases() -> None:
    """Test boundary and edge conditions in the normalization pipeline."""
    itn = HindiITN()

    # Empty string
    assert itn.normalize("") == ""

    # Unknown parser type fallback
    custom_itn = HindiITN(detector=UnknownEntityDetector())
    assert custom_itn.normalize("कक्षा दो") == "कक्षा दो"


def test_hindi_realtime_examples() -> None:
    """Test real-time Hindi spoken examples for phone, date, currency, and class ordinals."""
    itn = HindiITN()

    # Real-time Example 1: Spoken phone sequence & class ordinal
    ex1 = (
        "मेरा नाम रामकुमार है मैं बारहवीं कक्षा में पढ़ता हूँ मेरा फोन नंबर "
        "नब्बे 71 आठ सौ 50 तीन सौ बारह है"
    )
    res1 = itn.normalize(ex1)
    assert "12" in res1 or "12वीं" in res1
    assert "90718005030012" in res1

    # Real-time Example 2: Spoken date with month, ordinal day, and date context word
    ex2 = "मैं पंद्रहवें अप्रैल तारीख को स्कूल गया था"
    res2 = itn.normalize(ex2)
    assert "15 अप्रैल" in res2 or "अप्रैल 15" in res2

    # Real-time Example 3: Currency with symbol and spoken words
    ex3 = "मेरे पिता ने मुझे ₹1000 दिए मैंने उसमें पाँच सौ रुपये की चॉकलेट खरीदी"
    res3 = itn.normalize(ex3)
    assert "₹1,000" in res3
    assert "₹500" in res3


def test_hindi_reduplicated_number_expressions() -> None:
    """Test Hindi reduplicated number expressions (एक-एक, दो-दो, etc.) are preserved."""
    itn = HindiITN()

    # Three reported reproduction cases
    assert (
        itn.normalize("मैंने एक-एक करके हर इंसान से बातचीत करी।")
        == "मैंने एक-एक करके हर इंसान से बातचीत करी।"
    )
    assert itn.normalize("मैंने एक-एक बच्चे को चॉकलेट दी।") == "मैंने एक-एक बच्चे को चॉकलेट दी।"
    assert (
        itn.normalize("मैंने दो-दो चॉकलेट हर एक बच्चे को दीं।")
        == "मैंने दो-दो चॉकलेट हर 1 बच्चे को दीं।"
    )

    # Standalone and contextual
    assert itn.normalize("एक-एक") == "एक-एक"
    assert itn.normalize("दो-दो") == "दो-दो"
    assert itn.normalize("तीन-तीन") == "तीन-तीन"
    assert itn.normalize("चार-चार") == "चार-चार"

    # Distinguish genuine numeric ranges from reduplication
    assert itn.normalize("एक-दो") == "1-2"
    assert itn.normalize("दो-तीन") == "2-3"
    assert itn.normalize("10-12") == "10-12"
