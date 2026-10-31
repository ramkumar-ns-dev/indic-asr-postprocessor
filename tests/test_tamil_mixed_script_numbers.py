"""Comprehensive test suite for Tamil and Mixed-Script Number Expressions.

Covers:
- Category C: Tamil numbers mixed with Arabic numerals (e.g. இருபது 5 -> 25).
- Mixed Tamil-English cross-script expressions (e.g. இரண்டு hundred -> 200).
- Category G: Decimals (e.g. இரண்டு புள்ளி ஐந்து -> 2.5).
- Fractions (e.g. அரை -> 1/2, ஒன்றரை -> 1.5, அரை லட்சம் -> 50000).
- Percentages (e.g. பத்து சதவீதம் -> 10%, டென் பெர்சென்ட் -> 10%).
- Currency formatting with Indian comma grouping (e.g. ஒரு லட்சம் ரூபாய் -> ₹1,00,000).
- Measurements and units (e.g. ஐந்து கிலோ -> 5 கிலோ, 50 GB -> 50 GB).
"""

import pytest
from indic_itn import TamilITN


@pytest.fixture
def itn() -> TamilITN:
    """Fixture providing a TamilITN normalizer."""
    return TamilITN()


class TestMixedTamilDigits:
    """Tamil number words mixed directly with Arabic numerals."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("இருபது 5", "25"),
            ("முப்பது 7", "37"),
            ("நூற்றி 50", "150"),
            ("இருநூறு 25", "225"),
            ("ட்வெண்ட்டி 5", "25"),
            ("தேர்ட்டி 63", "93"),
            ("10 ஆயிரம்", "10000"),
            ("25 லட்சம்", "2500000"),
            ("5 கோடி", "50000000"),
            ("இரண்டாயிரத்து 4", "2004"),
            ("ஆயிரத்து தொள்ளாயிரத்து 96", "1996"),
            ("19 நூற்று 96", "1996"),
        ],
    )
    def test_mixed_tamil_digits(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test Tamil words mixed with digits."""
        assert itn.normalize(input_text) == expected


class TestMixedTamilEnglishCrossScript:
    """Tamil words combined with English words in Latin script."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("இரண்டு hundred", "200"),
            ("five நூறு", "500"),
            ("two thousand", "2000"),
            ("three lakh", "300000"),
            ("four crore", "40000000"),
            ("ten million", "10000000"),
            ("twenty five", "25"),
            ("one hundred", "100"),
            ("fifty six", "56"),
        ],
    )
    def test_mixed_cross_script(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test mixed cross-script words."""
        assert itn.normalize(input_text) == expected


class TestDecimals:
    """Decimals in spoken Tamil and cross-script English."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("பூஜ்ஜியம் புள்ளி ஐந்து", "0.5"),
            ("இரண்டு புள்ளி ஐந்து", "2.5"),
            ("பத்து புள்ளி இருபத்தைந்து", "10.25"),
            ("மூன்று புள்ளி ஒன்று நான்கு", "3.14"),
            ("ஐந்து புள்ளி ஐந்து", "5.5"),
            ("டூ பாயிண்ட் ஃபைவ்", "2.5"),
            ("zero point five", "0.5"),
            ("0.75", "0.75"),
            ("-2.5", "-2.5"),
            ("10.5", "10.5"),
            ("3.14159", "3.14159"),
        ],
    )
    def test_decimals(self, itn: TamilITN, input_text: str, expected: str) -> None:
        """Test decimal normalizations."""
        assert itn.normalize(input_text) == expected


class TestFractions:
    """Tamil and English fractional expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("அரை", "1/2"),
            ("கால்", "1/4"),
            ("முக்கால்", "3/4"),
            ("ஒன்றரை", "1.5"),
            ("இரண்டரை", "2.5"),
            ("மூன்றரை", "3.5"),
            ("one half", "1/2"),
            ("one quarter", "1/4"),
            ("three quarters", "3/4"),
            ("அரை லட்சம்", "50000"),
            ("ஒன்றரை லட்சம்", "150000"),
            ("ஒன்றரை கோடி", "15000000"),
        ],
    )
    def test_fractions(self, itn: TamilITN, input_text: str, expected: str) -> None:
        """Test fraction normalizations."""
        assert itn.normalize(input_text) == expected


class TestPercentages:
    """Percentages in Tamil and phonetic English."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("பத்து சதவீதம்", "10%"),
            ("இருபத்தைந்து சதவீதம்", "25%"),
            ("50 சதவீதம்", "50%"),
            ("75 சதவீதம்", "75%"),
            ("நூறு சதவீதம்", "100%"),
            ("0 சதவீதம்", "0%"),
            ("டென் பெர்சென்ட்", "10%"),
            ("ஐம்பது பெர்செண்ட்", "50%"),
            ("10%", "10%"),
            ("25.5%", "25.5%"),
        ],
    )
    def test_percentages(self, itn: TamilITN, input_text: str, expected: str) -> None:
        """Test percentage normalizations."""
        assert itn.normalize(input_text) == expected


class TestCurrency:
    """Currency expressions and Indian numbering format."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("இருநூறு ரூபாய்", "₹200"),
            ("ஆயிரம் ரூபாய்", "₹1,000"),
            ("ஐந்தாயிரம் ரூபாய்", "₹5,000"),
            ("பத்தாயிரம் ரூபாய்", "₹10,000"),
            ("ஒரு லட்சம் ரூபாய்", "₹1,00,000"),
            ("பத்து லட்சம் ரூபாய்", "₹10,00,000"),
            ("ஒரு கோடி ரூபாய்", "₹1,00,00,000"),
            ("₹1000", "₹1,000"),
            ("₹100000", "₹1,00,000"),
            ("₹10000000", "₹1,00,00,000"),
            ("ஃபைவ் ஹண்ட்ரட் ரூபீஸ்", "₹500"),
            ("500 ரூபாய்", "₹500"),
            ("1000 ரூபாய்", "₹1,000"),
            ("100000 ரூபாய்", "₹1,00,000"),
        ],
    )
    def test_currency(self, itn: TamilITN, input_text: str, expected: str) -> None:
        """Test currency formatting."""
        assert itn.normalize(input_text) == expected


class TestMeasurements:
    """Measurements and technical units."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ஐந்து கிலோ", "5 கிலோ"),
            ("பத்து கிலோமீட்டர்", "10 கிலோமீட்டர்"),
            ("நூறு மீட்டர்", "100 மீட்டர்"),
            ("நாற்பத்தைந்து டிகிரி", "45 டிகிரி"),
            ("இருபது லிட்டர்", "20 லிட்டர்"),
            ("ஐம்பது கிராம்", "50 கிராம்"),
            ("முப்பது மில்லிமீட்டர்", "30 மில்லிமீட்டர்"),
            ("இருபத்தைந்து சென்டிமீட்டர்", "25 சென்டிமீட்டர்"),
            ("five kg", "5 kg"),
            ("ten km", "10 km"),
            ("1000 MB", "1000 MB"),
            ("50 GB", "50 GB"),
            ("5 kg", "5 kg"),
            ("10 km", "10 km"),
        ],
    )
    def test_measurements(self, itn: TamilITN, input_text: str, expected: str) -> None:
        """Test measurement normalizations."""
        assert itn.normalize(input_text) == expected
