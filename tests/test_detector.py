"""Unit tests for the HindiEntityDetector."""

from indic_itn import HindiTokenizer
from indic_itn.detector import HindiEntityDetector


def test_detector_numbers() -> None:
    """Verify detection of plain numbers."""
    tokenizer = HindiTokenizer()
    detector = HindiEntityDetector()

    tokens = tokenizer.tokenize("तीन सौ बावन")
    entities = detector.detect(tokens)

    assert len(entities) == 1
    assert entities[0].entity_type == "number"
    assert entities[0].text == "तीन सौ बावन"


def test_detector_phone() -> None:
    """Verify detection of phone numbers."""
    tokenizer = HindiTokenizer()
    detector = HindiEntityDetector()

    # 10 digits spoken individually
    tokens = tokenizer.tokenize("नौ आठ सात छह पांच चार तीन दो एक शून्य")
    entities = detector.detect(tokens)

    assert len(entities) == 1
    assert entities[0].entity_type == "phone"
    assert entities[0].text == "नौ आठ सात छह पांच चार तीन दो एक शून्य"

    # Numeric phone representation
    tokens = tokenizer.tokenize("9876543210")
    entities = detector.detect(tokens)

    assert len(entities) == 1
    assert entities[0].entity_type == "phone"
    assert entities[0].text == "9876543210"


def test_detector_otp() -> None:
    """Verify detection of OTP codes."""
    tokenizer = HindiTokenizer()
    detector = HindiEntityDetector()

    # Spoken sequence of 4 digits
    tokens = tokenizer.tokenize("चार पांच दो छह")
    entities = detector.detect(tokens)

    assert len(entities) == 1
    assert entities[0].entity_type == "otp"
    assert entities[0].text == "चार पांच दो छह"

    # Spoken sequence of 6 digits
    tokens = tokenizer.tokenize("एक दो तीन चार पांच छह")
    entities = detector.detect(tokens)

    assert len(entities) == 1
    assert entities[0].entity_type == "otp"
    assert entities[0].text == "एक दो तीन चार पांच छह"


def test_detector_currency() -> None:
    """Verify detection of currency values."""
    tokenizer = HindiTokenizer()
    detector = HindiEntityDetector()

    # Currency with rupees
    tokens = tokenizer.tokenize("पांच सौ रुपये")
    entities = detector.detect(tokens)

    assert len(entities) == 1
    assert entities[0].entity_type == "currency"
    assert entities[0].text == "पांच सौ रुपये"

    # Currency with paise
    tokens = tokenizer.tokenize("दस पैसे")
    entities = detector.detect(tokens)

    assert len(entities) == 1
    assert entities[0].entity_type == "currency"
    assert entities[0].text == "दस पैसे"

    # Split currency rupees and paise
    tokens = tokenizer.tokenize("पांच रुपये पचास पैसे")
    entities = detector.detect(tokens)

    assert len(entities) == 1
    assert entities[0].entity_type == "currency"
    assert entities[0].text == "पांच रुपये पचास पैसे"


def test_detector_date() -> None:
    """Verify detection of date forms."""
    tokenizer = HindiTokenizer()
    detector = HindiEntityDetector()

    # Standalone weekday
    tokens = tokenizer.tokenize("सोमवार")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "date"

    # Numeric date string
    tokens = tokenizer.tokenize("15-08-1947")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "date"
    assert entities[0].text == "15-08-1947"

    # Written date format: [Num] [Month] [Num]
    tokens = tokenizer.tokenize("पंद्रह अगस्त उन्नीस सौ सैंतालीस")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "date"
    assert entities[0].text == "पंद्रह अगस्त उन्नीस सौ सैंतालीस"

    # Written date format: [Num] [Month]
    tokens = tokenizer.tokenize("पंद्रह अगस्त")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "date"
    assert entities[0].text == "पंद्रह अगस्त"

    # Written date format: [Month] [Num]
    tokens = tokenizer.tokenize("अगस्त पंद्रह")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "date"
    assert entities[0].text == "अगस्त पंद्रह"


def test_detector_time() -> None:
    """Verify detection of time forms."""
    tokenizer = HindiTokenizer()
    detector = HindiEntityDetector()

    # Numeric time with am/pm
    tokens = tokenizer.tokenize("10:30 pm")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "time"
    assert entities[0].text == "10:30 pm"

    # Standalone numeric time
    tokens = tokenizer.tokenize("10:30")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "time"
    assert entities[0].text == "10:30"

    # Hour standalone
    tokens = tokenizer.tokenize("चार बजे")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "time"
    assert entities[0].text == "चार बजे"

    # Hour with modifier
    tokens = tokenizer.tokenize("साढ़े पांच बजे")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "time"
    assert entities[0].text == "साढ़े पांच बजे"

    # Hour and minute written
    tokens = tokenizer.tokenize("दस बजकर पच्चीस मिनट")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "time"
    assert entities[0].text == "दस बजकर पच्चीस मिनट"
