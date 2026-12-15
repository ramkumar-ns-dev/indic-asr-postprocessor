"""Targeted regression test suite verifying fixes for the five Kannada STT normalization issues.

Covers:
1. Issue A: Kannada spoken fractions and decimals (half-fractions, duration/price contexts).
2. Issue B: Measurement units and English unit normalization (km, m, cm, kg, g, L).
3. Issue C: Kannada spoken years 1900-2099 (mixed ASR 1000 + 900, හತ್ತೊಂಬೈನೂರ, suffixes, 2000s).
4. Issue D: Number range normalization (inflected Kannada stems, Arabic digits, negative prose tests).
5. Issue E: Negative numbers and temperature unit artifacts (ಮೈನಸ್, ಋಣ, minus, ಡಿಗ್ರಿe).
6. Category F: Prose preservation, ambiguity safeguards, and normalization idempotency.
"""

import pytest
from indic_itn import KannadaITN, normalize_text


@pytest.fixture
def itn() -> KannadaITN:
    """Fixture providing a standard KannadaITN normalizer."""
    return KannadaITN()


# =====================================================================
# Issue A: Kannada Spoken Fractions and Decimals (>= 25 tests)
# =====================================================================


class TestKannadaSpokenFractionsAndDecimals:
    """Category A: Spoken Kannada half-fractions and decimal expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ಒಂದೂವರೆ", "1.5"),
            ("ಒಂದುವರೆ", "1.5"),
            ("ಒಂದೂವರೇ", "1.5"),
            ("ಒಂದುವರೇ", "1.5"),
            ("ಎರಡೂವರೆ", "2.5"),
            ("ಎರಡುವರೆ", "2.5"),
            ("ಎರಡೂವರೇ", "2.5"),
            ("ಎರಡುವರೇ", "2.5"),
            ("ಮೂರೂವರೆ", "3.5"),
            ("ಮೂರುವರೆ", "3.5"),
            ("ಮೂರೂವರೇ", "3.5"),
            ("ಮೂರುವರೇ", "3.5"),
            ("ನಾಲ್ಕೂವರೆ", "4.5"),
            ("ನಾಲ್ಕುವರೆ", "4.5"),
            ("ನಾಲ್ಕೂವರೇ", "4.5"),
            ("ನಾಲ್ಕುವರೇ", "4.5"),
            ("ಐದೂವರೆ", "5.5"),
            ("ಐದುವರೆ", "5.5"),
            ("ಐದೂವರೇ", "5.5"),
            ("ಐದುವರೇ", "5.5"),
            ("ಆರೂವರೆ", "6.5"),
            ("ಆರುವರೆ", "6.5"),
            ("ಏಳೂವರೆ", "7.5"),
            ("ಏಳುವರೆ", "7.5"),
            ("ಎಂಟೂವರೆ", "8.5"),
            ("ಎಂಟುವರೆ", "8.5"),
            ("ಒಂಬತ್ತೂವರೆ", "9.5"),
            ("ಒಂಬತ್ತುವರೆ", "9.5"),
            ("ಹತ್ತೂವರೆ", "10.5"),
            ("ಹತ್ತುವರೆ", "10.5"),
            ("ಹನ್ನೊಂದೂವರೆ", "11.5"),
            ("ಹನ್ನೆರಡೂವರೆ", "12.5"),
        ],
    )
    def test_standalone_half_fractions(
        self, itn: KannadaITN, input_text: str, expected: str
    ) -> None:
        """Verify standalone spoken Kannada half-value fractions normalize to decimals."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="kn") == expected

    def test_sentence_contexts_duration_and_scale(self, itn: KannadaITN) -> None:
        """Verify prompt-specified sentence contexts for fractions and scale."""
        assert itn.normalize("ನನಗೆ ಒಂದೂವರೆ ಗಂಟೆ ಬೇಕು") == "ನನಗೆ 1.5 ಗಂಟೆ ಬೇಕು"
        assert itn.normalize("ಅವನಿಗೆ ಎರಡೂವರೆ ಗಂಟೆ ಬೇಕು") == "ಅವನಿಗೆ 2.5 ಗಂಟೆ ಬೇಕು"
        assert (
            itn.normalize("ಅದಕ್ಕೆ ಮೂರೂವರೆ ಗಂಟೆ ತೆಗೆದುಕೊಳ್ಳುತ್ತದೆ") == "ಅದಕ್ಕೆ 3.5 ಗಂಟೆ ತೆಗೆದುಕೊಳ್ಳುತ್ತದೆ"
        )
        assert itn.normalize("ಬೆಲೆ ಎರಡೂವರೆ ಸಾವಿರ") == "ಬೆಲೆ 2.5 ಸಾವಿರ"
        assert itn.normalize("ಬೆಲೆ ಒಂದೂವರೆ ಸಾವಿರ") == "ಬೆಲೆ 1.5 ಸಾವಿರ"
        assert itn.normalize("ಬೆಲೆ ಮೂರೂವರೆ ಲಕ್ಷ") == "ಬೆಲೆ 3.5 ಲಕ್ಷ"
        assert itn.normalize("ಒಂದೂವರೆ ಕಿಲೋ") == "1.5 ಕಿಲೋ"
        assert itn.normalize("ಎರಡೂವರೆ ಕಿಲೋ") == "2.5 ಕಿಲೋ"
        assert itn.normalize("ಎರಡೂವರೆ ಲೀಟರ್") == "2.5 ಲೀಟರ್"
        assert itn.normalize("ಮೂರೂವರೆ ಲೀಟರ್") == "3.5 ಲೀಟರ್"

    def test_fractions_with_punctuation_and_prose(self, itn: KannadaITN) -> None:
        """Verify fraction words normalize cleanly with punctuation and surrounding prose."""
        assert itn.normalize("ಇಲ್ಲಿ ಒಟ್ಟು ಒಂದೂವರೆ ಇದೆ.") == "ಇಲ್ಲಿ ಒಟ್ಟು 1.5 ಇದೆ."
        assert itn.normalize("ಸುಮಾರು ಎರಡೂವರೆ, ಅಷ್ಟೇ.") == "ಸುಮಾರು 2.5, ಅಷ್ಟೇ."
        assert itn.normalize("ಮೂರೂವರೆ!") == "3.5!"
        assert itn.normalize("(ನಾಲ್ಕೂವರೆ)") == "(4.5)"

    def test_fraction_modifiers(self, itn: KannadaITN) -> None:
        """Verify modifier expressions like 'ಸಾಡೆ' with numbers."""
        assert itn.normalize("ಸಾಡೆ ಮೂರು") == "3.5"
        assert itn.normalize("ಸಾಡೆ ನಾಲ್ಕು") == "4.5"


# =====================================================================
# Issue B: Measurement Units and English Unit Normalization (>= 25 tests)
# =====================================================================


class TestMeasurementUnitsAndEnglishNormalization:
    """Category B: Measurement unit normalization to canonical abbreviations."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("1 kಿlometer", "1 km"),
            ("1 kilometer", "1 km"),
            ("2 kilometers", "2 km"),
            ("5 kilometer", "5 km"),
            ("ಒಂದು ಕಿಲೋಮೀಟರ್", "1 km"),
            ("ಎರಡು ಕಿಲೋಮೀಟರ್", "2 km"),
            ("ಐದು ಕಿಲೋಮೀಟರ್", "5 km"),
            ("10 ಕೆಎಂ", "10 km"),
            ("5 ಕೆಎಂ", "5 km"),
            ("1 ಕೆಎಂ", "1 km"),
            ("15 ಕಿಮೀ", "15 km"),
            ("ಒಂದೂವರೆ ಕಿಲೋಮೀಟರ್", "1.5 km"),
            ("25.5 km", "25.5 km"),
            ("45 kilometers", "45 km"),
        ],
    )
    def test_kilometer_variations(
        self, itn: KannadaITN, input_text: str, expected: str
    ) -> None:
        """Verify kilometer variants (mixed-script, English, Kannada) normalize to 'km'."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="kn") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("5 ಮೀಟರ್", "5 m"),
            ("10 ಮೀಟರು", "10 m"),
            ("ಒಂದು ಮೀಟರ್", "1 m"),
            ("ಎರಡು ಮೀಟರ್", "2 m"),
            ("100 meters", "100 m"),
            ("50 metres", "50 m"),
            ("10 ಸೆಂಟಿಮೀಟರ್", "10 cm"),
            ("20 ಸೆಂಟಿಮೀಟರು", "20 cm"),
            ("15 centimeters", "15 cm"),
            ("25 centimetres", "25 cm"),
            ("5 ಸೆಂಮೀ", "5 cm"),
        ],
    )
    def test_meters_and_centimeters(
        self, itn: KannadaITN, input_text: str, expected: str
    ) -> None:
        """Verify meters and centimeters normalize to 'm' and 'cm'."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="kn") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("2 ಕಿಲೋಗ್ರಾಂ", "2 kg"),
            ("5 ಕಿಲೋಗ್ರಾಮ್", "5 kg"),
            ("ಒಂದು ಕಿಲೋಗ್ರಾಂ", "1 kg"),
            ("10 kilograms", "10 kg"),
            ("500 ಗ್ರಾಂ", "500 g"),
            ("250 ಗ್ರಾಂ", "250 g"),
            ("100 ಗ್ರಾಮ್", "100 g"),
            ("500 grams", "500 g"),
            ("250 gram", "250 g"),
            ("1 ಲೀಟರ್", "1 L"),
            ("2 ಲೀಟರ್", "2 L"),
            ("5 ಲೀಟರು", "5 L"),
            ("1 liter", "1 L"),
            ("2 liters", "2 L"),
            ("10 litres", "10 L"),
        ],
    )
    def test_mass_and_volume_units(
        self, itn: KannadaITN, input_text: str, expected: str
    ) -> None:
        """Verify kilograms, grams, and liters normalize to 'kg', 'g', and 'L'."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="kn") == expected

    def test_unit_safeguards_non_numeric_prose(self, itn: KannadaITN) -> None:
        """Verify non-numeric occurrences of unit words are preserved intact."""
        assert (
            itn.normalize("ಕಿಲೋಮೀಟರ್ ಓಡುವುದು ಆರೋಗ್ಯಕ್ಕೆ ಒಳ್ಳೆಯದು")
            == "ಕಿಲೋಮೀಟರ್ ಓಡುವುದು ಆರೋಗ್ಯಕ್ಕೆ ಒಳ್ಳೆಯದು"
        )
        assert itn.normalize("ಲೀಟರ್ ಹಾಲು ತನ್ನಿ") == "ಲೀಟರ್ ಹಾಲು ತನ್ನಿ"
        assert itn.normalize("ಗ್ರಾಂ ಲೆಕ್ಕದಲ್ಲಿ ಮಾರಾಟ") == "ಗ್ರಾಂ ಲೆಕ್ಕದಲ್ಲಿ ಮಾರಾಟ"
        assert itn.normalize("ಮೀಟರ್ ಬಟ್ಟೆ ಕೊಡಿ") == "ಮೀಟರ್ ಬಟ್ಟೆ ಕೊಡಿ"


# =====================================================================
# Issue C: Kannada Spoken Years 1900-2099 (>= 25 tests)
# =====================================================================


class TestKannadaSpokenYears:
    """Category C: Spoken years from 1900 to 2099 with compound numbers and suffixes."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ನಾನು 1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟರಲ್ಲಿ ಜನಿಸಿದೆ.", "ನಾನು 1998ರಲ್ಲಿ ಜನಿಸಿದೆ."),
            ("1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟು", "1998"),
            ("1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತೊಂಬತ್ತು", "1999"),
            ("1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತೇಳು", "1997"),
            ("1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತಾರು", "1996"),
            ("1000 ಒಂಬೈನೂರ ನಾಲ್ಕು", "1904"),
            ("1000 ಒಂಬೈನೂರ ಒಂದು", "1901"),
            ("1000 ಒಂಬೈನೂರು", "1900"),
            ("1000 ಒಂಬೈನೂರ ಐವತ್ತು", "1950"),
            ("1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟರಲ್ಲಿ", "1998ರಲ್ಲಿ"),
            ("1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತೊಂಬತ್ತರಲ್ಲಿ", "1999ರಲ್ಲಿ"),
            ("1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟನೇ", "1998ನೇ"),
        ],
    )
    def test_mixed_asr_thousand_and_hundreds(
        self, itn: KannadaITN, input_text: str, expected: str
    ) -> None:
        """Verify mixed ASR forms where 1000 is numeric and the rest is Kannada words."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="kn") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟು", "1998"),
            ("ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತೊಂಬತ್ತು", "1999"),
            ("ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತೇಳು", "1997"),
            ("ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತಾರು", "1996"),
            ("ಹತ್ತೊಂಬೈನೂರ ಐವತ್ತು", "1950"),
            ("ಹತ್ತೊಂಬೈನೂರ ಹತ್ತು", "1910"),
            ("ಹತ್ತೊಂಬೈನೂರ ಒಂದು", "1901"),
            ("ಹತ್ತೊಂಬೈನೂರು", "1900"),
            ("ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟರಲ್ಲಿ", "1998ರಲ್ಲಿ"),
            ("ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತೊಂಬತ್ತರಲ್ಲಿ", "1999ರಲ್ಲಿ"),
            ("ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟರ", "1998ರ"),
            ("ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟನೇ", "1998ನೇ"),
        ],
    )
    def test_spoken_century_words(
        self, itn: KannadaITN, input_text: str, expected: str
    ) -> None:
        """Verify spoken century expressions with 'ಹತ್ತೊಂಬೈನೂರ'."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="kn") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ಎರಡು ಸಾವಿರ ನಾಲ್ಕು", "2004"),
            ("ಎರಡು ಸಾವಿರ ಇಪ್ಪತ್ತೈದು", "2025"),
            ("ಎರಡು ಸಾವಿರ ಇಪ್ಪತ್ತಾರು", "2026"),
            ("ಎರಡು ಸಾವಿರ ಇಪ್ಪತ್ತೈದರಲ್ಲಿ", "2025ರಲ್ಲಿ"),
            ("ಎರಡು ಸಾವಿರ ಇಪ್ಪತ್ತಾರರಲ್ಲಿ", "2026ರಲ್ಲಿ"),
            ("2000 ನಾಲ್ಕು", "2004"),
            ("2000 ಇಪ್ಪತ್ತೈದು", "2025"),
            ("2000 ಇಪ್ಪತ್ತಾರು", "2026"),
            ("2000 ಇಪ್ಪತ್ತೈದರಲ್ಲಿ", "2025ರಲ್ಲಿ"),
            ("2000 ನಾಲ್ಕರಲ್ಲಿ", "2004ರಲ್ಲಿ"),
        ],
    )
    def test_years_2000_to_2099(
        self, itn: KannadaITN, input_text: str, expected: str
    ) -> None:
        """Verify spoken years from 2000 to 2099 with inflected suffixes."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="kn") == expected

    def test_temporal_context_and_safeguards(self, itn: KannadaITN) -> None:
        """Verify year recognition with context and safeguards against false positives."""
        assert (
            itn.normalize("ಅವನು 1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತೇಳರಲ್ಲಿ ಹುಟ್ಟಿದನು")
            == "ಅವನು 1997ರಲ್ಲಿ ಹುಟ್ಟಿದನು"
        )
        assert itn.normalize("ಜನನ ವರ್ಷ 1000 ಒಂಬೈನೂರ ತೊಂಬತ್ತಾರು") == "ಜನನ ವರ್ಷ 1996"
        assert itn.normalize("ವರ್ಷ ಹತ್ತೊಂಬೈನೂರ ತೊಂಬತ್ತೆಂಟು") == "ವರ್ಷ 1998"
        # Safeguards: non-year quantities must NOT become year numbers
        assert itn.normalize("2000 ರೂಪಾಯಿ") == "₹2,000"
        assert itn.normalize("1000 ಮೀಟರ್") == "1000 m"
        assert itn.normalize("2000 ಪುಸ್ತಕಗಳು") == "2000 ಪುಸ್ತಕಗಳು"
        assert itn.normalize("1000 ಜನರಿಗೆ") == "1000 ಜನರಿಗೆ"


# =====================================================================
# Issue D: Number Range Normalization (>= 20 tests)
# =====================================================================


class TestKannadaNumberRanges:
    """Category D: Number range normalization preserving 'ರಿಂದ'."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ಒಂದರಿಂದ 2", "1 ರಿಂದ 2"),
            ("ಎರಡರಿಂದ ಐದು", "2 ರಿಂದ 5"),
            ("ಒಂದರಿಂದ ಹತ್ತು", "1 ರಿಂದ 10"),
            ("ಐದರಿಂದ ಹತ್ತು", "5 ರಿಂದ 10"),
            ("ಹತ್ತರಿಂದ ಇಪ್ಪತ್ತು", "10 ರಿಂದ 20"),
            ("ಹದಿನೈದರಿಂದ ಇಪ್ಪತ್ತು", "15 ರಿಂದ 20"),
            ("ಇಪ್ಪತ್ತೈದರಿಂದ ಮೂವತ್ತು", "25 ರಿಂದ 30"),
            ("ಹದಿಮೂರರಿಂದ ಹದಿನೆಂಟು", "13 ರಿಂದ 18"),
            ("ಹತ್ತರಿಂದ ನೂರು", "10 ರಿಂದ 100"),
            ("ನೂರರಿಂದ ಇನ್ನೂರು", "100 ರಿಂದ 200"),
            ("ಐನೂರರಿಂದ ಸಾವಿರ", "500 ರಿಂದ 1000"),
            ("ಸಾವಿರದಿಂದ ಎರಡು ಸಾವಿರ", "1000 ರಿಂದ 2000"),
        ],
    )
    def test_word_endpoint_ranges(
        self, itn: KannadaITN, input_text: str, expected: str
    ) -> None:
        """Verify ranges with spoken word endpoints detach 'ರಿಂದ' and normalize both endpoints."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="kn") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("1 ರಿಂದ 2", "1 ರಿಂದ 2"),
            ("1ರಿಂದ 2", "1 ರಿಂದ 2"),
            ("5 ರಿಂದ 10", "5 ರಿಂದ 10"),
            ("5ರಿಂದ 10", "5 ರಿಂದ 10"),
            ("ಎರಡರಿಂದ 10", "2 ರಿಂದ 10"),
            ("1 ರಿಂದ ಐದು", "1 ರಿಂದ 5"),
            ("10 ರಿಂದ ಇಪ್ಪತ್ತು", "10 ರಿಂದ 20"),
            ("ಇಪ್ಪತ್ತರಿಂದ 50", "20 ರಿಂದ 50"),
            ("100 ರಿಂದ 200", "100 ರಿಂದ 200"),
        ],
    )
    def test_mixed_and_digit_ranges(
        self, itn: KannadaITN, input_text: str, expected: str
    ) -> None:
        """Verify ranges with mixed Kannada and Arabic numerals normalize consistently."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="kn") == expected

    def test_sentence_level_ranges(self, itn: KannadaITN) -> None:
        """Verify sentence contexts with ranges preserve surrounding text and punctuation."""
        assert itn.normalize("ಬೆಲೆ 10 ರಿಂದ 20 ರೂಪಾಯಿ.") == "ಬೆಲೆ 10 ರಿಂದ ₹20."
        assert itn.normalize("ಪುಟ 1 ರಿಂದ 5 ಓದಿ.") == "ಪುಟ 1 ರಿಂದ 5 ಓದಿ."

    @pytest.mark.parametrize(
        "prose_text",
        [
            "ಮನೆಯಿಂದ ಶಾಲೆಗೆ ನಡೆದು ಹೋದನು",
            "ಅಲ್ಲಿಂದ ಇಲ್ಲಿಗೆ ಬಂದೆವು",
            "ಕಾರಣದಿಂದ ಕೆಲಸ ನಿಂತಿತು",
            "ಅವನಿಂದ ಈ ಕೆಲಸ ಆಯಿತು",
            "ಅದರಿಂದ ನಮಗೆ ಲಾಭವಾಯಿತು",
            "ಬೆಂಗಳೂರಿನಿಂದ ಮೈಸೂರಿಗೆ",
            "ಭಾರತದಿಂದ ರಫ್ತು",
        ],
    )
    def test_negative_prose_preservation_for_rinda(
        self, itn: KannadaITN, prose_text: str
    ) -> None:
        """Verify ordinary non-numeric Kannada words ending in 'ರಿಂದ' or 'ದಿಂದ' are not corrupted."""
        assert itn.normalize(prose_text) == prose_text
        assert normalize_text(prose_text, language="kn") == prose_text


# =====================================================================
# Issue E: Negative Number Normalization (>= 15 tests)
# =====================================================================


class TestNegativeNumberNormalization:
    """Category E: Negative numbers and temperature unit artifact cleanup."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ಇದು ಮೈನಸ್ 5 ಡಿಗ್ರಿe ಆಗಿದೆ.", "ಇದು -5 ಡಿಗ್ರಿ ಆಗಿದೆ."),
            ("ಮೈನಸ್ 5", "-5"),
            ("ಮೈನಸ್ ಹತ್ತು", "-10"),
            ("ಮೈನಸ್ ಎರಡು", "-2"),
            ("ಋಣ 5", "-5"),
            ("ಋಣ ಹತ್ತು", "-10"),
            ("minus 10", "-10"),
            ("minus 20", "-20"),
        ],
    )
    def test_basic_negative_numbers(
        self, itn: KannadaITN, input_text: str, expected: str
    ) -> None:
        """Verify spoken negative numbers normalize to negative digits."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="kn") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ಮೈನಸ್ 5 ಡಿಗ್ರಿ", "-5 ಡಿಗ್ರಿ"),
            ("ಮೈನಸ್ 10 ಡಿಗ್ರಿ", "-10 ಡಿಗ್ರಿ"),
            ("ಮೈನಸ್ 2 ಕಿಲೋಮೀಟರ್", "-2 km"),
            ("ಮೈನಸ್ 10 ಮೀಟರ್", "-10 m"),
            ("ಮೈನಸ್ 5 ಪಾಯಿಂಟ್ 5", "-5.5"),
            ("ಮೈನಸ್ 2.5", "-2.5"),
            ("ಮೈನಸ್ ಒಂದೂವರೆ", "-1.5"),
            ("ಮೈನಸ್ ಎರಡೂವರೆ", "-2.5"),
        ],
    )
    def test_negative_measurements_and_decimals(
        self, itn: KannadaITN, input_text: str, expected: str
    ) -> None:
        """Verify negative numbers with units, decimals, and fractions."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="kn") == expected

    def test_temperature_stray_character_artifact(self, itn: KannadaITN) -> None:
        """Verify that the trailing 'e' on 'ಡಿಗ್ರಿe' is cleaned while preserving unrelated letters."""
        assert itn.normalize("ಮೈನಸ್ 5 ಡಿಗ್ರಿe") == "-5 ಡಿಗ್ರಿ"
        assert itn.normalize("ಮೈನಸ್ 10 ಡಿಗ್ರಿe") == "-10 ಡಿಗ್ರಿ"
        assert itn.normalize("ತಾಪಮಾನ ಮೈನಸ್ 2 ಡಿಗ್ರಿe ಇದೆ") == "ತಾಪಮಾನ -2 ಡಿಗ್ರಿ ಇದೆ"
        assert itn.normalize("20 ಡಿಗ್ರಿe") == "20 ಡಿಗ್ರಿ"


# =====================================================================
# Category F: Prose Preservation, Ambiguity, and Idempotency (>= 10 tests)
# =====================================================================


class TestProsePreservationAndIdempotency:
    """Category F: Ambiguity safeguards and normalization idempotency."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ಶ್ರೀ ಪೈ", "ಶ್ರೀ ಪೈ"),
            ("ವೈ ಫೈ", "ವೈ ಫೈ"),
            ("ಬೆಂಗಳೂರು ಟು ಮೈಸೂರು", "ಬೆಂಗಳೂರು ಟು ಮೈಸೂರು"),
            ("ಟು ₹50", "ಟು ₹50"),
            ("9 ಟು 5", "9 ಟು 5"),
            ("Hello ನನಗೆ 2 peನಗಳು ಬೇಕಿತ್ತು", "Hello ನನಗೆ 2 peನಗಳು ಬೇಕಿತ್ತು"),
            ("Hello ನನಗೆ ಎರಡು pens ಬೇಕಿತ್ತು", "Hello ನನಗೆ 2 pens ಬೇಕಿತ್ತು"),
        ],
    )
    def test_contextual_alias_and_prose_preservation(
        self, itn: KannadaITN, input_text: str, expected: str
    ) -> None:
        """Verify proper names, English prepositions, and mixed-script prose remain unchanged."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="kn") == expected

    @pytest.mark.parametrize(
        "normalized_text",
        [
            "-5 ಡಿಗ್ರಿ",
            "ನಾನು 1998ರಲ್ಲಿ ಜನಿಸಿದೆ.",
            "1 ರಿಂದ 2",
            "1 km",
            "1.5",
            "₹200",
            "2025ರಲ್ಲಿ",
            "500 g",
            "1 L",
            "-2 km",
        ],
    )
    def test_normalization_idempotency(
        self, itn: KannadaITN, normalized_text: str
    ) -> None:
        """Verify that normalizing an already normalized text produces identical output."""
        once = itn.normalize(normalized_text)
        twice = itn.normalize(once)
        assert once == normalized_text
        assert twice == normalized_text
