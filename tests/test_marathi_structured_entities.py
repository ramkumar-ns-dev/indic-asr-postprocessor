"""Comprehensive unit and integration test suite for Marathi (mr) ITN structured entities (Stage 2).

Categories covered:
1. Dates, months, and years (Day-Month-Year, partial dates, month variants, weekdays, numeric dates).
2. Clock times (hours with minutes, वाजता hour markers, modifiers, am/pm, clock time vs duration distinction).
3. Durations (hours, minutes, seconds, days, weeks, months, years, fractional durations like दीड तास -> 1:30 तास).
4. Currency and monetary amounts (rupees, paise, fractional scales, numeric digits, ₹ formatting).
5. Percentages (spoken, fractional, decimal, टक्के indicator, % formatting).
6. Measurement units (km, kg, m, cm, mm, volume, temperature, preservation of non-measurement unit words).
7. Numeric ranges, negative values, and Marathi grammatical context preservation.
8. Standalone parser tests (MarathiCurrencyParser, MarathiDateParser, MarathiPercentageParser, MarathiTimeParser).
9. Cross-language non-regression verification.
"""

import pytest
from indic_itn import HindiITN, KannadaITN, MarathiITN, OdiaITN, TamilITN, TeluguITN
from indic_itn.base import Entity
from indic_itn.parsers import (
    MarathiCurrencyParser,
    MarathiDateParser,
    MarathiPercentageParser,
    MarathiTimeParser,
)


class TestMarathiDatesMonthsYears:
    """Test Marathi date normalization across full, partial, and numeric formats."""

    @pytest.fixture
    def itn(self) -> MarathiITN:
        """Fixture providing MarathiITN normalizer."""
        return MarathiITN()

    def test_full_date_spoken_and_digits(self, itn: MarathiITN) -> None:
        """Verify full date expressions with spoken words and native digits."""
        assert itn.normalize("२५ डिसेंबर २०२५") == "25 डिसेंबर 2025"
        assert itn.normalize("पंचवीस डिसेंबर दोन हजार पंचवीस") == "25 डिसेंबर 2025"
        assert itn.normalize("१५ ऑगस्ट १९४७") == "15 ऑगस्ट 1947"
        assert itn.normalize("पंधरा ऑगस्ट एकोणीसशे सत्तेचाळीस") == "15 ऑगस्ट 1947"
        assert itn.normalize("१ जानेवारी २०२६") == "1 जानेवारी 2026"

    def test_partial_dates_with_date_words(self, itn: MarathiITN) -> None:
        """Verify partial date expressions with date markers like तारीख, दिनांक."""
        assert itn.normalize("पंधरा एप्रिल तारीख") == "15 एप्रिल"
        assert itn.normalize("१५ एप्रिल तारीख") == "15 एप्रिल"
        assert itn.normalize("एप्रिल पंधरा") == "एप्रिल 15"
        assert itn.normalize("दोन ऑक्टोबर") == "2 ऑक्टोबर"

    def test_marathi_month_spelling_variants(self, itn: MarathiITN) -> None:
        """Verify Marathi month variations (e.g. फेब्रुवारी, फेब्रुआरी, डिसेम्बर, आगस्ट, आक्टोबर)."""
        assert itn.normalize("१० फेब्रुवारी २०२४") == "10 फेब्रुवारी 2024"
        assert itn.normalize("१० फेब्रुआरी २०२४") == "10 फेब्रुआरी 2024"
        assert itn.normalize("५ मार्च २०२३") == "5 मार्च 2023"
        assert itn.normalize("२० जून २०२२") == "20 जून 2022"
        assert itn.normalize("२५ डिसेम्बर २०२५") == "25 डिसेम्बर 2025"
        assert itn.normalize("१५ आगस्ट १९४७") == "15 आगस्ट 1947"
        assert itn.normalize("२ आक्टोबर १८६९") == "2 आक्टोबर 1869"

    def test_weekdays(self, itn: MarathiITN) -> None:
        """Verify standalone weekdays are recognized as date entities."""
        assert itn.normalize("सोमवार") == "सोमवार"
        assert itn.normalize("रविवार") == "रविवार"
        assert itn.normalize("आज सोमवार आहे") == "आज सोमवार आहे"

    def test_numeric_date_preservation(self, itn: MarathiITN) -> None:
        """Verify pre-formatted slash or dash dates are preserved."""
        assert itn.normalize("15/08/1947") == "15/08/1947"
        assert itn.normalize("25-12-2025") == "25-12-2025"


class TestMarathiClockTimes:
    """Test Marathi clock time normalization with hour connectors, minutes, and modifiers."""

    @pytest.fixture
    def itn(self) -> MarathiITN:
        """Fixture providing MarathiITN normalizer."""
        return MarathiITN()

    def test_spoken_hour_and_minute(self, itn: MarathiITN) -> None:
        """Verify spoken hour and minute combinations."""
        assert itn.normalize("पाच वाजून तीस मिनिटे") == "5:30"
        assert itn.normalize("पाच वाजून तीस मिनिट") == "5:30"
        assert itn.normalize("पाच वाजून पाच मिनिटे") == "5:05"
        assert itn.normalize("दहा वाजून पंधरा मिनिटे") == "10:15"
        assert itn.normalize("दोन वाजून पंचेचाळीस मिनिटे") == "2:45"

    def test_hour_only_with_vajata_or_vajale(self, itn: MarathiITN) -> None:
        """Verify hour-only clock times with वाजता or वाजले."""
        assert itn.normalize("सात वाजता") == "7:00"
        assert itn.normalize("पाच वाजले") == "5:00"
        assert itn.normalize("दहा वाजता") == "10:00"
        assert itn.normalize("बारा वाजले") == "12:00"

    def test_clock_time_modifiers(self, itn: MarathiITN) -> None:
        """Verify half-hour and quarter-hour clock times."""
        assert itn.normalize("दीड वाजता") == "1:30"
        assert itn.normalize("अडीच वाजता") == "2:30"
        assert itn.normalize("साडे पाच वाजता") == "5:30"
        assert itn.normalize("सव्वा पाच वाजता") == "5:15"
        assert itn.normalize("पावणे सहा वाजता") == "5:45"
        assert itn.normalize("पावणे एक वाजता") == "12:45"

    def test_clock_times_with_period(self, itn: MarathiITN) -> None:
        """Verify clock times with am/pm or Marathi period markers."""
        assert itn.normalize("10:30 am") == "10:30 am"
        assert itn.normalize("5:00 pm") == "5:00 pm"
        assert itn.normalize("सकाळी 5:00") == "सकाळी 5:00"
        assert itn.normalize("संध्याकाळी 7:00") == "संध्याकाळी 7:00"
        assert itn.normalize("दुपारी 12:00") == "दुपारी 12:00"
        assert itn.normalize("रात्री 9:00") == "रात्री 9:00"


class TestMarathiDurations:
    """Test Marathi durations preserving source units and distinguishing from clock times."""

    @pytest.fixture
    def itn(self) -> MarathiITN:
        """Fixture providing MarathiITN normalizer."""
        return MarathiITN()

    def test_fractional_durations(self, itn: MarathiITN) -> None:
        """Verify fractional duration expressions format to H:MM with preserved unit."""
        assert itn.normalize("दीड तास") == "1:30 तास"
        assert itn.normalize("अडीच तास") == "2:30 तास"
        assert itn.normalize("साडे पाच तास") == "5:30 तास"
        assert itn.normalize("सव्वा तास") == "1:15 तास"
        assert itn.normalize("सव्वा दोन तास") == "2:15 तास"
        assert itn.normalize("पावणे चार तास") == "3:45 तास"

    def test_integer_durations(self, itn: MarathiITN) -> None:
        """Verify integer duration units in hours, minutes, seconds, days, weeks, months, years."""
        assert itn.normalize("एक तास") == "1 तास"
        assert itn.normalize("दोन तास") == "2 तास"
        assert itn.normalize("पाच तास") == "5 तास"
        assert itn.normalize("पंधरा मिनिटे") == "15 मिनिटे"
        assert itn.normalize("तीस सेकंद") == "30 सेकंद"
        assert itn.normalize("दोन दिवस") == "2 दिवस"
        assert itn.normalize("तीन आठवडे") == "3 आठवडे"
        assert itn.normalize("सहा महिने") == "6 महिने"
        assert itn.normalize("पाच वर्षे") == "5 वर्षे"

    def test_duration_in_full_sentences(self, itn: MarathiITN) -> None:
        """Verify duration expressions inside sentences preserve context words."""
        assert itn.normalize("चर्चा दीड तास चालली") == "चर्चा 1:30 तास चालली"
        assert itn.normalize("बैठक अडीच तास चालली") == "बैठक 2:30 तास चालली"
        assert itn.normalize("भाषण दोन तास चालले") == "भाषण 2 तास चालले"

    def test_clock_time_vs_duration_separation(self, itn: MarathiITN) -> None:
        """Verify strict separation between clock time, duration, and standalone fractions."""
        # Standalone fraction: Stage 1 behavior preserved
        assert itn.normalize("दीड") == "1.5"
        assert itn.normalize("अडीच") == "2.5"
        assert itn.normalize("साडे पाच") == "5.5"

        # Duration: preserves unit and converts to H:MM unit
        assert itn.normalize("दीड तास") == "1:30 तास"
        assert itn.normalize("अडीच तास") == "2:30 तास"

        # Clock time: formats to HH:MM notation
        assert itn.normalize("दीड वाजता") == "1:30"
        assert itn.normalize("अडीच वाजता") == "2:30"
        assert itn.normalize("साडे पाच वाजता") == "5:30"


class TestMarathiCurrency:
    """Test Marathi currency normalization to canonical ₹ symbol notation."""

    @pytest.fixture
    def itn(self) -> MarathiITN:
        """Fixture providing MarathiITN normalizer."""
        return MarathiITN()

    def test_rupees_and_paise(self, itn: MarathiITN) -> None:
        """Verify spoken rupees, paise, and compound monetary amounts."""
        assert itn.normalize("पाचशे रुपये") == "₹500"
        assert itn.normalize("दोनशे रुपये") == "₹200"
        assert itn.normalize("पन्नास रुपये वीस पैसे") == "₹50.20"
        assert itn.normalize("एकशे रुपये पन्नास पैसे") == "₹100.50"
        assert itn.normalize("पाच लाख साठ हजार रुपये") == "₹560000"

    def test_currency_with_fractional_scales(self, itn: MarathiITN) -> None:
        """Verify currency with fractional scale modifiers."""
        assert itn.normalize("दीडशे रुपये") == "₹150"
        assert itn.normalize("अडीच हजार रुपये") == "₹2500"
        assert itn.normalize("साडे पाचशे रुपये") == "₹550"
        assert itn.normalize("दीड लाख रुपये") == "₹150000"
        assert itn.normalize("साडे चार कोटी रुपये") == "₹45000000"

    def test_digits_and_existing_currency(self, itn: MarathiITN) -> None:
        """Verify currency with native digits and already-normalized inputs."""
        assert itn.normalize("५०० रुपये") == "₹500"
        assert itn.normalize("500 rupees") == "₹500"
        assert itn.normalize("₹1000") == "₹1000"
        assert itn.normalize("₹१०००") == "₹1000"
        assert itn.normalize("₹50.20") == "₹50.20"

    def test_currency_in_sentence(self, itn: MarathiITN) -> None:
        """Verify currency expressions inside sentences."""
        assert itn.normalize("मी दोनशे रुपये दिले") == "मी ₹200 दिले"
        assert itn.normalize("दीडशे रुपये खर्च झाले") == "₹150 खर्च झाले"


class TestMarathiPercentages:
    """Test Marathi percentage normalization to % symbol notation."""

    @pytest.fixture
    def itn(self) -> MarathiITN:
        """Fixture providing MarathiITN normalizer."""
        return MarathiITN()

    def test_spoken_percentages(self, itn: MarathiITN) -> None:
        """Verify integer spoken percentages with टक्के."""
        assert itn.normalize("पंचवीस टक्के") == "25%"
        assert itn.normalize("शंभर टक्के") == "100%"
        assert itn.normalize("पन्नास टक्के") == "50%"
        assert itn.normalize("दहा टक्के") == "10%"
        assert itn.normalize("वीस टक्के") == "20%"
        assert itn.normalize("पंच्याहत्तर टक्के") == "75%"

    def test_fractional_and_decimal_percentages(self, itn: MarathiITN) -> None:
        """Verify fractional and decimal percentages."""
        assert itn.normalize("दीड टक्के") == "1.5%"
        assert itn.normalize("अडीच टक्के") == "2.5%"
        assert itn.normalize("साडे पाच टक्के") == "5.5%"
        assert itn.normalize("साडे सात टक्के") == "7.5%"
        assert itn.normalize("नऊ दशांश पाच टक्के") == "9.5%"
        assert itn.normalize("तीन दशांश एक चार टक्के") == "3.14%"

    def test_existing_percentages(self, itn: MarathiITN) -> None:
        """Verify already-formatted percentage preservation."""
        assert itn.normalize("25%") == "25%"
        assert itn.normalize("100%") == "100%"
        assert itn.normalize("1.5%") == "1.5%"
        assert itn.normalize("50 percent") == "50%"
        assert itn.normalize("मी २.५% व्याज दिले") == "मी 2.5% व्याज दिले"


class TestMarathiMeasurementUnits:
    """Test Marathi measurement units normalization and canonical abbreviation."""

    @pytest.fixture
    def itn(self) -> MarathiITN:
        """Fixture providing MarathiITN normalizer."""
        return MarathiITN()

    def test_distance_units(self, itn: MarathiITN) -> None:
        """Verify distance units normalize to km, m, cm, mm."""
        assert itn.normalize("पाच किलोमीटर") == "5 km"
        assert itn.normalize("१ किलोमीटर") == "1 km"
        assert itn.normalize("दोन किलोमीटर") == "2 km"
        assert itn.normalize("दीड किलोमीटर") == "1.5 km"
        assert itn.normalize("5 km") == "5 km"
        assert itn.normalize("दहा मीटर") == "10 m"
        assert itn.normalize("वीस सेंटीमीटर") == "20 cm"
        assert itn.normalize("१० मिलीमीटर") == "10 mm"

    def test_mass_and_volume_units(self, itn: MarathiITN) -> None:
        """Verify mass and volume units."""
        assert itn.normalize("पाच किलोग्राम") == "5 kg"
        assert itn.normalize("१० केजी") == "10 kg"
        assert itn.normalize("दहा लिटर") == "10 लिटर"

    def test_temperature_units(self, itn: MarathiITN) -> None:
        """Verify temperature units and negative values."""
        assert itn.normalize("मायनस ५ डिग्री") == "मायनस 5 डिग्री"
        assert itn.normalize("मायनस पाच डिग्री") == "मायनस 5 डिग्री"
        assert itn.normalize("मायनस १० डिग्री") == "मायनस 10 डिग्री"

    def test_non_measurement_contexts(self, itn: MarathiITN) -> None:
        """Verify unit words without numbers are preserved as ordinary words."""
        assert itn.normalize("किलोमीटर पळणे") == "किलोमीटर पळणे"


class TestMarathiRangesAndNegatives:
    """Test numeric ranges, negative numbers, and grammatical context handling."""

    @pytest.fixture
    def itn(self) -> MarathiITN:
        """Fixture providing MarathiITN normalizer."""
        return MarathiITN()

    def test_numeric_ranges(self, itn: MarathiITN) -> None:
        """Verify numeric ranges with 'ते'."""
        assert itn.normalize("पाच ते दहा") == "5 ते 10"
        assert itn.normalize("पाचते दहा") == "5 ते 10"
        assert itn.normalize("५ ते १०") == "5 ते 10"
        assert itn.normalize("५ते १०") == "5 ते 10"
        assert itn.normalize("पृष्ठ पाच ते दहा वाचा") == "पृष्ठ 5 ते 10 वाचा"

    def test_negative_numbers(self, itn: MarathiITN) -> None:
        """Verify negative values with मायनस."""
        assert itn.normalize("मायनस पाच") == "मायनस 5"
        assert itn.normalize("मायनस १०") == "मायनस 10"

    def test_ordinary_words_preserved(self, itn: MarathiITN) -> None:
        """Verify ordinary non-number words are never corrupted."""
        assert itn.normalize("ते लोक आले") == "ते लोक आले"
        assert itn.normalize("घर दार देश") == "घर दार देश"


class TestMarathiStandaloneParsers:
    """Verify standalone Marathi parsers directly with Entity inputs."""

    def test_marathi_currency_parser(self) -> None:
        """Test MarathiCurrencyParser directly."""
        parser = MarathiCurrencyParser()
        assert parser.entity_type == "currency"
        e1 = Entity("पाचशे रुपये", "currency", 0, 11)
        assert parser.parse(e1) == "₹500"
        e2 = Entity("पन्नास रुपये वीस पैसे", "currency", 0, 22)
        assert parser.parse(e2) == "₹50.20"

    def test_marathi_date_parser(self) -> None:
        """Test MarathiDateParser directly."""
        parser = MarathiDateParser()
        assert parser.entity_type == "date"
        e1 = Entity("२५ डिसेंबर २०२५", "date", 0, 15)
        assert parser.parse(e1) == "25 डिसेंबर 2025"
        e2 = Entity("पंधरा एप्रिल तारीख", "date", 0, 19)
        assert parser.parse(e2) == "15 एप्रिल"

    def test_marathi_percentage_parser(self) -> None:
        """Test MarathiPercentageParser directly."""
        parser = MarathiPercentageParser()
        assert parser.entity_type == "percentage"
        e1 = Entity("पंचवीस टक्के", "percentage", 0, 12)
        assert parser.parse(e1) == "25%"
        e2 = Entity("दहा टक्के", "percentage", 0, 9)
        assert parser.parse(e2) == "10%"

    def test_marathi_time_parser(self) -> None:
        """Test MarathiTimeParser directly."""
        parser = MarathiTimeParser()
        assert parser.entity_type == "time"
        e1 = Entity("पाच वाजून तीस मिनिटे", "time", 0, 21)
        assert parser.parse(e1) == "5:30"
        e2 = Entity("सात वाजता", "time", 0, 9)
        assert parser.parse(e2) == "7:00"


class TestMarathiPipelineFullSentencesAndMultiEntity:
    """Verify mixed and complex real-time full sentence inputs in Marathi."""

    @pytest.fixture
    def itn(self) -> MarathiITN:
        """Fixture providing MarathiITN normalizer."""
        return MarathiITN()

    def test_multiple_structured_entities_in_sentence(self, itn: MarathiITN) -> None:
        """Test sentence containing date, time, currency, and percentage."""
        text = (
            "माझा जन्म २५ डिसेंबर २०२५ रोजी झाला आणि मी पाचशे रुपये देऊन पंचवीस टक्के सूट मिळवली"
        )
        expected = "माझा जन्म 25 डिसेंबर 2025 रोजी झाला आणि मी ₹500 देऊन 25% सूट मिळवली"
        assert itn.normalize(text) == expected

    def test_cross_language_zero_regression(self) -> None:
        """Verify English, Hindi, Tamil, Telugu, Kannada, and Odia pass without deviation."""
        hi_itn = HindiITN()
        assert hi_itn.normalize("पाँच लाख साठ हजार रुपये") == "₹560000"
        assert hi_itn.normalize("डेढ़ घंटे") == "1:30 घंटे"
        assert hi_itn.normalize("पच्चीस प्रतिशत") == "25%"

        or_itn = OdiaITN()
        assert or_itn.normalize("ପାଞ୍ଚ ଶହ ଟଙ୍କା") == "₹500"
        assert or_itn.normalize("ଦେଢ଼ ଘଣ୍ଟା") == "1:30 ଘଣ୍ଟା"
        assert or_itn.normalize("ପଚିଶ ପ୍ରତିଶତ") == "25%"

        te_itn = TeluguITN()
        assert te_itn.normalize("రెండు వందల రూపాయలు") == "₹200"
        assert te_itn.normalize("ఇరవై ఐదు శాతం") == "25%"

        kn_itn = KannadaITN()
        assert kn_itn.normalize("1 kilometer") == "1 km"
        assert kn_itn.normalize("5 ಕಿಲೋಗ್ರಾಮ್") == "5 kg"

        ta_itn = TamilITN()
        assert ta_itn.normalize("10:30 am") == "10:30 am"
