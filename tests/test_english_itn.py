"""Unit and integration tests for English ITN pipeline."""

import pytest
from indic_itn import (
    EnglishEntityDetector,
    EnglishITN,
    EnglishTokenizer,
    IndicITN,
    auto_normalize_text,
    detect_language,
    get_language,
    get_supported_languages,
    list_registered_languages,
    load_english_resource,
    load_resource,
)
from indic_itn.base import Entity
from indic_itn.core.span import Span
from indic_itn.entities.time import TimeEntityHandler
from indic_itn.languages.english.normalizer import EnglishLanguage
from indic_itn.parsers.time import TimeParser


class TestEnglishRegistryAndInit:
    """Tests for registry registration and language initialization."""

    def test_english_registered(self) -> None:
        """Test that en is in registered languages list and resolves to EnglishLanguage."""
        registered = list_registered_languages()
        assert "en" in registered
        plugin = get_language("en")
        assert isinstance(plugin, EnglishLanguage)
        assert plugin.lang_code == "en"

    def test_english_in_supported_languages(self) -> None:
        """Test that en is in supported languages list."""
        supported = get_supported_languages()
        assert "en" in supported
        assert IndicITN.get_supported_languages() == supported

    def test_indic_itn_init_en(self) -> None:
        """Test initializing IndicITN with lang=en."""
        itn = IndicITN(lang="en")
        assert itn.lang == "en"
        tokenizer = EnglishTokenizer()
        detector = EnglishEntityDetector()
        custom = IndicITN(lang="en", tokenizer=tokenizer, detector=detector)
        assert custom.tokenizer is tokenizer
        assert custom.detector is detector

    def test_english_itn_init(self) -> None:
        """Test initializing EnglishITN orchestrator."""
        itn = EnglishITN()
        assert itn.lang == "en"
        tokenizer = EnglishTokenizer()
        detector = EnglishEntityDetector()
        custom = EnglishITN(tokenizer=tokenizer, detector=detector)
        assert custom.tokenizer is tokenizer
        assert custom.detector is detector

    def test_english_detector_and_tokenizer_direct(self) -> None:
        """Test direct instantiation and usage of EnglishTokenizer and EnglishEntityDetector."""
        tokenizer = EnglishTokenizer()
        detector = EnglishEntityDetector()
        tokens = tokenizer.tokenize("twenty five percent")
        entities = detector.detect(tokens)
        assert len(entities) == 1
        assert entities[0].entity_type == "percentage"


class TestEnglishResources:
    """Tests for English resource loading and missing resource handling."""

    def test_load_numbers_resource(self) -> None:
        """Test loading numbers resource for English."""
        data = load_english_resource("numbers")
        assert "digits" in data
        assert "numbers" in data
        assert "tens" in data
        assert "multipliers" in data
        assert data["digits"]["zero"] == 0
        assert data["digits"]["five"] == 5
        assert data["numbers"]["twenty"] == 20
        assert data["tens"]["twenty"] == 20
        assert data["multipliers"]["million"] == 1000000

    def test_load_ordinals_resource(self) -> None:
        """Test loading ordinals resource for English."""
        data = load_english_resource("ordinals")
        assert "ordinals" in data
        assert data["ordinals"]["first"] == 1
        assert data["ordinals"]["second"] == 2
        assert data["ordinals"]["twenty first"] == 21

    def test_load_temporal_resource(self) -> None:
        """Test loading temporal resource for English."""
        data = load_english_resource("temporal")
        assert "weekdays" in data
        assert "months" in data
        assert data["months"]["july"] == 7
        assert data["weekdays"]["monday"] == 1

    def test_load_keywords_resource(self) -> None:
        """Test loading keywords resource for English."""
        data = load_english_resource("keywords")
        assert "currency" in data
        assert "time" in data
        assert "percentage" in data
        assert "dollar_words" in data["currency"]

    def test_missing_resource_raises_error(self) -> None:
        """Test that non-existent English resources raise FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            load_english_resource("non_existent_file")
        with pytest.raises(FileNotFoundError):
            load_resource("en", "invalid_resource_name")


class TestEnglishCardinalNumbers:
    """Tests for cardinal numbers, scales, and optional and."""

    @pytest.fixture
    def itn(self) -> IndicITN:
        """Fixture providing IndicITN instance with lang=en."""
        return IndicITN(lang="en")

    def test_single_digits(self, itn: IndicITN) -> None:
        """Test single digit English numbers."""
        assert itn.normalize("zero") == "0"
        assert itn.normalize("five") == "5"
        assert itn.normalize("nine") == "9"

    def test_two_digit_numbers(self, itn: IndicITN) -> None:
        """Test two-digit compound English numbers."""
        assert itn.normalize("twenty five") == "25"
        assert itn.normalize("forty two") == "42"
        assert itn.normalize("ninety nine") == "99"

    def test_hyphenated_numbers(self, itn: IndicITN) -> None:
        """Test hyphenated numbers such as twenty-five."""
        assert itn.normalize("twenty-five") == "25"
        assert itn.normalize("forty-two") == "42"
        assert itn.normalize("ninety-nine") == "99"

    def test_hundreds_with_optional_and(self, itn: IndicITN) -> None:
        """Test hundreds compositions with optional and."""
        assert itn.normalize("one hundred and twenty five") == "125"
        assert itn.normalize("one hundred twenty five") == "125"
        assert itn.normalize("three hundred and five") == "305"

    def test_thousands_and_large_scales(self, itn: IndicITN) -> None:
        """Test thousands, millions, billions, lakhs, and crores."""
        assert itn.normalize("one thousand two hundred") == "1200"
        assert itn.normalize("two million") == "2000000"
        assert itn.normalize("one billion") == "1000000000"
        assert itn.normalize("five lakh") == "500000"
        assert itn.normalize("two crore") == "20000000"

    def test_numbers_in_sentence(self, itn: IndicITN) -> None:
        """Test cardinal numbers embedded in sentences."""
        res = itn.normalize("I bought twenty five books and three pens.")
        assert res == "I bought 25 books and 3 pens."


class TestEnglishDigitSequences:
    """Tests for digit sequences such as phone numbers, OTPs, and digit sequences."""

    @pytest.fixture
    def itn(self) -> IndicITN:
        """Fixture providing IndicITN instance with lang=en."""
        return IndicITN(lang="en")

    def test_digit_by_digit(self, itn: IndicITN) -> None:
        """Test digit-by-digit spoken numbers."""
        assert itn.normalize("nine eight seven six") == "9876"

    def test_phone_number_sequence(self, itn: IndicITN) -> None:
        """Test spoken phone number phrase."""
        assert itn.normalize("my number is nine eight seven six") == "my number is 9876"

    def test_ten_digit_phone(self, itn: IndicITN) -> None:
        """Test ten digit spoken phone number."""
        res = itn.normalize(
            "call me on nine eight seven six five four three two one zero"
        )
        assert res == "call me on 9876543210"

    def test_otp_sequence(self, itn: IndicITN) -> None:
        """Test spoken OTP sequence."""
        res = itn.normalize("your otp is four three two one")
        assert res == "your otp is 4321"


class TestEnglishOrdinals:
    """Tests for English ordinals and suffix rules."""

    @pytest.fixture
    def itn(self) -> IndicITN:
        """Fixture providing IndicITN instance with lang=en."""
        return IndicITN(lang="en")

    def test_single_ordinals(self, itn: IndicITN) -> None:
        """Test primary ordinal numbers."""
        assert itn.normalize("first") == "1st"
        assert itn.normalize("second") == "2nd"
        assert itn.normalize("third") == "3rd"
        assert itn.normalize("fourth") == "4th"
        assert itn.normalize("fifth") == "5th"

    def test_teen_ordinals_exceptions(self, itn: IndicITN) -> None:
        """Test teen ordinal exceptions (11th, 12th, 13th)."""
        assert itn.normalize("eleventh") == "11th"
        assert itn.normalize("twelfth") == "12th"
        assert itn.normalize("thirteenth") == "13th"

    def test_compound_ordinals(self, itn: IndicITN) -> None:
        """Test compound ordinals ending in 1st, 2nd, 3rd."""
        assert itn.normalize("twenty first") == "21st"
        assert itn.normalize("thirty first") == "31st"
        assert itn.normalize("twenty-first") == "21st"


class TestEnglishTemporal:
    """Tests for English temporal expressions (dates, times, AM/PM)."""

    @pytest.fixture
    def itn(self) -> IndicITN:
        """Fixture providing IndicITN instance with lang=en."""
        return IndicITN(lang="en")

    def test_spoken_date(self, itn: IndicITN) -> None:
        """Test spoken month-day-year date expressions."""
        assert itn.normalize("July fifth, twenty twenty four") == "July 5th, 2024"
        assert (
            itn.normalize("August twenty first, twenty twenty three")
            == "August 21st, 2023"
        )

    def test_time_with_am_pm(self, itn: IndicITN) -> None:
        """Test spoken time with AM/PM."""
        assert itn.normalize("five thirty PM") == "5:30 pm"
        assert itn.normalize("ten fifteen AM") == "10:15 am"

    def test_unambiguous_preservation(self, itn: IndicITN) -> None:
        """Test that non-date temporal mentions are preserved without guessing."""
        assert itn.normalize("meet me in July") == "meet me in July"
        assert itn.normalize("on Monday morning") == "on Monday morning"


class TestEnglishTimeRegression:
    """Comprehensive regression suite for English time normalization and colon preservation."""

    @pytest.fixture
    def itn(self) -> IndicITN:
        """Fixture providing IndicITN instance with lang=en."""
        return IndicITN(lang="en")

    @pytest.fixture
    def en_itn(self) -> EnglishITN:
        """Fixture providing EnglishITN orchestrator."""
        return EnglishITN()

    def test_reported_actual_vs_expected_range(
        self, itn: IndicITN, en_itn: EnglishITN
    ) -> None:
        """Verify the reported actual-vs-expected bug: '830 AM to 930 PM' -> '8:30 AM to 9:30 PM'."""
        text = "830 AM to 930 PM"
        expected = "8:30 AM to 9:30 PM"
        assert itn.normalize(text) == expected
        assert en_itn.normalize(text) == expected
        assert auto_normalize_text(text) == expected

    def test_required_behavior_table(self, itn: IndicITN) -> None:
        """Verify all exact test cases from the required behavior specification table."""
        cases = [
            ("830 AM", "8:30 AM"),
            ("930 PM", "9:30 PM"),
            ("8:30 AM", "8:30 AM"),
            ("9:30 PM", "9:30 PM"),
            ("10:10 AM", "10:10 AM"),
            ("12:45 PM", "12:45 PM"),
            ("8:00 AM", "8:00 AM"),
            ("12:00 PM", "12:00 PM"),
            ("830 AM to 930 PM", "8:30 AM to 9:30 PM"),
            ("The meeting is at 8:30 AM.", "The meeting is at 8:30 AM."),
        ]
        for inp, expected in cases:
            assert itn.normalize(inp) == expected, f"Failed on input: {inp}"

    def test_single_and_double_digit_hours(self, itn: IndicITN) -> None:
        """Verify single-digit (1-9) and double-digit (10-12) hours in compact and colon forms."""
        # Single-digit hours
        assert itn.normalize("130 AM") == "1:30 AM"
        assert itn.normalize("745 PM") == "7:45 PM"
        assert itn.normalize("830 AM") == "8:30 AM"
        assert itn.normalize("930 PM") == "9:30 PM"
        assert itn.normalize("8:30 AM") == "8:30 AM"
        assert itn.normalize("9:30 PM") == "9:30 PM"

        # Double-digit hours
        assert itn.normalize("1010 AM") == "10:10 AM"
        assert itn.normalize("1115 AM") == "11:15 AM"
        assert itn.normalize("1245 PM") == "12:45 PM"
        assert itn.normalize("10:10 AM") == "10:10 AM"
        assert itn.normalize("11:15 AM") == "11:15 AM"
        assert itn.normalize("12:45 PM") == "12:45 PM"

    def test_minute_values_boundaries(self, itn: IndicITN) -> None:
        """Verify minute values: 00, 05, 10, 30, and 59 in compact and colon formats."""
        # 00
        assert itn.normalize("8:00 AM") == "8:00 AM"
        assert itn.normalize("800 AM") == "8:00 AM"
        assert itn.normalize("1200 PM") == "12:00 PM"
        assert itn.normalize("12:00 PM") == "12:00 PM"

        # 05 (leading zero minute)
        assert itn.normalize("8:05 AM") == "8:05 AM"
        assert itn.normalize("805 AM") == "8:05 AM"
        assert itn.normalize("1205 PM") == "12:05 PM"

        # 10
        assert itn.normalize("10:10 AM") == "10:10 AM"
        assert itn.normalize("1010 AM") == "10:10 AM"

        # 30
        assert itn.normalize("8:30 AM") == "8:30 AM"
        assert itn.normalize("830 AM") == "8:30 AM"

        # 59
        assert itn.normalize("8:59 AM") == "8:59 AM"
        assert itn.normalize("859 AM") == "8:59 AM"
        assert itn.normalize("1159 PM") == "11:59 PM"

    def test_am_pm_capitalization_and_formatting_conventions(
        self, itn: IndicITN
    ) -> None:
        """Verify AM/PM capitalization preservation and existing spoken conventions."""
        # Uppercase markers preserved
        assert itn.normalize("830 AM") == "8:30 AM"
        assert itn.normalize("930 PM") == "9:30 PM"
        assert itn.normalize("8:30 AM") == "8:30 AM"
        assert itn.normalize("9:30 PM") == "9:30 PM"

        # Lowercase markers preserved
        assert itn.normalize("830 am") == "8:30 am"
        assert itn.normalize("930 pm") == "9:30 pm"
        assert itn.normalize("8:30 am") == "8:30 am"
        assert itn.normalize("9:30 pm") == "9:30 pm"

        # Existing spoken convention (lowercase am/pm)
        assert itn.normalize("five thirty PM") == "5:30 pm"
        assert itn.normalize("ten fifteen AM") == "10:15 am"

    def test_time_ranges_and_connectors(self, itn: IndicITN) -> None:
        """Verify time ranges with 'to', hyphen '-', 'from ... to', and 'between ... and'."""
        assert itn.normalize("830 AM to 930 PM") == "8:30 AM to 9:30 PM"
        assert itn.normalize("8:30 AM to 9:30 PM") == "8:30 AM to 9:30 PM"
        assert itn.normalize("8:30 AM - 9:30 PM") == "8:30 AM - 9:30 PM"
        assert itn.normalize("830 AM - 930 PM") == "8:30 AM - 9:30 PM"
        assert itn.normalize("from 8:30 AM to 9:30 PM") == "from 8:30 AM to 9:30 PM"
        assert (
            itn.normalize("between 830 AM and 930 PM") == "between 8:30 AM and 9:30 PM"
        )

    def test_times_embedded_in_prose(self, itn: IndicITN) -> None:
        """Verify compact and colon times embedded in prose sentences."""
        assert (
            itn.normalize("The meeting is at 8:30 AM.") == "The meeting is at 8:30 AM."
        )
        assert (
            itn.normalize("The meeting is at 830 AM.") == "The meeting is at 8:30 AM."
        )
        assert (
            itn.normalize("Office hours are 830 AM to 930 PM daily.")
            == "Office hours are 8:30 AM to 9:30 PM daily."
        )
        assert (
            itn.normalize("Please arrive by 800 AM tomorrow morning.")
            == "Please arrive by 8:00 AM tomorrow morning."
        )

    def test_non_time_numeric_strings_safeguard(self, itn: IndicITN) -> None:
        """Verify non-time numeric strings are not converted to time expressions."""
        # Unrelated 3-digit and 4-digit numbers without time evidence
        assert itn.normalize("order 830") == "order 830"
        assert itn.normalize("year 1999") == "year 1999"
        assert itn.normalize("in 2024") == "in 2024"
        assert itn.normalize("830 books were sold") == "830 books were sold"
        assert itn.normalize("postal code 560034") == "postal code 560034"
        assert itn.normalize("call 9876543210") == "call 9876543210"
        assert itn.normalize("value is 10.10") == "value is 10.10"

        # Invalid hour / minute sequences accompanied by AM/PM
        assert itn.normalize("875 AM") == "875 AM"
        assert itn.normalize("1999 AM") == "1999 AM"
        assert itn.normalize("2500 PM") == "2500 PM"

    def test_time_normalization_idempotency(self, itn: IndicITN) -> None:
        """Verify that repeated normalization is strictly idempotent."""
        samples = [
            "830 AM",
            "930 PM",
            "8:30 AM",
            "9:30 PM",
            "10:10 AM",
            "12:45 PM",
            "8:00 AM",
            "12:00 PM",
            "830 AM to 930 PM",
            "8:30 AM to 9:30 PM",
            "8:30 AM - 9:30 PM",
            "830 AM - 930 PM",
            "The meeting is at 8:30 AM.",
            "The meeting is at 830 AM.",
            "805 AM",
            "859 AM",
        ]
        for s in samples:
            pass1 = itn.normalize(s)
            pass2 = itn.normalize(pass1)
            assert pass1 == pass2, f"Idempotency violated for: {s}"

    def test_lower_level_time_handlers(self) -> None:
        """Verify TimeEntityHandler and TimeParser directly on compact and colon time spans."""
        lang = get_language("en")
        handler = TimeEntityHandler()
        parser = TimeParser(lang="en")

        # Compact form
        span_compact = Span(
            start_idx=0, end_idx=6, original_text="830 AM", entity_type="time"
        )
        assert handler.parse(span_compact, lang) == "8:30 AM"

        entity_compact = Entity("830 AM", "time", 0, 6)
        assert parser.parse(entity_compact) == "8:30 AM"

        # Colon form
        span_colon = Span(
            start_idx=0, end_idx=7, original_text="8:30 AM", entity_type="time"
        )
        assert handler.parse(span_colon, lang) == "8:30 AM"

        entity_colon = Entity("8:30 AM", "time", 0, 7)
        assert parser.parse(entity_colon) == "8:30 AM"


class TestEnglishCurrency:
    """Tests for English currency expressions."""

    @pytest.fixture
    def itn(self) -> IndicITN:
        """Fixture providing IndicITN instance with lang=en."""
        return IndicITN(lang="en")

    def test_dollars(self, itn: IndicITN) -> None:
        """Test dollar amounts."""
        assert itn.normalize("twenty five dollars") == "$25"
        assert itn.normalize("one hundred dollars") == "$100"

    def test_rupees(self, itn: IndicITN) -> None:
        """Test rupee amounts."""
        assert itn.normalize("twenty five rupees") == "₹25"
        assert itn.normalize("five hundred rupees") == "₹500"

    def test_pounds_and_euros(self, itn: IndicITN) -> None:
        """Test pound and euro amounts."""
        assert itn.normalize("fifty pounds") == "£50"
        assert itn.normalize("twenty euros") == "€20"

    def test_dollars_and_cents(self, itn: IndicITN) -> None:
        """Test dollars and cents combined amounts."""
        assert itn.normalize("twenty five dollars and fifty cents") == "$25.50"


class TestEnglishPercentagesDecimalsFractions:
    """Tests for percentages, decimals, and fractions."""

    @pytest.fixture
    def itn(self) -> IndicITN:
        """Fixture providing IndicITN instance with lang=en."""
        return IndicITN(lang="en")

    def test_percentages(self, itn: IndicITN) -> None:
        """Test percentage normalization."""
        assert itn.normalize("twenty five percent") == "25%"
        assert itn.normalize("one hundred percent") == "100%"

    def test_decimals(self, itn: IndicITN) -> None:
        """Test decimal normalization."""
        assert itn.normalize("three point five") == "3.5"
        assert itn.normalize("one hundred point two five") == "100.25"

    def test_fractions(self, itn: IndicITN) -> None:
        """Test fraction normalization."""
        assert itn.normalize("one half") == "1/2"
        assert itn.normalize("one quarter") == "1/4"
        assert itn.normalize("three quarters") == "3/4"


class TestEnglishRobustnessAndZeroContextDeletion:
    """Tests for preserving non-number prose, punctuation, offsets, and edge cases."""

    @pytest.fixture
    def itn(self) -> IndicITN:
        """Fixture providing IndicITN instance with lang=en."""
        return IndicITN(lang="en")

    def test_pure_prose_unaltered(self, itn: IndicITN) -> None:
        """Test that ordinary prose without numbers remains unaltered."""
        text = "apples and oranges are tasty fruits."
        assert itn.normalize(text) == text

    def test_words_with_number_lookalikes(self, itn: IndicITN) -> None:
        """Test words like point or ordinals in normal prose."""
        assert itn.normalize("that is a good point") == "that is a good point"
        assert itn.normalize("first of all welcome") == "1st of all welcome"

    def test_surrounding_punctuation_preservation(self, itn: IndicITN) -> None:
        """Test that surrounding punctuation is fully preserved (zero context deletion)."""
        text = "Meeting on July fifth, twenty twenty four at five thirty PM with twenty five dollars."
        expected = "Meeting on July 5th, 2024 at 5:30 pm with $25."
        assert itn.normalize(text) == expected

    def test_unicode_punctuation_and_quotes(self, itn: IndicITN) -> None:
        """Test preserving Unicode quotes and punctuation."""
        assert itn.normalize("“hello five”") == "“hello 5”"
        assert itn.normalize("(twenty five)") == "(25)"

    def test_empty_and_whitespace(self, itn: IndicITN) -> None:
        """Test handling of empty or whitespace input."""
        assert itn.normalize("") == ""
        assert itn.normalize("   ") == ""
        assert itn.normalize("\t\n") == ""


class TestEnglishLanguageDetectionAndCodeMixing:
    """Tests for auto-detection and cross-language compatibility."""

    def test_auto_normalize_text_english(self) -> None:
        """Test auto_normalize_text with English input."""
        assert auto_normalize_text("twenty five dollars") == "$25"
        assert auto_normalize_text("July fifth, twenty twenty four") == "July 5th, 2024"
        assert auto_normalize_text("one hundred and twenty five") == "125"

    def test_detect_language_english(self) -> None:
        """Test detecting language for Latin English input."""
        assert detect_language("hello world twenty five", default_lang="en") == "en"
        assert detect_language("twenty five dollars", default_lang="auto") == "en"

    def test_detect_language_preserves_indic_default(self) -> None:
        """Test that detect_language with default_lang=hi preserves hi fallback for Latin."""
        assert detect_language("hello world", default_lang="hi") == "hi"

    def test_code_mixed_indic_with_english(self) -> None:
        """Test code-mixed Indic text with English numbers."""
        hi_itn = IndicITN(lang="hi")
        assert hi_itn.normalize("मेरा रोल नंबर forty two है") == "मेरा रोल नंबर 42 है"

        te_itn = IndicITN(lang="te")
        res_te = te_itn.normalize("నా నంబర్ nine eight seven six ఐదు")
        assert "9876" in res_te
