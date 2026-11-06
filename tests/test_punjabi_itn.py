"""Comprehensive integration and regression tests for Punjabi ITN."""

import pytest
from indic_itn import (
    IndicITN,
    PunjabiEntityDetector,
    PunjabiITN,
    PunjabiTokenizer,
    auto_normalize_text,
    detect_language,
    get_language,
    get_supported_languages,
    list_registered_languages,
    load_punjabi_resource,
    normalize_text,
)
from indic_itn.languages.punjabi.normalizer import PunjabiLanguage


class TestPunjabiRegistryAndInit:
    """Tests for registry registration and language initialization."""

    def test_punjabi_registered(self) -> None:
        """Test that 'pa' is in registered languages list and resolves to PunjabiLanguage."""
        registered = list_registered_languages()
        assert "pa" in registered
        plugin = get_language("pa")
        assert isinstance(plugin, PunjabiLanguage)
        assert plugin.lang_code == "pa"

    def test_punjabi_in_supported_languages(self) -> None:
        """Test that 'pa' is in supported languages list."""
        supported = get_supported_languages()
        assert "pa" in supported
        assert IndicITN.get_supported_languages() == supported

    def test_indic_itn_init_pa(self) -> None:
        """Test initializing IndicITN with lang=pa."""
        itn = IndicITN(lang="pa")
        assert itn.lang == "pa"
        tokenizer = PunjabiTokenizer()
        detector = PunjabiEntityDetector()
        custom = IndicITN(lang="pa", tokenizer=tokenizer, detector=detector)
        assert custom.tokenizer is tokenizer
        assert custom.detector is detector

    def test_load_punjabi_resource(self) -> None:
        """Test loader utility for Punjabi resources."""
        res = load_punjabi_resource("numbers")
        assert "digits" in res
        assert "numbers" in res
        assert "multipliers" in res


@pytest.fixture(scope="module")
def itn() -> PunjabiITN:
    """Fixture providing a PunjabiITN normalizer."""
    return PunjabiITN()


class TestPunjabiNormalization:
    """Test Punjabi normalization across all major ITN categories."""

    # Category A: Native Numbers
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ਮੇਰੇ ਕੋਲ ਇੱਕ ਕਿਤਾਬ ਹੈ", "ਮੇਰੇ ਕੋਲ 1 ਕਿਤਾਬ ਹੈ"),
            ("ਦਸ ਲੋਕ", "10 ਲੋਕ"),
            ("ਸੰਤਾਲੀ", "47"),
            ("ਇੱਕ ਸੌ ਪੰਦਰਾਂ", "115"),
            ("ਦੋ ਹਜ਼ਾਰ ਚੌਵੀ", "2024"),
            ("ਪੰਜ ਲੱਖ", "500000"),
            ("ਇੱਕ ਕਰੋੜ", "10000000"),
            ("ਸੱਤਰ ਲੋਕ", "70 ਲੋਕ"),
            ("ਨੜਿੰਨਵੇਂ", "99"),
        ],
    )
    def test_native_numbers(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization of native Gurmukhi number expressions."""
        assert itn.normalize(input_text) == expected

    # Category B: Fractions and Decimals
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ਡੇਢ ਕਿਲੋ", "1.5 kg"),
            ("ਢਾਈ ਹਜ਼ਾਰ", "2500"),
            ("ਸਾਢੇ ਤਿੰਨ", "3.5"),
            ("ਸਵਾ ਦੋ", "2.25"),
            ("ਪੌਣੇ ਤਿੰਨ", "2.75"),
            ("ਦੋ ਦਸ਼ਮਲਵ ਪੰਜ", "2.5"),
            ("ਤਿੰਨ ਪੁਆਇੰਟ ਪੰਜ", "3.5"),
            ("ਡੇਢ ਸੌ", "150"),
            ("ਸਾਢੇ ਪੰਜ ਸੌ", "550"),
            ("ਢਾਈ ਲੱਖ", "250000"),
        ],
    )
    def test_fractions_and_decimals(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization of Punjabi fractions, halves, and decimals."""
        assert itn.normalize(input_text) == expected

    # Category C: Measurements
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("੫ ਕਿਲੋਮੀਟਰ", "5 km"),
            ("5 ਕਿਲੋਮੀਟਰ", "5 km"),
            ("10 ਮੀਟਰ", "10 m"),
            ("500 ਗ੍ਰਾਮ", "500 g"),
            ("2 ਕਿਲੋ", "2 kg"),
            ("1 ਲਿਟਰ", "1 L"),
            ("2.5 ਲੀਟਰ", "2.5 L"),
            ("25 ਡਿਗਰੀ", "25°C"),
            ("2 kਿਲੋਮੀਟਰ", "2 km"),
            ("ਗ੍ਰਾਮ ਪੰਚਾਇਤ ਮੀਟਿੰਗ", "ਗ੍ਰਾਮ ਪੰਚਾਇਤ ਮੀਟਿੰਗ"),
        ],
    )
    def test_measurements(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization of measurement units with numeric quantities."""
        assert itn.normalize(input_text) == expected

    # Category D: Years and Dates
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ਉੱਨੀ ਸੌ ਸੰਤਾਲੀ", "1947"),
            ("ਦੋ ਹਜ਼ਾਰ ਚੌਵੀ", "2024"),
            ("1000 ਨੌਂ ਸੌ ਸੰਤਾਲੀ", "1947"),
            ("15 ਅਗਸਤ 1947", "15 ਅਗਸਤ 1947"),
            ("26 ਜਨਵਰੀ 1950", "26 ਜਨਵਰੀ 1950"),
            ("੧੫/੦੮/੧੯੪੭", "15/08/1947"),
            ("1947 ਵਿੱਚ", "1947 ਵਿੱਚ"),
            ("2024 ਦਾ", "2024 ਦਾ"),
        ],
    )
    def test_years_and_dates(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization of spoken years, calendar dates, and date patterns."""
        assert itn.normalize(input_text) == expected

    # Category E: Number Ranges
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("5 ਤੋਂ 10", "5 ਤੋਂ 10"),
            ("5ਤੋਂ10", "5 ਤੋਂ 10"),
            ("ਪੰਜ ਤੋਂ ਦਸ", "5 ਤੋਂ 10"),
            ("ਦਿੱਲੀ ਤੋਂ ਅੰਮ੍ਰਿਤਸਰ", "ਦਿੱਲੀ ਤੋਂ ਅੰਮ੍ਰਿਤਸਰ"),
            ("ਘਰ ਤੋਂ ਬਾਹਰ", "ਘਰ ਤੋਂ ਬਾਹਰ"),
        ],
    )
    def test_number_ranges(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization and boundary preservation of number ranges."""
        assert itn.normalize(input_text) == expected

    # Category F: Negative Values
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ਮਾਈਨਸ ਪੰਜ", "-5"),
            ("ਘਟਾਓ ਦਸ", "-10"),
            ("ਨੈਗੇਟਿਵ ਵੀਹ", "-20"),
            ("ਮਾਈਨਸ 10 ਕਿਲੋਮੀਟਰ", "-10 km"),
        ],
    )
    def test_negative_values(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization of negative numbers and prefixes."""
        assert itn.normalize(input_text) == expected

    # Category G: English Phonetic Words in Gurmukhi
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ਵਨ", "1"),
            ("ਟੂ", "2"),
            ("ਟਵੈਂਟੀ", "20"),
            ("ਹੰਡ੍ਰੇਡ", "100"),
            ("ਥਾਉਜੈਂਡ", "1000"),
        ],
    )
    def test_english_phonetic_words(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization of English number words transcribed in Gurmukhi."""
        assert itn.normalize(input_text) == expected

    # Category H: English 'And' Connector
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("100 and 57", "157"),
            ("100 ਐਂਡ 57", "157"),
            ("ਰਾਮ ਅਤੇ ਸ਼ਾਮ", "ਰਾਮ ਅਤੇ ਸ਼ਾਮ"),
            ("ਮੈਂ ਤੇ ਤੂੰ", "ਮੈਂ ਤੇ ਤੂੰ"),
        ],
    )
    def test_english_and_connector(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization of English 'and' connectors between numbers."""
        assert itn.normalize(input_text) == expected

    # Category I: Time and Duration
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ਸਵੇਰੇ 8 ਵਜੇ", "ਸਵੇਰੇ 8:00"),
            ("ਸ਼ਾਮ 7:30", "ਸ਼ਾਮ 7:30"),
            ("8 ਏਐੱਮ", "8:00 AM"),
            ("ਪੰਜ ਵਜ ਕੇ ਵੀਹ ਮਿੰਟ", "5:20"),
            ("ਸਾਢੇ ਪੰਜ ਵਜੇ", "5:30"),
            ("ਸਵਾ ਪੰਜ ਵਜੇ", "5:15"),
            ("ਪੌਣੇ ਛੇ ਵਜੇ", "5:45"),
            ("ਦੋ ਘੰਟੇ ਵੀਹ ਮਿੰਟ", "2 ਘੰਟੇ 20 ਮਿੰਟ"),
        ],
    )
    def test_time_and_duration(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization of spoken time and duration expressions."""
        assert itn.normalize(input_text) == expected

    # Category J: Currency
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("500 ਰੁਪਏ", "₹500"),
            ("ਪੰਜ ਸੌ ਰੁਪਏ", "₹500"),
            ("ਇੱਕ ਹਜ਼ਾਰ ਰੁਪਏ", "₹1,000"),
            ("ਦਸ ਹਜ਼ਾਰ ਰੁਪਏ", "₹10,000"),
            ("ਇੱਕ ਲੱਖ ਰੁਪਏ", "₹1,000,000".replace("1,000,000", "1,00,000")),
            ("ਇੱਕ ਕਰੋੜ ਰੁਪਏ", "₹1,00,00,000"),
        ],
    )
    def test_currency(self, itn: PunjabiITN, input_text: str, expected: str) -> None:
        """Verify normalization of Punjabi currency expressions with symbols."""
        assert itn.normalize(input_text) == expected

    # Category K: Phone & OTP
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("9876543210", "9876543210"),
            ("੯੮੭੬੫੪੩੨੧੦", "9876543210"),
            ("ਓਟੀਪੀ ੪੮੨੧ ਹੈ", "ਓਟੀਪੀ 4821 ਹੈ"),
            ("ਪਿੰਨ ਕੋਡ ੧੪੩੦੦੧", "ਪਿੰਨ ਕੋਡ 143001"),
            ("ਸਿਫ਼ਰ ਇੱਕ ਦੋ ਤਿੰਨ", "0123"),
        ],
    )
    def test_phone_and_otp(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization of phone numbers, OTPs, and digit sequences."""
        assert itn.normalize(input_text) == expected

    # Category L: Conversational Prose
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ਸਤਿ ਸ਼੍ਰੀ ਅਕਾਲ ਜੀ", "ਸਤਿ ਸ਼੍ਰੀ ਅਕਾਲ ਜੀ"),
            ("ਤੁਹਾਡਾ ਕੀ ਹਾਲ ਹੈ?", "ਤੁਹਾਡਾ ਕੀ ਹਾਲ ਹੈ?"),
            ("ਹਰਪ੍ਰੀਤ ਸਿੰਘ ਸਕੂਲ ਗਿਆ ਸੀ", "ਹਰਪ੍ਰੀਤ ਸਿੰਘ ਸਕੂਲ ਗਿਆ ਸੀ"),
            ("ਇੱਕ ਨਾ ਇੱਕ ਦਿਨ ਸਭ ਠੀਕ ਹੋ ਜਾਵੇਗਾ", "ਇੱਕ ਨਾ ਇੱਕ ਦਿਨ ਸਭ ਠੀਕ ਹੋ ਜਾਵੇਗਾ"),
        ],
    )
    def test_conversational_prose(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify ordinary conversational prose and names are preserved unchanged."""
        assert itn.normalize(input_text) == expected

    # Category M: Reduplicated Numbers
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ਇੱਕ-ਇੱਕ", "ਇੱਕ-ਇੱਕ"),
            ("ਦੋ-ਦੋ", "ਦੋ-ਦੋ"),
            ("ਤਿੰਨ-ਤਿੰਨ", "ਤਿੰਨ-ਤਿੰਨ"),
        ],
    )
    def test_reduplicated_numbers(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify reduplicated number words remain preserved in original script."""
        assert itn.normalize(input_text) == expected

    # Category N: Indefinite Article vs Quantity
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ਮੈਂ ਇੱਕ ਕੁੜੀ ਹਾਂ।", "ਮੈਂ ਇੱਕ ਕੁੜੀ ਹਾਂ।"),
            ("ਮੈਂ 1 ਕੁੜੀ ਹਾਂ।", "ਮੈਂ ਇੱਕ ਕੁੜੀ ਹਾਂ।"),
            ("ਉਹ ਇੱਕ ਅਧਿਆਪਕ ਹੈ।", "ਉਹ ਇੱਕ ਅਧਿਆਪਕ ਹੈ।"),
            ("ਮੈਂ ਇੱਕ ਡਾਕਟਰ ਹਾਂ।", "ਮੈਂ ਇੱਕ ਡਾਕਟਰ ਹਾਂ।"),
        ],
    )
    def test_indefinite_article(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify indefinite article 'ਇੱਕ' before human nouns is preserved as text."""
        assert itn.normalize(input_text) == expected

    # ASCII Numerals Policy
    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("੦", "0"),
            ("੧", "1"),
            ("੫੦੦", "500"),
            ("੧੯੪੭", "1947"),
            ("੨੦੨੪", "2024"),
        ],
    )
    def test_ascii_numerals(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify Gurmukhi native numerals are mapped to standard ASCII digits."""
        assert itn.normalize(input_text) == expected


class TestPublicAPIInvariance:
    """Test public API entry points for Punjabi."""

    def test_auto_normalize_gurmukhi(self) -> None:
        """Verify auto_normalize_text correctly routes Gurmukhi script to PunjabiITN."""
        res = auto_normalize_text("ਮੇਰੇ ਕੋਲ ਪੰਜ ਕਿਤਾਬਾਂ ਹਨ")
        assert res == "ਮੇਰੇ ਕੋਲ 5 ਕਿਤਾਬਾਂ ਹਨ"

    def test_normalize_text_with_lang(self) -> None:
        """Verify normalize_text works when explicit language code 'pa' is provided."""
        res = normalize_text("ਪੰਜ", language="pa")
        assert res == "5"

    def test_language_detection_supported(self) -> None:
        """Verify language detector identifies Gurmukhi as supported language 'pa'."""
        det = detect_language("ਸਤਿ ਸ਼੍ਰੀ ਅਕਾਲ ਜੀ", return_details=True)
        assert det.language == "pa"
        assert det.is_supported is True
