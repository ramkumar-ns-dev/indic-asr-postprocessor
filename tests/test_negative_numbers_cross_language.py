"""Cross-language regression test suite for negative numbers and signed measurements.

Tests negative integers, decimals, percentages, currency, temperatures,
measurements, ranges, code-mixing, false-positive safeguards, and idempotency
across all 7 registered languages: English, Hindi, Marathi, Kannada, Odia, Telugu, Tamil.
"""

import pytest
from indic_itn.base import Entity
from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.engine import IndicITNEngine
from indic_itn.main import (
    EnglishITN,
    HindiITN,
    KannadaITN,
    MarathiITN,
    OdiaITN,
    TamilITN,
    TeluguITN,
)
from indic_itn.parsers.currency import CurrencyParser
from indic_itn.parsers.decimal import DecimalParser
from indic_itn.parsers.number import NumberParser
from indic_itn.parsers.percentage import PercentageParser

# ==============================================================================
# 1. Unit Tests for Shared Sign-Parsing in Parsers
# ==============================================================================


class TestSharedSignParsing:
    """Unit tests verifying sign-handling in standalone parsers."""

    def test_number_parser_negative(self) -> None:
        """Verify NumberParser parses signed number entities."""
        parser = NumberParser(lang="en")
        assert parser.parse(Entity("minus five", "number", 0, 10)) == "-5"
        assert parser.parse(Entity("negative ten", "number", 0, 12)) == "-10"
        assert parser.parse(Entity("-5", "number", 0, 2)) == "-5"
        assert (
            parser.parse(Entity("five", "number", 0, 4, metadata={"is_negative": True}))
            == "-5"
        )

    def test_decimal_parser_negative(self) -> None:
        """Verify DecimalParser parses signed decimal entities."""
        parser = DecimalParser(lang="en")
        assert parser.parse(Entity("minus five point five", "decimal", 0, 21)) == "-5.5"
        assert parser.parse(Entity("minus zero point five", "decimal", 0, 21)) == "-0.5"
        assert parser.parse(Entity("-3.14", "decimal", 0, 5)) == "-3.14"

    def test_percentage_parser_negative(self) -> None:
        """Verify PercentageParser parses signed percentage entities."""
        parser = PercentageParser(lang="en")
        assert (
            parser.parse(Entity("minus twenty five percent", "percentage", 0, 25))
            == "-25%"
        )
        assert parser.parse(Entity("-25%", "percentage", 0, 4)) == "-25%"

    def test_currency_parser_negative(self) -> None:
        """Verify CurrencyParser parses signed currency entities."""
        parser = CurrencyParser(lang="hi")
        assert parser.parse(Entity("माइनस १०० रुपये", "currency", 0, 15)) == "-₹100"
        assert parser.parse(Entity("माइनस 500 रुपये", "currency", 0, 15)) == "-₹500"


# ==============================================================================
# 2. Canonical Acceptance Targets (from Spec Section 2)
# ==============================================================================


class TestCanonicalAcceptanceTargets:
    """Acceptance tests directly verifying Section 2 specifications."""

    @pytest.fixture
    def engine(self) -> IndicITNEngine:
        """Fixture returning English ITN engine."""
        return IndicITNEngine("en")

    @pytest.mark.parametrize(
        ("input_text", "expected_output"),
        [
            ("minus five degrees", "-5 degrees"),
            ("negative five degrees", "-5 degrees"),
            ("minus 5 degrees", "-5 degrees"),
            ("negative 5 degrees", "-5 degrees"),
            ("minus five point five degrees", "-5.5 degrees"),
            ("minus zero point five", "-0.5"),
            ("minus twenty five percent", "-25%"),
            ("minus 5 kg", "-5 kg"),
            ("minus 100 rupees", "-₹100"),
            ("temperature is minus five degrees", "temperature is -5 degrees"),
            ("temperature is -5 degrees", "temperature is -5 degrees"),
            ("temperature is −5 degrees", "temperature is -5 degrees"),
            ("minus five to minus one", "-5 to -1"),
            ("minus five to ten", "-5 to 10"),
        ],
    )
    def test_canonical_examples(
        self, engine: IndicITNEngine, input_text: str, expected_output: str
    ) -> None:
        """Verify exact canonical examples match expected outputs."""
        assert engine.normalize(input_text) == expected_output


# ==============================================================================
# 3. Cross-Language Negative Number Normalization Matrix
# ==============================================================================


class TestCrossLanguageNegativeNumbers:
    """Verify negative number normalization across all 7 registered languages."""

    @pytest.mark.parametrize(
        ("lang", "input_text", "expected"),
        [
            # English
            ("en", "minus five", "-5"),
            ("en", "negative five", "-5"),
            ("en", "minus 5", "-5"),
            ("en", "negative 5", "-5"),
            ("en", "minus one hundred twenty", "-120"),
            ("en", "negative 1000", "-1000"),
            ("en", "-5", "-5"),
            ("en", "−5", "-5"),
            # Hindi
            ("hi", "माइनस पांच", "-5"),
            ("hi", "ऋण पांच", "-5"),
            ("hi", "माइनस 5", "-5"),
            ("hi", "ऋण 5", "-5"),
            ("hi", "माइनस एक सौ बीस", "-120"),
            ("hi", "-5", "-5"),
            ("hi", "−5", "-5"),
            # Marathi
            ("mr", "मायनस पाच", "-5"),
            ("mr", "ऋण पाच", "-5"),
            ("mr", "उणे पाच", "-5"),
            ("mr", "मायनस 5", "-5"),
            ("mr", "-5", "-5"),
            ("mr", "−5", "-5"),
            # Kannada
            ("kn", "ಮೈನಸ್ ಐದು", "-5"),
            ("kn", "ಋಣ ಐದು", "-5"),
            ("kn", "ಮೈನಸ್ 5", "-5"),
            ("kn", "-5", "-5"),
            ("kn", "−5", "-5"),
            # Odia
            ("or", "ମାଇନସ ପାଞ୍ଚ", "-5"),
            ("or", "ଋଣ ପାଞ୍ଚ", "-5"),
            ("or", "ମାଇନସ 5", "-5"),
            ("or", "-5", "-5"),
            ("or", "−5", "-5"),
            # Telugu
            ("te", "మైనస్ ఐదు", "-5"),
            ("te", "ఋణ ఐదు", "-5"),
            ("te", "మైనస్ 5", "-5"),
            ("te", "-5", "-5"),
            ("te", "−5", "-5"),
            # Tamil
            ("ta", "மைனஸ் ஐந்து", "-5"),
            ("ta", "எதிர்மறை ஐந்து", "-5"),
            ("ta", "மைனஸ் 5", "-5"),
            ("ta", "-5", "-5"),
            ("ta", "−5", "-5"),
        ],
    )
    def test_signed_integers_across_languages(
        self, lang: str, input_text: str, expected: str
    ) -> None:
        """Verify signed integer conversion across all registered languages."""
        engine = IndicITNEngine(lang)
        assert engine.normalize(input_text) == expected

    @pytest.mark.parametrize(
        ("lang", "word"),
        [
            ("hi", "पांच"),
            ("mr", "पाच"),
            ("kn", "ಐದು"),
            ("or", "ପାଞ୍ଚ"),
            ("te", "ఐదు"),
            ("ta", "ஐந்து"),
        ],
    )
    def test_code_mixed_english_markers(self, lang: str, word: str) -> None:
        """Verify code-mixed English markers ('minus', 'negative') in all Indic languages."""
        engine = IndicITNEngine(lang)
        assert engine.normalize(f"minus {word}") == "-5"
        assert engine.normalize(f"negative {word}") == "-5"


# ==============================================================================
# 4. Decimals, Percentages, and Currency
# ==============================================================================


class TestSignedDecimalsPercentagesAndCurrency:
    """Verify signed decimals, percentages, and currencies across languages."""

    @pytest.mark.parametrize(
        ("lang", "input_text", "expected"),
        [
            ("en", "minus three point five", "-3.5"),
            ("en", "minus zero point zero five", "-0.05"),
            ("en", "minus 3.14", "-3.14"),
            ("en", "-3.14", "-3.14"),
            ("hi", "माइनस तीन दशमलव पांच", "-3.5"),
            ("hi", "माइनस शून्य दशमलव पांच", "-0.5"),
            ("hi", "माइनस 3.14", "-3.14"),
            ("mr", "मायनस तीन दशांश पाच", "-3.5"),
            ("kn", "ಮೈನಸ್ ಮೂರು ಬಿಂದು ಐದು", "-3.5"),
            ("te", "మైనస్ మూడు పాయింట్ ఐదు", "-3.5"),
            ("ta", "மைனஸ் மூன்று புள்ளி ஐந்து", "-3.5"),
        ],
    )
    def test_signed_decimals(self, lang: str, input_text: str, expected: str) -> None:
        """Verify signed decimal normalization across languages."""
        engine = IndicITNEngine(lang)
        assert engine.normalize(input_text) == expected

    @pytest.mark.parametrize(
        ("lang", "input_text", "expected"),
        [
            ("en", "minus five percent", "-5%"),
            ("en", "minus twelve point five percent", "-12.5%"),
            ("en", "minus 25%", "-25%"),
            ("en", "-25%", "-25%"),
            ("hi", "माइनस पांच प्रतिशत", "-5%"),
            ("hi", "माइनस पच्चीस प्रतिशत", "-25%"),
            ("hi", "माइनस 25%", "-25%"),
            ("mr", "मायनस पाच टक्के", "-5%"),
            ("kn", "ಮೈನಸ್ ಇಪ್ಪತ್ತೈದು ಶೇಕಡ", "-25%"),
            ("or", "ମାଇନସ ପଚିଶ ପ୍ରତିଶତ", "-25%"),
            ("te", "మైనస్ ఇరవై ఐదు శాతం", "-25%"),
            ("ta", "மைனஸ் இருபத்தி ஐந்து சதவீதம்", "-25%"),
        ],
    )
    def test_signed_percentages(
        self, lang: str, input_text: str, expected: str
    ) -> None:
        """Verify signed percentage normalization across languages."""
        engine = IndicITNEngine(lang)
        assert engine.normalize(input_text) == expected

    @pytest.mark.parametrize(
        ("lang", "input_text", "expected"),
        [
            ("en", "minus one hundred rupees", "-₹100"),
            ("en", "minus 100 rupees", "-₹100"),
            ("en", "minus 50 dollars", "-$50"),
            ("hi", "माइनस सौ रुपये", "-₹100"),
            ("hi", "माइनस 500 रुपये", "-₹500"),
            ("mr", "मायनस शंभर रुपये", "-₹100"),
            ("kn", "ಮೈನಸ್ ನೂರು ರೂಪಾಯಿ", "-₹100"),
            ("te", "మైనస్ వంద రూపాయలు", "-₹100"),
            ("ta", "மைனஸ் நூறு ரூபாய்", "-₹100"),
        ],
    )
    def test_signed_currency(self, lang: str, input_text: str, expected: str) -> None:
        """Verify signed currency amounts maintain sign and symbol ordering."""
        engine = IndicITNEngine(lang)
        assert engine.normalize(input_text) == expected

    def test_signed_currency_text_format(self) -> None:
        """Verify signed currency with text format policy."""
        config = PipelineConfig(currency_format="text")
        engine = IndicITNEngine("en", config=config)
        assert engine.normalize("minus 100 rupees") == "-100 rupees"


# ==============================================================================
# 5. Temperatures, Measurements, and Units
# ==============================================================================


class TestSignedMeasurementsAndTemperatures:
    """Verify signed temperatures and physical measurements."""

    def test_english_temperatures_and_measurements(self) -> None:
        """Verify English signed temperatures and units."""
        itn = EnglishITN()
        assert itn.normalize("minus five degrees") == "-5 degrees"
        assert itn.normalize("minus thirty seven point five degrees") == "-37.5 degrees"
        assert itn.normalize("minus 5 kg") == "-5 kg"
        assert itn.normalize("temperature is -5 degrees") == "temperature is -5 degrees"
        assert itn.normalize("temperature is −5 degrees") == "temperature is -5 degrees"

    def test_marathi_temperatures_and_measurements(self) -> None:
        """Verify Marathi signed temperatures, stray letter cleaning, and units."""
        itn = MarathiITN()
        assert itn.normalize("मायनस ५ डिग्री") == "-5 डिग्री"
        assert itn.normalize("मायनस पाच डिग्री") == "-5 डिग्री"
        assert itn.normalize("मायनस 5 डिग्रीe") == "-5 डिग्री"
        assert itn.normalize("मायनस ५ किलोग्राम") == "-5 kg"
        assert itn.normalize("मायनस १० मीटर") == "-10 m"

    def test_kannada_temperatures_and_measurements(self) -> None:
        """Verify Kannada signed temperatures, stray letter cleaning, and units."""
        itn = KannadaITN()
        assert itn.normalize("ಮೈನಸ್ 5 ಡಿಗ್ರಿe") == "-5 ಡಿಗ್ರಿ"
        assert itn.normalize("ಮೈನಸ್ ಐದು ಡಿಗ್ರಿ") == "-5 ಡಿಗ್ರಿ"
        assert itn.normalize("ಮೈನಸ್ ಐದು ಕಿಲೋಗ್ರಾಂ") == "-5 kg"

    def test_odia_temperatures_and_measurements(self) -> None:
        """Verify Odia signed temperatures, stray letter cleaning, and units."""
        itn = OdiaITN()
        assert itn.normalize("ମାଇନସ 5 ଡିଗ୍ରୀe") == "-5 ଡିଗ୍ରୀ"
        assert itn.normalize("ମାଇନସ ପାଞ୍ଚ ଡିଗ୍ରୀ") == "-5 ଡିଗ୍ରୀ"
        assert itn.normalize("ମାଇନସ ପାଞ୍ଚ କିଲୋଗ୍ରାମ") == "-5 kg"

    def test_hindi_temperatures_and_measurements(self) -> None:
        """Verify Hindi signed temperatures and measurements."""
        itn = HindiITN()
        assert itn.normalize("माइनस पांच डिग्री") == "-5 डिग्री"
        assert itn.normalize("माइनस 5 kg") == "-5 kg"

    def test_telugu_temperatures_and_measurements(self) -> None:
        """Verify Telugu signed temperatures and measurements."""
        itn = TeluguITN()
        assert itn.normalize("మైనస్ ఐదు డిగ్రీలు") == "-5 డిగ్రీలు"

    def test_tamil_temperatures_and_measurements(self) -> None:
        """Verify Tamil signed temperatures and measurements."""
        itn = TamilITN()
        assert itn.normalize("மைனஸ் ஐந்து டிகிரி") == "-5 டிகிரி"


# ==============================================================================
# 6. Critical False-Positive Safeguards (from Spec Section 5)
# ==============================================================================


class TestFalsePositiveSafeguards:
    """Ensure negative-number normalization does not corrupt non-negative expressions."""

    @pytest.mark.parametrize(
        ("lang", "input_text", "expected"),
        [
            # Binary subtraction
            ("en", "10 minus 5", "10 minus 5"),
            ("en", "ten minus five", "10 minus 5"),
            ("en", "10 - 5", "10 - 5"),
            ("hi", "10 माइनस 5", "10 माइनस 5"),
            ("hi", "दस माइनस पांच", "10 माइनस 5"),
            ("mr", "10 मायनस 5", "10 मायनस 5"),
            ("mr", "दहा मायनस पाच", "10 मायनस 5"),
            ("kn", "10 ಮೈನಸ್ 5", "10 ಮೈನಸ್ 5"),
            ("kn", "ಹತ್ತು ಮೈನಸ್ ಐದು", "10 ಮೈನಸ್ 5"),
            # Ordinary prose containing 'minus' or 'negative'
            (
                "en",
                "the negative impact of the decision",
                "the negative impact of the decision",
            ),
            (
                "en",
                "on the minus side there are risks",
                "on the minus side there are risks",
            ),
            ("en", "he received negative feedback", "he received negative feedback"),
            ("en", "a negative result was observed", "a negative result was observed"),
            ("hi", "ऋण मुक्ति बहुत अच्छी बात है", "ऋण मुक्ति बहुत अच्छी बात है"),
            ("mr", "ऋण फेडणे आवश्यक आहे", "ऋण फेडणे आवश्यक आहे"),
            # Phone numbers, OTPs, identifiers
            ("en", "call 98765-43210 immediately", "call 98765-43210 immediately"),
            ("en", "phone +919876543210", "phone +919876543210"),
            ("en", "case COVID-19 report", "case COVID-19 report"),
            # Dates and Times
            ("en", "meeting on 12-08-2026", "meeting on 12-08-2026"),
            ("en", "flight at 5:30 pm", "flight at 5:30 pm"),
            # Ranges
            (
                "en",
                "temperatures between minus five to ten",
                "temperatures between -5 to 10",
            ),
            ("hi", "माइनस पांच से दस", "-5 से 10"),
            ("mr", "मायनस पाच ते दहा", "-5 ते 10"),
        ],
    )
    def test_safeguards_preserve_context(
        self, lang: str, input_text: str, expected: str
    ) -> None:
        """Verify subtraction, prose, phone numbers, and dates are preserved."""
        engine = IndicITNEngine(lang)
        assert engine.normalize(input_text) == expected


# ==============================================================================
# 7. Idempotency Tests
# ==============================================================================


class TestIdempotency:
    """Verify normalizing already normalized output produces identical output."""

    @pytest.mark.parametrize(
        ("lang", "normalized_text"),
        [
            ("en", "-5 degrees"),
            ("en", "temperature is -5 degrees"),
            ("en", "-0.5"),
            ("en", "-25%"),
            ("en", "-₹100"),
            ("en", "-5 kg"),
            ("en", "-5 to -1"),
            ("en", "10 minus 5"),
            ("hi", "-5 डिग्री"),
            ("hi", "-₹100"),
            ("hi", "-25%"),
            ("mr", "-5 डिग्री"),
            ("mr", "-5 kg"),
            ("kn", "-5 ಡಿಗ್ರಿ"),
            ("kn", "-25%"),
            ("or", "-5 ଡିଗ୍ରୀ"),
            ("or", "-25%"),
            ("te", "-5"),
            ("te", "-25%"),
            ("ta", "-5"),
            ("ta", "-25%"),
        ],
    )
    def test_idempotent_normalization(self, lang: str, normalized_text: str) -> None:
        """Normalizing already normalized output must not alter it."""
        engine = IndicITNEngine(lang)
        first_pass = engine.normalize(normalized_text)
        assert first_pass == normalized_text
        second_pass = engine.normalize(first_pass)
        assert second_pass == normalized_text
