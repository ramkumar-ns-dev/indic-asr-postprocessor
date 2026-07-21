"""Unit tests for the TeluguEntityDetector module."""

from indic_itn.detector import IndicEntityDetector, TeluguEntityDetector
from indic_itn.tokenizer import HindiTokenizer, TeluguTokenizer


def test_telugu_detector_entities() -> None:
    """Test candidate entity detection for Telugu text across entity types."""
    tokenizer = TeluguTokenizer()
    detector = TeluguEntityDetector()

    # 1. Number entity
    tokens = tokenizer.tokenize("తరగతి రెండు")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "number"
    assert entities[0].text == "రెండు"

    # 2. Currency entity
    tokens = tokenizer.tokenize("రెండు వందల రూపాయలు")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "currency"
    assert entities[0].text == "రెండు వందల రూపాయలు"

    # 3. Currency with paise
    tokens = tokenizer.tokenize("యాభై రూపాయలు ఇరవై పైసలు")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "currency"
    assert entities[0].text == "యాభై రూపాయలు ఇరవై పైసలు"

    # 4. Date entity
    tokens = tokenizer.tokenize("ఇరవై ఐదు డిసెంబర్ రెండు వేల ఇరవై ఐదు")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "date"

    # 5. Standalone weekday date
    tokens = tokenizer.tokenize("సోమవారం")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "date"
    assert entities[0].text == "సోమవారం"

    # 6. Numeric date
    tokens = tokenizer.tokenize("15-08-1947")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "date"
    assert entities[0].text == "15-08-1947"

    # 7. Time entity
    tokens = tokenizer.tokenize("ఐదు గంటల ముప్పై నిమిషాలు")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "time"

    # 8. Numeric time
    tokens = tokenizer.tokenize("10:30 pm")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "time"

    # 9. Time with Telugu modifier "పావు తక్కువ"
    tokens = tokenizer.tokenize("పావు తక్కువ ఆరు")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "time"

    # 10. Time with Telugu modifier suffix "ఒకటి నర"
    tokens = tokenizer.tokenize("ఒకటి నర")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "time"

    # 11. Percentage entity
    tokens = tokenizer.tokenize("ఇరవై ఐదు శాతం")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "percentage"

    # 12. Decimal entity
    tokens = tokenizer.tokenize("తొమ్మిది దశాంశం ఐదు")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "decimal"

    # 13. Phone entity
    tokens = tokenizer.tokenize(
        "ఫోన్ నంబర్ తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా"
    )
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "phone"

    # 14. OTP entity
    tokens = tokenizer.tokenize("ఓటీపీ ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి")
    entities = detector.detect(tokens)
    assert len(entities) == 1
    assert entities[0].entity_type == "otp"


def test_indic_detector_telugu_and_hindi() -> None:
    """Test IndicEntityDetector initialized with language 'te' and 'hi'."""
    detector_te = IndicEntityDetector(lang="te")
    tokenizer_te = TeluguTokenizer()

    tokens_te = tokenizer_te.tokenize("ఐదు శాతం")
    entities_te = detector_te.detect(tokens_te)
    assert len(entities_te) == 1
    assert entities_te[0].entity_type == "percentage"

    detector_hi = IndicEntityDetector(lang="hi")
    tokenizer_hi = HindiTokenizer()
    tokens_hi = tokenizer_hi.tokenize("पांच प्रतिशत")
    entities_hi = detector_hi.detect(tokens_hi)
    assert len(entities_hi) == 1
    assert entities_hi[0].entity_type == "percentage"
