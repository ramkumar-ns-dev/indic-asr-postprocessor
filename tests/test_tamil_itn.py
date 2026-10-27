"""Integration and unit tests for the TamilITN processor pipeline."""

from indic_itn import IndicITN, TamilEntityDetector, TamilITN, TamilTokenizer
from indic_itn.loader import load_tamil_resource


def test_tamil_resources() -> None:
    """Verify that Tamil resource files load correctly."""
    numbers = load_tamil_resource("numbers")
    assert numbers["digits"]["பூஜ்யம்"] == 0
    assert numbers["numbers"]["இருபது"] == 20
    assert numbers["hundreds"]["நூறு"] == 100

    ordinals = load_tamil_resource("ordinals")
    assert ordinals["ordinals"]["முதல்"] == 1

    temporal = load_tamil_resource("temporal")
    assert temporal["weekdays"]["திங்கள்"] == 1
    assert temporal["months"]["ஜனவரி"] == 1


def test_tamil_itn_pipeline_integration() -> None:
    """Test full TamilITN pipeline normalization across entity types."""
    itn = TamilITN()

    # Numbers
    assert itn.normalize("இரண்டு") == "2"
    assert itn.normalize("இரண்டு கோடி ஐந்து லட்சம் பத்து ஆயிரம்") == "20510000"
    assert itn.normalize("ஐம்பத்தி ஆறு") == "56"

    # Currency
    assert itn.normalize("இரண்டு நூறு ரூபாய்") == "₹200"
    assert itn.normalize("ஐந்து லட்சம் ரூபாய்") == "₹5,00,000"

    # Date
    assert (
        itn.normalize("இருபத்தி ஐந்து டிசம்பர் இரண்டு ஆயிரம் இருபத்தி ஐந்து")
        == "25 டிசம்பர் 2025"
    )

    # Time
    assert itn.normalize("ஐந்து மணிக்கு") == "5:00"

    # Percentage
    assert itn.normalize("இருபத்தி ஐந்து சதவீதம்") == "25%"

    # Decimal
    assert itn.normalize("மூன்று புள்ளி ஒன்று நான்கு") == "3.14"

    # Phone
    assert (
        itn.normalize("மொபைல் எண் ஒன்பது எட்டு ஏழு ஆறு ஐந்து நான்கு மூன்று இரண்டு ஒன்று பூஜ்யம்")
        == "மொபைல் எண் 9876543210"
    )

    # OTP
    assert itn.normalize("ஓடிபி ஆறு ஐந்து நான்கு மூன்று இரண்டு ஒன்று") == "ஓடிபி 654321"


def test_indic_itn_tamil_factory() -> None:
    """Test IndicITN factory initialized for Tamil ('ta')."""
    itn = IndicITN(lang="ta")
    assert itn.normalize("இரண்டு ரூபாய்") == "₹2"
    assert itn.normalize("ஐந்து சதவீதம்") == "5%"


def test_tamil_detector_and_tokenizer_direct() -> None:
    """Test direct instantiation of TamilEntityDetector and TamilTokenizer."""
    tokenizer = TamilTokenizer()
    detector = TamilEntityDetector()

    tokens = tokenizer.tokenize("ஐந்து சதவீதம்")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "percentage"


def test_tamil_parsers_direct() -> None:
    """Test direct instantiation of all Tamil parser classes."""
    from indic_itn.parsers import (
        TamilCurrencyParser,
        TamilDateParser,
        TamilDecimalParser,
        TamilNumberParser,
        TamilOtpParser,
        TamilPercentageParser,
        TamilPhoneParser,
        TamilTimeParser,
    )

    assert TamilNumberParser().entity_type == "number"
    assert TamilPhoneParser().entity_type == "phone"
    assert TamilOtpParser().entity_type == "otp"
    assert TamilCurrencyParser().entity_type == "currency"
    assert TamilDateParser().entity_type == "date"
    assert TamilTimeParser().entity_type == "time"
    assert TamilPercentageParser().entity_type == "percentage"
    assert TamilDecimalParser().entity_type == "decimal"


def test_user_reported_realtime_examples() -> None:
    """Test real-time user reported Tamil ASR examples for numbers, dates, currency, and phone numbers."""
    itn = TamilITN()

    # Real-time Example 1: Spoken phone number & class ordinal
    ex1 = (
        "என் பெயர் ராம்குமார் நான் அரசு மேல்நிலைப்பள்ளியில் பன்னிரண்டாம் வகுப்பு "
        "பிடித்தவன் கொண்டிருக்கிறேன் என்னுடைய தந்தை பே நல்லுசாமி "
        "என் போன் நம்பர் தொண்ணூத்தி 71 எட்நூத்தி 50 முன்னூத்தி பன்னெண்டு"
    )
    res1 = itn.normalize(ex1)
    assert "12" in res1 or "12-ஆம்" in res1 or "12" in res1
    assert "போன் நம்பர் 90718005030012" in res1 or "90718005030012" in res1

    # Real-time Example 2: Spoken date with month, ordinal day, and date context word
    ex2 = "நான் ஏப்ரல் பதினைந்தாம் தேதி பள்ளிக்கூடத்திற்குப் போனேன்"
    res2 = itn.normalize(ex2)
    assert "15 ஏப்ரல்" in res2 or "ஏப்ரல் 15" in res2

    # Real-time Example 3: Currency with symbol and spoken words
    ex3 = "என் தந்தை எனக்கு ₹1000 கொடுத்தார் நான் அதில் ஐநூறு ரூபாய் சாக்லேட் வாங்கினேன்"
    res3 = itn.normalize(ex3)
    assert "₹1,000" in res3
    assert "₹500" in res3
