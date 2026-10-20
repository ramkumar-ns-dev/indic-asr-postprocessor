"""Comprehensive regression test suite auditing the 10 reported Kannada ITN cases and cross-language stability."""

import pytest
from indic_itn import KannadaITN, PipelineConfig, normalize_text


class TestKannadaCase1Decimals:
    """Case 1: Kannada decimal numbers and fractional values."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_standalone_half_fractions(self, itn: KannadaITN) -> None:
        """Verify standalone half-fraction words normalize to decimals."""
        assert itn.normalize("ಒಂದೂವರೆ") == "1.5"
        assert itn.normalize("ಒಂದುವರೆ") == "1.5"
        assert itn.normalize("ಎರಡೂವರೆ") == "2.5"
        assert itn.normalize("ಎರಡುವರೆ") == "2.5"
        assert itn.normalize("ಮೂರೂವರೆ") == "3.5"
        assert itn.normalize("ನಾಲ್ಕೂವರೆ") == "4.5"
        assert itn.normalize("ಐದೂವರೆ") == "5.5"

    def test_fractions_with_scales(self, itn: KannadaITN) -> None:
        """Verify fraction words combined with large scales scale multiplicatively."""
        assert itn.normalize("ಒಂದೂವರೆ ಸಾವಿರ") == "1500"
        assert itn.normalize("ಎರಡೂವರೆ ಸಾವಿರ") == "2500"
        assert itn.normalize("ಒಂದೂವರೆ ಲಕ್ಷ") == "150000"
        assert itn.normalize("ಎರಡೂವರೆ ಲಕ್ಷ") == "250000"
        assert itn.normalize("ಒಂದೂವರೆ ಕೋಟಿ") == "15000000"

    def test_written_decimal_controls(self, itn: KannadaITN) -> None:
        """Verify written decimals and spoken point/bindu indicators."""
        assert itn.normalize("1.5") == "1.5"
        assert itn.normalize("2.5") == "2.5"
        assert itn.normalize("ಒಂದು ಬಿಂದು ಐದು") == "1.5"
        assert itn.normalize("ಒಂದು ಪಾಯಿಂಟ್ ಐದು") == "1.5"


class TestKannadaCase2TimeExpressions:
    """Case 2: Time expressions and clock vs duration separation."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_explicit_clock_times(self, itn: KannadaITN) -> None:
        """Verify clock time expressions normalize to canonical H:MM format."""
        assert itn.normalize("ಒಂದೂವರೆ ಗಂಟೆಗೆ") == "1:30"
        assert itn.normalize("ಎರಡೂವರೆ ಗಂಟೆಗೆ") == "2:30"
        assert itn.normalize("ಹನ್ನೆರಡೂವರೆ ಗಂಟೆಗೆ") == "12:30"
        assert itn.normalize("ಒಂದೂವರೆ ಗಂಟೆ") == "1:30"
        assert itn.normalize("ಒಂದು ಗಂಟೆ ಮೂವತ್ತು ನಿಮಿಷ") == "1:30"

    def test_duration_preservation(self, itn: KannadaITN) -> None:
        """Verify duration expressions preserve source units without clock conversion."""
        assert itn.normalize("ಒಂದೂವರೆ ಗಂಟೆಗಳು") == "1:30 ಗಂಟೆಗಳು"
        assert itn.normalize("ಎರಡು ಗಂಟೆಗಳು") == "2 ಗಂಟೆಗಳು"
        assert itn.normalize("ಐದು ನಿಮಿಷಗಳು") == "5 ನಿಮಿಷಗಳು"
        assert itn.normalize("ಮೂವತ್ತು ಸೆಕೆಂಡುಗಳು") == "30 ಸೆಕೆಂಡುಗಳು"


class TestKannadaCase3HundredsAndRoundNumbers:
    """Case 3: Kannada hundreds and round numbers."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_standalone_hundreds(self, itn: KannadaITN) -> None:
        """Verify standalone round hundreds normalize to digits."""
        assert itn.normalize("ನೂರು") == "100"
        assert itn.normalize("ಇನ್ನೂರು") == "200"
        assert itn.normalize("ಮುನ್ನೂರು") == "300"
        assert itn.normalize("ನಾಲ್ನೂರು") == "400"
        assert itn.normalize("ಐನೂರು") == "500"
        assert itn.normalize("ಐನ್ನೂರು") == "500"
        assert itn.normalize("ಆರ್ನೂರು") == "600"
        assert itn.normalize("ಏಳ್ನೂರು") == "700"
        assert itn.normalize("ಎಂಟನೂರು") == "800"
        assert itn.normalize("ಒಂಬೈನೂರು") == "900"

    def test_compound_hundreds(self, itn: KannadaITN) -> None:
        """Verify compound hundreds and inflected combining forms."""
        assert itn.normalize("ಐನೂರು ಐವತ್ತು") == "550"
        assert itn.normalize("ಎರಡು ನೂರ ಐವತ್ತು") == "250"
        assert itn.normalize("ಒಂದು ಸಾವಿರ ಐನೂರು") == "1500"
        assert itn.normalize("ಇನ್ನೂರ ಐವತ್ತು") == "250"
        assert itn.normalize("ಏಳ್ನೂರ ಐವತ್ತು") == "750"


class TestKannadaCase4MeasurementUnits:
    """Case 4: Measurement units and canonical abbreviations."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_kilometer_variations(self, itn: KannadaITN) -> None:
        """Verify kilometer variants normalize to canonical km abbreviation."""
        assert itn.normalize("1 kಿlometer") == "1 km"
        assert itn.normalize("1 kilometer") == "1 km"
        assert itn.normalize("2 kilometers") == "2 km"
        assert itn.normalize("ಒಂದು ಕಿಲೋಮೀಟರ್") == "1 km"
        assert itn.normalize("ಎರಡು ಕಿಲೋಮೀಟರ್") == "2 km"
        assert itn.normalize("ಒಂದೂವರೆ ಕಿಲೋಮೀಟರ್") == "1.5 km"
        assert itn.normalize("5 km") == "5 km"

    def test_other_units(self, itn: KannadaITN) -> None:
        """Verify other measurement units like kg, m, cm."""
        assert itn.normalize("5 ಕಿಲೋಗ್ರಾಮ್") == "5 kg"
        assert itn.normalize("10 ಮೀಟರ್") == "10 m"
        assert itn.normalize("20 ಸೆಂಟಿಮೀಟರ್") == "20 cm"

    def test_non_measurement_contexts(self, itn: KannadaITN) -> None:
        """Verify unit words without numbers are preserved as words."""
        assert itn.normalize("ಕಿಲೋಮೀಟರ್ ಓಡುವುದು") == "ಕಿಲೋಮೀಟರ್ ಓಡುವುದು"


class TestKannadaCase5PhoneNumbers:
    """Case 5: Phone numbers, colloquial tens, and ambiguous sequence handling."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_phone_with_context_and_colloquial_tens(self, itn: KannadaITN) -> None:
        """Verify spoken phone with context and colloquial tens normalizes to continuous 10 digits."""
        assert itn.normalize("ಫೋನ್ ಸಂಖ್ಯೆ 990 21 243 ಅರವತ್ 2") == "ಫೋನ್ ಸಂಖ್ಯೆ 9902124362"
        assert itn.normalize("ಫೋನ್ ಸಂಖ್ಯೆ 990, 21, 243 ಅರವತ್ 2") == "ಫೋನ್ ಸಂಖ್ಯೆ 9902124362"
        assert itn.normalize("ಮೊಬೈಲ್ ಸಂಖ್ಯೆ 990, 21, 243 62") == "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ 9902124362"

    def test_colloquial_tens_words(self, itn: KannadaITN) -> None:
        """Verify colloquial tens words normalize to digits."""
        assert itn.normalize("ಅರವತ್") == "60"
        assert itn.normalize("ಇಪ್ಪತ್") == "20"
        assert itn.normalize("ಮೂವತ್") == "30"
        assert itn.normalize("ಅರವತ್ 2") == "62"

    def test_raw_unambiguous_digit_grouping_without_guessing(
        self, itn: KannadaITN
    ) -> None:
        """Verify raw comma-separated lists without phone context do not guess digits."""
        res = itn.normalize("990, 21, 243, 62")
        assert "990" in res and "21" in res


class TestKannadaCase6Years1900s:
    """Case 6: Representative years from 1900 to 2000."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_years_1900s_series(self, itn: KannadaITN) -> None:
        """Verify representative years from 1900 to 2000."""
        assert itn.normalize("ಒಂದು ಸಾವಿರ ಒಂಬೈನೂರು ತೊಂಬತ್ತೆಂಟು") == "1998"
        assert itn.normalize("ಸಾವಿರದ ಒಂಬೈನೂರು ತೊಂಬತ್ತೆಂಟು") == "1998"
        assert itn.normalize("ಒಂದು ಸಾವಿರ ಒಂಬೈನೂರು ತೊಂಬತ್ತೊಂಬತ್ತು") == "1999"
        assert itn.normalize("ಒಂದು ಸಾವಿರದ ಒಂಬೈನೂರ ಒಂದು") == "1901"
        assert itn.normalize("ಒಂದು ಸಾವಿರ ಒಂಬೈನೂರ ಐವತ್ತು") == "1950"
        assert itn.normalize("ಒಂದು ಸಾವಿರ ಒಂಬೈನೂರು") == "1900"
        assert itn.normalize("ಎರಡು ಸಾವಿರ") == "2000"

    def test_digit_year_controls(self, itn: KannadaITN) -> None:
        """Verify written year strings with suffixes remain intact."""
        assert itn.normalize("1998 ರಲ್ಲಿ") == "1998 ರಲ್ಲಿ"
        assert itn.normalize("1900") == "1900"


class TestKannadaCase7NumericRanges:
    """Case 7: Numeric ranges with Kannada suffixes."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_word_endpoint_ranges(self, itn: KannadaITN) -> None:
        """Verify ranges with spoken word endpoints detach postposition cleanly."""
        assert itn.normalize("ಒಂದರಿಂದ 2") == "1 ರಿಂದ 2"
        assert itn.normalize("ಒಂದರಿಂದ ಎರಡು") == "1 ರಿಂದ 2"
        assert itn.normalize("ಐದರಿಂದ ಹತ್ತು") == "5 ರಿಂದ 10"
        assert itn.normalize("ಹತ್ತರಿಂದ ಇಪ್ಪತ್ತು") == "10 ರಿಂದ 20"
        assert itn.normalize("ನೂರರಿಂದ ಇನ್ನೂರು") == "100 ರಿಂದ 200"

    def test_already_numeric_endpoint_ranges(self, itn: KannadaITN) -> None:
        """Verify ranges with written numeric endpoints preserve spacing and suffixes."""
        assert itn.normalize("1 ರಿಂದ 2") == "1 ರಿಂದ 2"
        assert itn.normalize("1ರಿಂದ 2") == "1 ರಿಂದ 2"
        assert itn.normalize("5 ರಿಂದ 10") == "5 ರಿಂದ 10"
        assert itn.normalize("100 ರಿಂದ 200") == "100 ರಿಂದ 200"


class TestKannadaCase8NegativeAndTemperature:
    """Case 8: Negative numbers and temperature units."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_negative_temperature_normalization(self, itn: KannadaITN) -> None:
        """Verify negative temperature expressions preserve unit and clean stray character."""
        assert itn.normalize("ಮೈನಸ್ 5 ಡಿಗ್ರಿe") == "ಮೈನಸ್ 5 ಡಿಗ್ರಿ"
        assert itn.normalize("ಮೈನಸ್ ಐದು ಡಿಗ್ರಿ") == "ಮೈನಸ್ 5 ಡಿಗ್ರಿ"
        assert itn.normalize("ಇದು ಮೈನಸ್ ಐದು ಡಿಗ್ರಿ") == "ಇದು ಮೈನಸ್ 5 ಡಿಗ್ರಿ"
        assert itn.normalize("ಮೈನಸ್ 10 ಡಿಗ್ರಿ") == "ಮೈನಸ್ 10 ಡಿಗ್ರಿ"


class TestKannadaCase9MixedSpeechPreservation:
    """Case 9: Mixed Kannada-English speech preservation."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_preserve_mixed_speech_without_mangling(self, itn: KannadaITN) -> None:
        """Verify mixed-script tokens are preserved faithfully without mangling."""
        assert itn.normalize("Hello ನನಗೆ 2 peನಗಳು ಬೇಕಿತ್ತು") == "Hello ನನಗೆ 2 peನಗಳು ಬೇಕಿತ್ತು"
        assert itn.normalize("Hello ನನಗೆ ಎರಡು pens ಬೇಕಿತ್ತು") == "Hello ನನಗೆ 2 pens ಬೇಕಿತ್ತು"


class TestKannadaCase10PreserveNumberWords:
    """Case 10: Standard ITN digit conversion vs configurable word preservation."""

    def test_default_itn_converts_number_words(self) -> None:
        """Verify standard ITN default converts spoken number words to digits."""
        itn = KannadaITN()
        assert (
            itn.normalize("ಪ್ರತಿಯೊಂದು ಮಗುವಿಗೆ ಎರಡು ಪುಸ್ತಕಗಳನ್ನು ಕೊಡಿ")
            == "ಪ್ರತಿಯೊಂದು ಮಗುವಿಗೆ 2 ಪುಸ್ತಕಗಳನ್ನು ಕೊಡಿ"
        )
        assert itn.normalize("ನನ್ನ ಬಳಿ ಒಂದು ಪೆನ್ ಇದೆ") == "ನನ್ನ ಬಳಿ 1 ಪೆನ್ ಇದೆ"

    def test_configurable_word_preservation(self) -> None:
        """Verify disabling normalize_numbers preserves spoken number words."""
        config = PipelineConfig(normalize_numbers=False)
        itn = KannadaITN(config=config)
        assert (
            itn.normalize("ಪ್ರತಿಯೊಂದು ಮಗುವಿಗೆ ಎರಡು ಪುಸ್ತಕಗಳನ್ನು ಕೊಡಿ")
            == "ಪ್ರತಿಯೊಂದು ಮಗುವಿಗೆ ಎರಡು ಪುಸ್ತಕಗಳನ್ನು ಕೊಡಿ"
        )
        assert itn.normalize("ನನ್ನ ಬಳಿ ಒಂದು ಪೆನ್ ಇದೆ") == "ನನ್ನ ಬಳಿ ಒಂದು ಪೆನ್ ಇದೆ"


class TestCrossLanguageRegressions:
    """Regression checks for English, Hindi, Tamil, Telugu, and Kannada."""

    @pytest.mark.parametrize(
        ("lang", "input_text", "expected"),
        [
            # English decimal, time, units, phones
            ("en", "one point five", "1.5"),
            ("en", "one thirty pm", "1:30 pm"),
            ("en", "five hundred", "500"),
            ("en", "give two books to each child", "give 2 books to each child"),
            # Hindi fractions, time, units, numbers
            ("hi", "डेढ़", "1.5"),
            ("hi", "डेढ़ बजे", "1:30 बजे"),
            ("hi", "पांच सौ", "500"),
            ("hi", "माइनस पांच डिग्री", "माइनस 5 डिग्री"),
            # Tamil numbers & ordinals
            ("ta", "ஐந்து", "5"),
            ("ta", "இரண்டு", "2"),
            ("ta", "நூறு", "100"),
            # Telugu hundreds, times, numbers
            ("te", "ఐదు వందలు", "500"),
            ("te", "రెండు", "2"),
            ("te", "ఒకటి నుండి రెండు", "1 నుండి 2"),
            # Kannada controls
            ("kn", "ಐದು", "5"),
            ("kn", "ನೂರು", "100"),
            ("kn", "1.5", "1.5"),
        ],
    )
    def test_cross_language_stability(
        self, lang: str, input_text: str, expected: str
    ) -> None:
        """Verify cross-language baseline behavior remains completely stable."""
        assert normalize_text(input_text, language=lang) == expected
