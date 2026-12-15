"""Comprehensive test suite for English Numbers Transcribed in Tamil Script (Phonetic Aliases).

Covers:
- Category B1 reported failures (ட்வெண்ட்டி 7, தேர்ட்டி 1, தேர்ட்டி 5, தேர்ட்டி 63, நைன்ட்டி 5).
- English phonetic units (0-19) in Tamil script.
- English phonetic tens and candidate ASR variants (20, 30, 40, 50, 60, 70, 80, 90).
- English phonetic multipliers (hundred, thousand, lakh, crore, million, billion).
- English phonetic compound numbers (e.g. ட்வென்டி ஃபைவ் -> 25).
- English phonetic tens combined with Arabic digits (e.g. ட்வெண்ட்டி 7 -> 27).
- English phonetic numbers combined with scales and multipliers.
- Realistic contextual sentence integration.
"""

import pytest
from indic_itn import TamilITN


@pytest.fixture
def itn() -> TamilITN:
    """Fixture providing a TamilITN normalizer."""
    return TamilITN()


class TestReportedCategoryBFailures:
    """Explicit regression coverage for reported Category B1 failures."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ட்வெண்ட்டி 7", "27"),
            ("தேர்ட்டி 1", "31"),
            ("தேர்ட்டி 5", "35"),
            ("தேர்ட்டி 63", "93"),
            ("நைன்ட்டி 5", "95"),
        ],
    )
    def test_reported_category_b_cases(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test normalization of reported Category B cases."""
        assert itn.normalize(input_text) == expected


class TestEnglishPhoneticUnits:
    """Units 0 through 19 transcribed phonetically in Tamil script."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ஜீரோ", "0"),
            ("சீரோ", "0"),
            ("ஒன்", "1"),
            ("வன்", "1"),
            ("டூ", "2"),
            ("த்ரீ", "3"),
            ("ஃபோர்", "4"),
            ("ஃபைவ்", "5"),
            ("சிக்ஸ்", "6"),
            ("செவன்", "7"),
            ("எயிட்", "8"),
            ("எய்ட்", "8"),
            ("நைன்", "9"),
            ("டென்", "10"),
            ("லெவன்", "11"),
            ("டுவெல்வ்", "12"),
            ("ட்வெல்வ்", "12"),
            ("தெர்ட்டீன்", "13"),
            ("திர்ட்டீன்", "13"),
            ("ஃபோர்ட்டீன்", "14"),
            ("பார்ட்டீன்", "14"),
            ("ஃபிஃப்டீன்", "15"),
            ("பிப்டீன்", "15"),
            ("சிக்ஸ்டீன்", "16"),
            ("செவன்ட்டீன்", "17"),
            ("எய்ட்டீன்", "18"),
            ("நைன்ட்டீன்", "19"),
        ],
    )
    def test_phonetic_units(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test phonetic unit normalizations."""
        assert itn.normalize(input_text) == expected


class TestEnglishPhoneticTensAliases:
    """Tens and candidate ASR variants for English numbers in Tamil script."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Twenty variants
            ("ட்வென்டி", "20"),
            ("ட்வெண்டி", "20"),
            ("ட்வென்ட்டி", "20"),
            ("ட்வெண்ட்டி", "20"),
            # Thirty variants
            ("தர்ட்டி", "30"),
            ("தேர்ட்டி", "30"),
            # Forty variants
            ("ஃபோர்ட்டி", "40"),
            ("போர்ட்டி", "40"),
            ("ஃபார்ட்டி", "40"),
            # Fifty variants
            ("ஃபிஃப்டி", "50"),
            ("ஃபிப்டி", "50"),
            # Sixty variants
            ("சிக்ஸ்டி", "60"),
            # Seventy variants
            ("செவன்டி", "70"),
            ("செவன்ட்டி", "70"),
            # Eighty variants
            ("எய்ட்டி", "80"),
            ("எய்டி", "80"),
            # Ninety variants
            ("நைன்ட்டி", "90"),
            ("நைன்டி", "90"),
        ],
    )
    def test_phonetic_tens_aliases(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test phonetic tens aliases."""
        assert itn.normalize(input_text) == expected


class TestEnglishPhoneticMultipliers:
    """Multipliers and scale words transcribed phonetically in Tamil script."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ஹண்ட்ரட்", "100"),
            ("தௌசண்ட்", "1000"),
            ("லாக்", "100000"),
            ("க்ரோர்", "10000000"),
            ("மில்லியன்", "1000000"),
            ("பில்லியன்", "1000000000"),
        ],
    )
    def test_phonetic_multipliers(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test phonetic multipliers."""
        assert itn.normalize(input_text) == expected


class TestPhoneticCompoundNumbers:
    """Compound numbers composed of phonetic tens + units."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ட்வென்டி ஒன்", "21"),
            ("ட்வென்டி டூ", "22"),
            ("ட்வென்டி த்ரீ", "23"),
            ("ட்வென்டி ஃபோர்", "24"),
            ("ட்வென்டி ஃபைவ்", "25"),
            ("ட்வெண்ட்டி சிக்ஸ்", "26"),
            ("ட்வெண்ட்டி செவன்", "27"),
            ("ட்வெண்டி எயிட்", "28"),
            ("ட்வென்ட்டி நைன்", "29"),
            ("தேர்ட்டி ஒன்", "31"),
            ("தேர்ட்டி டூ", "32"),
            ("தேர்ட்டி த்ரீ", "33"),
            ("தேர்ட்டி ஃபோர்", "34"),
            ("தேர்ட்டி ஃபைவ்", "35"),
            ("தர்ட்டி சிக்ஸ்", "36"),
            ("ஃபார்ட்டி ஒன்", "41"),
            ("ஃபார்ட்டி டூ", "42"),
            ("போர்ட்டி த்ரீ", "43"),
            ("ஃபோர்ட்டி ஃபைவ்", "45"),
            ("ஃபிஃப்டி ஒன்", "51"),
            ("ஃபிப்டி சிக்ஸ்", "56"),
            ("சிக்ஸ்டி செவன்", "67"),
            ("செவன்ட்டி எயிட்", "78"),
            ("எய்ட்டி நைன்", "89"),
            ("நைன்ட்டி நைன்", "99"),
        ],
    )
    def test_phonetic_compound_words(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test phonetic compound words."""
        assert itn.normalize(input_text) == expected


class TestPhoneticMixedWithDigits:
    """Phonetic tens combined directly with Arabic numerals."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ட்வெண்ட்டி 1", "21"),
            ("ட்வெண்ட்டி 2", "22"),
            ("ட்வெண்ட்டி 7", "27"),
            ("ட்வென்டி 8", "28"),
            ("தேர்ட்டி 1", "31"),
            ("தேர்ட்டி 3", "33"),
            ("தேர்ட்டி 5", "35"),
            ("தேர்ட்டி 63", "93"),
            ("ஃபார்ட்டி 2", "42"),
            ("போர்ட்டி 4", "44"),
            ("ஃபிஃப்டி 5", "55"),
            ("ஃபிப்டி 6", "56"),
            ("சிக்ஸ்டி 7", "67"),
            ("செவன்ட்டி 8", "78"),
            ("எய்ட்டி 9", "89"),
            ("நைன்ட்டி 1", "91"),
            ("நைன்ட்டி 5", "95"),
            ("நைன்ட்டி 9", "99"),
        ],
    )
    def test_phonetic_mixed_digits(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test phonetic words mixed with digits."""
        assert itn.normalize(input_text) == expected


class TestPhoneticLargeNumbersAndScales:
    """Phonetic units/tens combined with phonetic scales and multipliers."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ஒன் ஹண்ட்ரட்", "100"),
            ("டூ ஹண்ட்ரட்", "200"),
            ("ஃபைவ் ஹண்ட்ரட்", "500"),
            ("ஒன் தௌசண்ட்", "1000"),
            ("டூ தௌசண்ட்", "2000"),
            ("டென் தௌசண்ட்", "10000"),
            ("ஃபைவ் லாக்", "500000"),
            ("டூ க்ரோர்", "20000000"),
            ("ஒன் மில்லியன்", "1000000"),
            ("டென் மில்லியன்", "10000000"),
            ("ஒன் பில்லியன்", "1000000000"),
            ("ஒன் ஹண்ட்ரட் ட்வென்டி ஃபைவ்", "125"),
            ("டூ தௌசண்ட் ட்வென்டி ஃபைவ்", "2025"),
            ("twenty five", "25"),
            ("two thousand", "2000"),
        ],
    )
    def test_phonetic_large_numbers(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test phonetic large numbers and scales."""
        assert itn.normalize(input_text) == expected


class TestPhoneticSententialContext:
    """Realistic sentences containing phonetic English numbers."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            (
                "அவரிடம் ட்வெண்ட்டி 7 புத்தகங்கள் உள்ளன.",
                "அவரிடம் 27 புத்தகங்கள் உள்ளன.",
            ),
            ("அங்கே தேர்ட்டி 5 மாணவர்கள் இருந்தனர்.", "அங்கே 35 மாணவர்கள் இருந்தனர்."),
            (
                "எனக்கு நைன்ட்டி 5 மதிப்பெண்கள் கிடைத்தன.",
                "எனக்கு 95 மதிப்பெண்கள் கிடைத்தன.",
            ),
            ("கட்டணம் ஃபைவ் ஹண்ட்ரட் ரூபாய் ஆகும்.", "கட்டணம் ₹500 ஆகும்."),
            ("அவர் டூ தௌசண்ட் ரூபாய் செலுத்தினார்.", "அவர் ₹2,000 செலுத்தினார்."),
            (
                "அங்கு டென் மில்லியன் மக்கள் வசிக்கின்றனர்.",
                "அங்கு 10000000 மக்கள் வசிக்கின்றனர்.",
            ),
            (
                "இந்த அறையில் ஃபோர்ட்டி டூ நாற்காலிகள் உள்ளன.",
                "இந்த அறையில் 42 நாற்காலிகள் உள்ளன.",
            ),
            ("பயணம் ஒன் ஹண்ட்ரட் கிலோமீட்டர் தூரம்.", "பயணம் 100 கிலோமீட்டர் தூரம்."),
        ],
    )
    def test_phonetic_sentential_context(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test phonetic numbers in sentential context."""
        assert itn.normalize(input_text) == expected
