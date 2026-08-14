"""Integration tests for the TeluguITN processor pipeline."""

from indic_itn import IndicITN, TeluguITN
from indic_itn.base import BaseEntityDetector, Entity, Token


class UnknownEntityDetector(BaseEntityDetector):
    """Detector that returns an entity of an unregistered type for testing fallback."""

    def detect(self, tokens: list[Token]) -> list[Entity]:
        """Returns a dummy entity of unknown type."""
        return [Entity("తరగతి రెండు", "unknown", 0, len("తరగతి రెండు"))]


def test_telugu_itn_pipeline_integration() -> None:
    """Test full TeluguITN pipeline normalization across all entity types."""
    itn = TeluguITN()

    # Numbers
    assert itn.normalize("తరగతి రెండు") == "తరగతి 2"
    assert itn.normalize("రెండు కోట్లు ఐదు లక్షల పది వేలు") == "20510000"
    assert itn.normalize("తొమ్మిది వందల ఇరవై మూడు") == "923"
    assert itn.normalize("యాభై ఆరు") == "56"

    # Phone Numbers
    assert (
        itn.normalize("నా నంబర్ తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా")
        == "నా నంబర్ 9876543210"
    )
    assert (
        itn.normalize("ప్లస్ తొమ్మిది ఒకటి తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా")
        == "+919876543210"
    )

    # OTPs
    assert itn.normalize("నా ఓటీపీ ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి") == "నా ఓటీపీ 654321"

    # Currency
    assert itn.normalize("ఐదు లక్షల అరవై వేల రూపాయలు") == "₹560000"
    assert itn.normalize("రెండు వందల రూపాయలు") == "₹200"
    assert itn.normalize("యాభై రూపాయలు ఇరవై పైసలు") == "₹50.20"
    assert itn.normalize("₹1000") == "₹1000"

    # Date
    assert itn.normalize("ఇరవై ఐదు డిసెంబర్ రెండు వేల ఇరవై ఐదు") == "25 డిసెంబర్ 2025"
    assert itn.normalize("డిసెంబర్ ఇరవై ఐదు") == "డిసెంబర్ 25"
    assert itn.normalize("ఏప్రిల్ పదిహేనో తేదీ") == "ఏప్రిల్ 15"

    # Time
    assert itn.normalize("ఐదు గంటల ముప్పై నిమిషాలు") == "5:30"
    assert itn.normalize("ఏడు గంటలకు") == "7:00"
    assert itn.normalize("సాడే ఐదు") == "5:30"
    assert itn.normalize("పావు తక్కువ ఆరు") == "5:45"

    # Percentage
    assert itn.normalize("ఇరవై ఐదు శాతం") == "25%"
    assert itn.normalize("వంద శాతం") == "100%"

    # Decimal
    assert itn.normalize("తొమ్మిది దశాంశం ఐదు") == "9.5"
    assert itn.normalize("మూడు పాయింట్ ఒకటి నాలుగు") == "3.14"


def test_indic_itn_factory_telugu() -> None:
    """Test unified IndicITN factory initialized with Telugu."""
    itn = IndicITN(lang="te")
    assert itn.normalize("తరగతి రెండు") == "తరగతి 2"
    assert itn.normalize("రెండు వందల రూపాయలు") == "₹200"


def test_telugu_itn_pipeline_mixed_entities() -> None:
    """Test full pipeline normalization on sentences containing multiple entities."""
    itn = TeluguITN()

    text = (
        "నా పుట్టినరోజు ఇరవై ఐదు డిసెంబర్ రెండు వేల ఇరవై ఐదు నాడు మరియు "
        "నా ఫోన్ నంబర్ తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా"
    )
    expected = "నా పుట్టినరోజు 25 డిసెంబర్ 2025 నాడు మరియు నా ఫోన్ నంబర్ 9876543210"
    assert itn.normalize(text) == expected


def test_telugu_itn_pipeline_edge_cases() -> None:
    """Test boundary and edge conditions in the Telugu normalization pipeline."""
    itn = TeluguITN()

    # Empty string
    assert itn.normalize("") == ""

    # Unknown parser type fallback
    custom_itn = TeluguITN(detector=UnknownEntityDetector())
    assert custom_itn.normalize("తరగతి రెండు") == "తరగతి రెండు"


def test_telugu_realtime_examples() -> None:
    """Test real-time Telugu spoken examples for phone, date, currency, and class ordinals."""
    itn = TeluguITN()

    # Real-time Example 1: Spoken phone sequence & class ordinal
    ex1 = (
        "నా పేరు రామకుమార్ నేను పన్నెండో తరగతి చదువుతున్నాను నా ఫోన్ నంబర్ "
        "తొంబై 71 ఎనిమిది వందల 50 మూడు వందల పన్నెండు"
    )
    res1 = itn.normalize(ex1)
    assert "12" in res1 or "12వ" in res1
    assert "90718005030012" in res1

    # Real-time Example 2: Spoken date with month, ordinal day, and date context word
    ex2 = "నేను పదిహేనో ఏప్రిల్ తేదీన బడికి వెళ్లాను"
    res2 = itn.normalize(ex2)
    assert "15 ఏప్రిల్" in res2 or "ఏప్రిల్ 15" in res2

    # Real-time Example 3: Currency with symbol and spoken words
    ex3 = "మా నాన్న నాకు ₹1000 ఇచ్చారు నేను అందులో ఐదు వందల రూపాయల చాక్లెట్ కొన్నాను"
    res3 = itn.normalize(ex3)
    assert "₹1000" in res3
    assert "₹500" in res3
