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
    assert itn.normalize("ಐದು ಲಕ್ಷ ರೂಪಾಯಿ") == "₹5,00,000"
    assert itn.normalize("₹1000") == "₹1,000"

    # Date
    assert itn.normalize("ಇಪ್ಪತ್ತೈದು ಡಿಸೆಂಬರ್ ಎರಡು ಸಾವಿರ ಇಪ್ಪತ್ತೈದು") == "25 ಡಿಸೆಂಬರ್ 2025"
    assert itn.normalize("ಏಪ್ರಿಲ್ ಹದಿನೈದನೇ ದಿನಾಂಕ") == "ಏಪ್ರಿಲ್ 15"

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


def test_kannada_parsers_direct() -> None:
    """Test direct instantiation of all Kannada parser classes."""
    from indic_itn.parsers import (
        KannadaCurrencyParser,
        KannadaDateParser,
        KannadaDecimalParser,
        KannadaNumberParser,
        KannadaOtpParser,
        KannadaPercentageParser,
        KannadaPhoneParser,
        KannadaTimeParser,
    )

    assert KannadaNumberParser().entity_type == "number"
    assert KannadaPhoneParser().entity_type == "phone"
    assert KannadaOtpParser().entity_type == "otp"
    assert KannadaCurrencyParser().entity_type == "currency"
    assert KannadaDateParser().entity_type == "date"
    assert KannadaTimeParser().entity_type == "time"
    assert KannadaPercentageParser().entity_type == "percentage"
    assert KannadaDecimalParser().entity_type == "decimal"


def test_kannada_realtime_examples() -> None:
    """Test real-time Kannada spoken examples for phone, date, currency, and class ordinals."""
    itn = KannadaITN()

    # Real-time Example 1: Spoken phone sequence & class ordinal
    ex1 = (
        "ನನ್ನ ಹೆಸರು ರಾಮ್‌ಕುಮಾರ್ ನಾನು ಹನ್ನೆರಡನೇ ತರಗತಿ ಓದುತ್ತಿದ್ದೇನೆ ನನ್ನ ಫೋನ್ ಸಂಖ್ಯೆ "
        "ತೊಂಬತ್ತು 71 ಎಂಟು ನೂರು 50 ಮೂರು ನೂರು ಹನ್ನೆರಡು"
    )
    res1 = itn.normalize(ex1)
    assert "12" in res1 or "12ನೇ" in res1
    assert "90718005030012" in res1

    # Real-time Example 2: Spoken date with month, ordinal day, and date context word
    ex2 = "ನಾನು ಹದಿನೈದನೇ ಏಪ್ರಿಲ್ ದಿನಾಂಕ ಶಾಲೆಗೆ ಹೋದೆ"
    res2 = itn.normalize(ex2)
    assert "15 ಏಪ್ರಿಲ್" in res2 or "ಏಪ್ರಿಲ್ 15" in res2

    # Real-time Example 3: Currency with symbol and spoken words
    ex3 = "ನನ್ನ ತಂದೆ ನನಗೆ ₹1000 ಕೊಟ್ಟರು ನಾನು ಅದರಲ್ಲಿ ಐದು ನೂರು ರೂಪಾಯಿ ಚಾಕೊಲೇಟ್ ಖರೀದಿಸಿದೆ"
    res3 = itn.normalize(ex3)
    assert "₹1,000" in res3
    assert "₹500" in res3
