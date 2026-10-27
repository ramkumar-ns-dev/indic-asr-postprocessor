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
    assert itn.normalize("ఐదు లక్షల అరవై వేల రూపాయలు") == "₹5,60,000"
    assert itn.normalize("రెండు వందల రూపాయలు") == "₹200"
    assert itn.normalize("యాభై రూపాయలు ఇరవై పైసలు") == "₹50.20"
    assert itn.normalize("₹1000") == "₹1,000"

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
    assert "₹1,000" in res3
    assert "₹500" in res3


def test_telugu_bug1_number_ranges() -> None:
    """Test Bug 1: Range expressions with numeric, spoken, and mixed endpoints."""
    itn = TeluguITN()

    # English range in Telugu session
    assert itn.normalize("Read pages 5 to 10.") == "Read pages 5 to 10."
    assert itn.normalize("Read pages five to ten.") == "Read pages 5 to 10."

    # Telugu spoken number ranges
    assert itn.normalize("పేజీలు ఐదు నుండి పది చదవండి") == "పేజీలు 5 నుండి 10 చదవండి"
    assert itn.normalize("పేజీలు 5 నుండి 10 చదవండి") == "పేజీలు 5 నుండి 10 చదవండి"
    assert itn.normalize("పేజీలు 5 నుంచి 10 చదవండి") == "పేజీలు 5 నుంచి 10 చదవండి"
    assert itn.normalize("పేజీలు ఐదు నుంచి పది చదవండి") == "పేజీలు 5 నుంచి 10 చదవండి"
    assert itn.normalize("పేజీలు 5 నుండి 10 వరకు చదవండి") == "పేజీలు 5 నుండి 10 వరకు చదవండి"
    assert itn.normalize("పేజీలు ఐదు నుంచి పది వరకు చదవండి") == "పేజీలు 5 నుంచి 10 వరకు చదవండి"

    # Hyphenated ranges
    assert itn.normalize("పేజీలు 5-10 చదవండి") == "పేజీలు 5-10 చదవండి"
    assert itn.normalize("పేజీలు ఐదు-పది చదవండి") == "పేజీలు 5-10 చదవండి"

    # Pre-nominal / word order variations
    assert itn.normalize("5 to 10 pages") == "5 to 10 pages"
    assert itn.normalize("five to ten pages") == "5 to 10 pages"

    # Range with మధ్య
    assert itn.normalize("5 మరియు 10 మధ్య") == "5 మరియు 10 మధ్య"
    assert itn.normalize("ఐదు మరియు పది మధ్య") == "5 మరియు 10 మధ్య"

    # Mixed Telugu-English ranges
    assert itn.normalize("పేజీలు five to ten చదవండి") == "పేజీలు 5 to 10 చదవండి"
    assert itn.normalize("Read పేజీలు 5 to 10.") == "Read పేజీలు 5 to 10."


def test_telugu_bug2_ordinals() -> None:
    """Test Bug 2: Ordinal numbers in Telugu and mixed English speech."""
    itn = TeluguITN()

    # English ordinals embedded in session
    assert itn.normalize("I came second.") == "I came 2nd."
    assert itn.normalize("I came first.") == "I came 1st."
    assert itn.normalize("She came third.") == "She came 3rd."
    assert itn.normalize("He finished fourth.") == "He finished 4th."
    assert itn.normalize("నేను second వచ్చాను") == "నేను 2nd వచ్చాను"
    assert itn.normalize("నేను second స్థానంలో వచ్చాను") == "నేను 2nd స్థానంలో వచ్చాను"

    # Telugu ordinals with context words
    assert itn.normalize("నేను రెండో స్థానంలో వచ్చాను") == "నేను 2 స్థానంలో వచ్చాను"
    assert itn.normalize("నేను మొదటి స్థానంలో ఉన్నాను") == "నేను 1 స్థానంలో ఉన్నాను"
    assert itn.normalize("నేను పన్నెండో తరగతి చదువుతున్నాను") == "నేను 12 తరగతి చదువుతున్నాను"
    assert itn.normalize("రెండో రౌండ్") == "2 రౌండ్"
    assert itn.normalize("రెండో సారి") == "2 సారి"

    # Non-ordinal ordinary words preservation
    assert itn.normalize("స్కూల్") == "స్కూల్"
    assert itn.normalize("మార్కెట్") == "మార్కెట్"


def test_telugu_bug3_repeated_and_distributive_numbers() -> None:
    """Test Bug 3: Repeated number words and distributive expressions."""
    itn = TeluguITN()

    # Distributive sentences
    assert (
        itn.normalize("Give two books to each child.") == "Give 2 books to each child."
    )
    assert (
        itn.normalize("ప్రతి పిల్లవాడికి రెండు పుస్తకాలు ఇవ్వండి") == "ప్రతి పిల్లవాడికి 2 పుస్తకాలు ఇవ్వండి"
    )
    assert itn.normalize("ఒక్కొక్కరికి రెండు పుస్తకాలు ఇవ్వండి") == "ఒక్కొక్కరికి 2 పుస్తకాలు ఇవ్వండి"
    assert itn.normalize("ఒక్కొక్కరికి 2 పుస్తకాలు ఇవ్వండి") == "ఒక్కొక్కరికి 2 పుస్తకాలు ఇవ్వండి"

    # Reduplicated/repeated numbers: must not merge into a single number
    assert itn.normalize("రెండు రెండు పుస్తకాలు ఇవ్వండి") == "2 2 పుస్తకాలు ఇవ్వండి"
    assert itn.normalize("ఐదు ఐదు పుస్తకాలు") == "5 5 పుస్తకాలు"
    assert itn.normalize("ఒకటి ఒకటి") == "1 1"


def test_telugu_bug4_mixed_language_speech() -> None:
    """Test Bug 4: Mixed Telugu-English speech normalization."""
    itn = TeluguITN()

    # English sentence with existing numeric tokens
    assert itn.normalize("I need 2 pens, please.") == "I need 2 pens, please."
    assert itn.normalize("I need two pens, please.") == "I need 2 pens, please."

    # Telugu sentence with English noun and spoken Telugu number
    assert itn.normalize("నాకు రెండు pens కావాలి") == "నాకు 2 pens కావాలి"

    # Telugu sentence with English number word
    assert itn.normalize("నాకు two pens కావాలి") == "నాకు 2 pens కావాలి"
    assert itn.normalize("నాకు two పెన్నులు కావాలి") == "నాకు 2 పెన్నులు కావాలి"

    # Telugu counting classifier with English number
    assert itn.normalize("2 మంది పిల్లలు") == "2 మంది పిల్లలు"
    assert itn.normalize("two మంది పిల్లలు") == "2 మంది పిల్లలు"

    # Multiple independent quantities
    assert itn.normalize("నాకు 2 pens మరియు 3 books కావాలి") == "నాకు 2 pens మరియు 3 books కావాలి"
    assert (
        itn.normalize("నాకు రెండు pens మరియు మూడు books కావాలి")
        == "నాకు 2 pens మరియు 3 books కావాలి"
    )


def test_telugu_bug5_person_counts() -> None:
    """Test Bug 5.A: Telugu person-count expressions and classifiers."""
    itn = TeluguITN()

    # Spoken person numerals
    assert itn.normalize("ఒక్క మనిషి") == "1 మనిషి"
    assert itn.normalize("ఇద్దరు వ్యక్తులు") == "2 వ్యక్తులు"
    assert itn.normalize("ముగ్గురు మనుషులు") == "3 మనుషులు"
    assert itn.normalize("నలుగురు ముసలి వాళ్ళు") == "4 ముసలి వాళ్ళు"
    assert itn.normalize("ఐదుగురు పిల్లలు") == "5 పిల్లలు"

    # Already-numeric person-count expressions with classifier మంది
    assert itn.normalize("10 మంది పిల్లలు") == "10 మంది పిల్లలు"
    assert itn.normalize("11 మంది ముసలి వాళ్ళు") == "11 మంది ముసలి వాళ్ళు"
    # Noisy ASR transcription token preserved safely
    assert itn.normalize("12 మంది మంచిువాళ్ళ") == "12 మంది మంచిువాళ్ళ"

    # Spoken number with classifier మంది
    assert itn.normalize("పది మంది పిల్లలు") == "10 మంది పిల్లలు"


def test_telugu_bug5_large_numbers_and_currency() -> None:
    """Test Bug 5.B: Large numbers and Telugu currency expressions."""
    itn = TeluguITN()

    # Pre-existing numeric tokens
    assert itn.normalize("నాకు 1000000 కావాలి") == "నాకు 1000000 కావాలి"

    # Spoken వెయ్యి with currency
    assert itn.normalize("నాకు వెయ్యి రూపాయలు కావాలి") == "నాకు ₹1,000 కావాలి"

    # Hundreds composition
    assert itn.normalize("నాకు 15 వందలు కావాలి") == "నాకు 1500 కావాలి"
    assert itn.normalize("నాకు పదిహేను వందలు కావాలి") == "నాకు 1500 కావాలి"

    # Ambiguous expressions: safely preserved without false normalization
    assert itn.normalize("నాకు 3004 వందలు కావాలి") == "నాకు 3004 వందలు కావాలి"
    assert itn.normalize("నాకు కు 5400 రూపాయ 5 కావాలి") == "నాకు కు 5400 రూపాయ 5 కావాలి"


def test_telugu_bug5_repeated_digits_and_number_nouns() -> None:
    """Test Bug 5.C: Repeated digits and number-related nouns."""
    itn = TeluguITN()

    # Count followed by plural number noun: must not concatenate into multi-digit number
    assert itn.normalize("2 తొమ్మిదిలు") == "2 తొమ్మిదిలు"
    assert itn.normalize("2 ఆరులు") == "2 ఆరులు"
    assert itn.normalize("2 ఒకట్లు") == "2 ఒకట్లు"
    assert itn.normalize("రెండు తొమ్మిదిలు") == "2 తొమ్మిదిలు"
    assert itn.normalize("రెండు ఆరులు") == "2 ఆరులు"
    assert itn.normalize("రెండు ఒకట్లు") == "2 ఒకట్లు"

    # Pre-existing numeric tokens
    assert itn.normalize("333") == "333"
    assert itn.normalize("300") == "300"

    # Hundreds multiplier
    assert itn.normalize("3 వందలు") == "300"
    assert itn.normalize("మూడు వందలు") == "300"


def test_telugu_voice_conversation_reproduction() -> None:
    """Test voice conversation reproduction case: మనుషులు 2, మహిళలు 2."""
    itn = TeluguITN()

    # Pre-normalized numeric output
    assert itn.normalize("మనుషులు 2, మహిళలు 2") == "మనుషులు 2, మహిళలు 2"

    # Spoken ITN input
    assert itn.normalize("మనుషులు రెండు, మహిళలు రెండు") == "మనుషులు 2, మహిళలు 2"
    assert itn.normalize("ఇద్దరు మనుషులు, ఇద్దరు మహిళలు") == "2 మనుషులు, 2 మహిళలు"
