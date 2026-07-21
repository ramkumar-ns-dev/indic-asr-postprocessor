"""Integration and unit tests for the KannadaITN processor pipeline."""

from indic_itn import IndicITN, KannadaITN
from indic_itn.loader import load_kannada_resource


def test_kannada_resources() -> None:
    """Verify that Kannada resource files load correctly."""
    numbers = load_kannada_resource("numbers")
    assert numbers["digits"]["ಸೊನ್ನೆ"] == 0
    assert numbers["numbers"]["ಇಪ್ಪತ್ತು"] == 20
    assert numbers["hundreds"]["ನೂರು"] == 100

    ordinals = load_kannada_resource("ordinals")
    assert ordinals["ordinals"]["ಮೊದಲ"] == 1

    temporal = load_kannada_resource("temporal")
    assert temporal["weekdays"]["ಸೋಮವಾರ"] == 1
    assert temporal["months"]["ಜನವರಿ"] == 1


def test_kannada_itn_pipeline_integration() -> None:
    """Test full KannadaITN pipeline normalization across entity types."""
    itn = KannadaITN()

    # Numbers
    assert itn.normalize("ತರಗತಿ ಎರಡು") == "ತರಗತಿ 2"
    assert itn.normalize("ಎರಡು ಕೋಟಿ ಐದು ಲಕ್ಷ ಹತ್ತು ಸಾವಿರ") == "20510000"
    assert itn.normalize("ಐವತ್ತು ಆರು") == "56"

    # Currency
    assert itn.normalize("ಎರಡು ನೂರು ರೂಪಾಯಿ") == "₹200"
    assert itn.normalize("ಐದು ಲಕ್ಷ ರೂಪಾಯಿ") == "₹500000"

    # Date
    assert itn.normalize("ಇಪ್ಪತ್ತೈದು ಡಿಸೆಂಬರ್ ಎರಡು ಸಾವಿರ ಇಪ್ಪತ್ತೈದು") == "25 ಡಿಸೆಂಬರ್ 2025"

    # Time
    assert itn.normalize("ಐದು ಗಂಟೆಗೆ") == "5:00"

    # Percentage
    assert itn.normalize("ಇಪ್ಪತ್ತೈದು ಶೇಕಡಾ") == "25%"

    # Decimal
    assert itn.normalize("ಮೂರು ಬಿಂದು ಒಂದು ನಾಲ್ಕು") == "3.14"

    # Phone
    assert (
        itn.normalize("ಮೊಬೈಲ್ ಸಂಖ್ಯೆ ಒಂಬತ್ತು ಎಂಟು ಏಳು ಆರು ಐದು ನಾಲ್ಕು ಮೂರು ಎರಡು ಒಂದು ಸೊನ್ನೆ")
        == "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ 9876543210"
    )

    # OTP
    assert itn.normalize("ಒಟಿಪಿ ಆರು ಐದು ನಾಲ್ಕು ಮೂರು ಎರಡು ಒಂದು") == "ಒಟಿಪಿ 654321"


def test_indic_itn_kannada_factory() -> None:
    """Test IndicITN factory initialized for Kannada ('kn')."""
    itn = IndicITN(lang="kn")
    assert itn.normalize("ಎರಡು ರೂಪಾಯಿ") == "₹2"
    assert itn.normalize("ಐದು ಶೇಕಡಾ") == "5%"


def test_kannada_detector_and_tokenizer_direct() -> None:
    """Test direct instantiation of KannadaEntityDetector and KannadaTokenizer."""
    from indic_itn import KannadaEntityDetector, KannadaTokenizer

    tokenizer = KannadaTokenizer()
    detector = KannadaEntityDetector()

    tokens = tokenizer.tokenize("ಐದು ಶೇಕಡಾ")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "percentage"
