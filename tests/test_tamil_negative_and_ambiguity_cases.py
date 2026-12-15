"""Comprehensive test suite for Tamil Negative, Ambiguity, and Invariant Cases.

Covers:
- Category B & D Ambiguity: Disambiguation of non-additive sequences such as
  'நைன்ட்டி நைன்ட்டி 2004' -> '90 90 2004' (preserves separate numeric tokens
  without accidental addition or year corruption).
- Incompatible tens preservation (e.g. நாற்பது ஐம்பது -> 40 50).
- Numeric sequences, OTPs, PINs, and phone numbers.
- Ranges and mathematical expressions (e.g. ஒன்று முதல் பத்து வரை, -100).
- Ordinary Tamil prose preservation (no unintended normalization, preserving 'ஒரு').
- Property-based invariants: Idempotency (normalize(normalize(x)) == normalize(x)).
"""

import pytest
from indic_itn import TamilITN


@pytest.fixture
def itn() -> TamilITN:
    """Fixture providing a TamilITN normalizer."""
    return TamilITN()


class TestAmbiguityAndNonComposition:
    """Disambiguation of complex, repeated, or non-additive sequences."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # The reported ambiguity case: consecutive tens followed by a 4-digit number
            ("நைன்ட்டி நைன்ட்டி 2004", "90 90 2004"),
            ("நைன்ட்டி நைன்ட்டி", "90 90"),
            ("நாற்பது ஐம்பது", "40 50"),
            ("எழுபது எண்பது", "70 80"),
            ("ஐம்பது அறுபது", "50 60"),
            ("முப்பது நாற்பது", "30 40"),
            ("அறுபது எழுபது", "60 70"),
            ("எண்பது தொண்ணூறு", "80 90"),
        ],
    )
    def test_incompatible_tens_preservation(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test preservation of incompatible tens sequences."""
        assert itn.normalize(input_text) == expected


class TestNumericSequencesPhoneOtpPin:
    """Sequences of single digits, OTPs, PINs, and phone numbers."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("என் மொபைல் எண் 9876543210", "என் மொபைல் எண் 9876543210"),
            ("+91 9876543210", "+91 9876543210"),
            ("1800-111-222", "1800-111-222"),
            ("ஹெல்ப்லைன் 1800200300", "ஹெல்ப்லைன் 1800200300"),
            ("OTP 123456", "OTP 123456"),
            ("PIN 560001", "PIN 560001"),
            ("ஓடிபி 654321", "ஓடிபி 654321"),
            ("பின் 560001", "பின் 560001"),
            ("உங்கள் ஓடிபி 789012", "உங்கள் ஓடிபி 789012"),
            ("பின்கோடு 600001", "பின்கோடு 600001"),
            ("ஓடிபி எண் ஒன்று இரண்டு மூன்று நான்கு ஐந்து ஆறு", "ஓடிபி எண் 123456"),
            (
                "ஒன்பது எட்டு ஏழு ஆறு ஐந்து நான்கு மூன்று இரண்டு ஒன்று பூஜ்யம்",
                "9876543210",
            ),
            ("1 2 3 4 5", "12345"),
            ("ஒன்று இரண்டு மூன்று நான்கு ஐந்து", "12345"),
        ],
    )
    def test_phone_otp_pin_sequences(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test numeric sequences, phones, PINs, and OTPs."""
        assert itn.normalize(input_text) == expected


class TestRangesAndMathematicalExpressions:
    """Ranges, signed numbers, and mathematical operators."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ஒன்று முதல் பத்து வரை", "1 முதல் 10 வரை"),
            ("இருபது முதல் முப்பது வரை", "20 முதல் 30 வரை"),
            ("100-200", "100-200"),
            ("10 to 20", "10 to 20"),
            ("-100", "-100"),
            ("-25", "-25"),
            ("மைனஸ் ஐந்து", "-5"),
            ("மைனஸ் இருபது", "-20"),
            ("100 + 200", "100 + 200"),
            ("100 / 2", "100 / 2"),
            ("100 x 50", "100 x 50"),
            ("50 * 2", "50 * 2"),
        ],
    )
    def test_ranges_and_math(
        self, itn: TamilITN, input_text: str, expected: str
    ) -> None:
        """Test ranges and mathematical expressions."""
        assert itn.normalize(input_text) == expected


class TestOrdinaryProsePreservation:
    """Ordinary Tamil sentences without numbers or where words must not become numbers."""

    @pytest.mark.parametrize(
        "prose",
        [
            "வணக்கம்",
            "இது ஒரு எளிய வாக்கியம்.",
            "அவர் நேற்று சென்னை சென்றார்.",
            "தமிழ் வாழ்க.",
            "இன்று நல்ல நாள்.",
            "நாளை காலை மழை பெய்யும்.",
            "பள்ளி விடுமுறை அறிவிக்கப்பட்டது.",
            "செயற்கை நுண்ணறிவு வளர்ச்சி பெற்று வருகிறது.",
            "அவள் ஒரு அழகிய மலரைப் பார்த்தாள்.",
            "நூலகத்தில் பல நூல்கள் உள்ளன.",
            "அவர் ஒரு மருத்துவர்.",
            "நாம் அனைவரும் மனிதர்கள்.",
            "புத்தகம் மேசையின் மீது உள்ளது.",
            # Potentially conflicting words in ordinary prose that must NOT normalize
            "முதலாம் உலகப் போர்",
            "போர் நடந்தது",
            "நீல வான்",
            "வான் மழை பொழிந்தது",
            "விளக்கின் திரி",
            "தென் சென்னை",
            "தென் இந்தியா",
            "பிறந்தநாள் பார்ட்டி",
            "நண்பர்களுடன் பார்ட்டி",
        ],
    )
    def test_ordinary_prose_untouched(self, itn: TamilITN, prose: str) -> None:
        """Test ordinary prose remains untouched."""
        assert itn.normalize(prose) == prose


class TestIdempotency:
    """Property-based invariant: normalize(normalize(x)) == normalize(x)."""

    @pytest.mark.parametrize(
        "sample",
        [
            "இருபத்தஞ்சி",
            "முப்பத்தஞ்சு",
            "நாற்பத்தஞ்சி",
            "ஐம்பத்தஞ்சி",
            "அறுபத்தஞ்சி",
            "நூற்றி 50",
            "இரநூத்தி 50",
            "இரநூத்தி 49",
            "ஆயிரத்தி தொள்ளாயிரத்தி தொண்ணூற்றி 6",
            "ட்வெண்ட்டி 7",
            "தேர்ட்டி 1",
            "தேர்ட்டி 5",
            "தேர்ட்டி 63",
            "நைன்ட்டி 5",
            "நைன்ட்டி நைன்ட்டி 2004",
            "ஆயிரத்து தொள்ளாயிரத்து தொண்ணூற்று ஆறு",
            "இரண்டாயிரத்து நான்கு",
            "இரண்டாயிரத்து இருபத்தாறு",
            "15 ஆகஸ்ட் 1947",
            "ஜனவரி 26 1950",
            "காலை 5:30",
            "மாலை 10:15",
            "2 மணி நேரம்",
            "ஒரு லட்சம் ரூபாய்",
            "₹100000",
            "ஒன்றரை லட்சம்",
            "10%",
            "என் மொபைல் எண் 9876543210",
            "OTP 123456",
            "இது ஒரு எளிய வாக்கியம்.",
        ],
    )
    def test_normalization_idempotency(self, itn: TamilITN, sample: str) -> None:
        """Test normalization idempotency."""
        first_pass = itn.normalize(sample)
        second_pass = itn.normalize(first_pass)
        assert second_pass == first_pass
