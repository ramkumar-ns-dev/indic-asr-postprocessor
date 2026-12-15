"""Integration tests for English code-mixing across all Indic language ITN pipelines."""

from indic_itn import HindiITN, KannadaITN, OdiaITN, PunjabiITN, TamilITN, TeluguITN


def test_hindi_english_code_mixing() -> None:
    """Test HindiITN with code-mixed English inputs."""
    itn = HindiITN()

    # Currency with English words
    assert itn.normalize("पाँच lakh rupees") == "₹5,00,000"
    assert itn.normalize("500 rupees") == "₹500"
    assert itn.normalize("two hundred rupees") == "₹200"

    # Dates with English words / ordinals
    assert itn.normalize("25 December 2025") == "25 December 2025"
    assert itn.normalize("25th December 2025") == "25 December 2025"

    # Time with English AM/PM
    assert itn.normalize("10:30 am") == "10:30 am"
    assert itn.normalize("5:00 pm") == "5:00 pm"

    # Percentages & Decimals
    assert itn.normalize("50 percent") == "50%"
    assert itn.normalize("9 point 5") == "9.5"

    # Phone & OTP with English context
    assert itn.normalize("phone number 9876543210") == "phone number 9876543210"
    assert itn.normalize("otp 654321") == "otp 654321"


def test_tamil_english_code_mixing() -> None:
    """Test TamilITN with code-mixed English inputs."""
    itn = TamilITN()

    # Currency
    assert itn.normalize("500 rupees") == "₹500"
    assert itn.normalize("two hundred rupees") == "₹200"
    assert itn.normalize("ஐந்து lakh rupees") == "₹5,00,000"

    # Dates
    assert itn.normalize("25 December 2025") == "25 December 2025"

    # Time
    assert itn.normalize("5:30 pm") == "5:30 pm"

    # Percentage & Decimal
    assert itn.normalize("25 percent") == "25%"
    assert itn.normalize("3 point 14") == "3.14"

    # Phone & OTP
    assert (
        itn.normalize("phone number 9 8 7 6 5 4 3 2 1 0") == "phone number 9876543210"
    )
    assert itn.normalize("otp 6 5 4 3 2 1") == "otp 654321"


def test_telugu_english_code_mixing() -> None:
    """Test TeluguITN with code-mixed English inputs."""
    itn = TeluguITN()

    # Currency
    assert itn.normalize("500 rupees") == "₹500"
    assert itn.normalize("రెండు hundred rupees") == "₹200"

    # Dates
    assert itn.normalize("25th December 2025") == "25 December 2025"

    # Time
    assert itn.normalize("5:30 pm") == "5:30 pm"

    # Percentage & Decimal
    assert itn.normalize("50 percent") == "50%"
    assert itn.normalize("9 point 5") == "9.5"

    # Phone
    assert itn.normalize("mobile number 9876543210") == "mobile number 9876543210"


def test_kannada_english_code_mixing() -> None:
    """Test KannadaITN with code-mixed English inputs."""
    itn = KannadaITN()

    # Currency
    assert itn.normalize("500 rupees") == "₹500"
    assert itn.normalize("ಐದು hundred rupees") == "₹500"

    # Dates
    assert itn.normalize("25 December 2025") == "25 December 2025"

    # Time
    assert itn.normalize("5:00 pm") == "5:00 pm"

    # Percentage & Decimal
    assert itn.normalize("25 percent") == "25%"
    assert itn.normalize("3 point 14") == "3.14"

    # Phone & OTP
    assert itn.normalize("mobile number 9876543210") == "mobile number 9876543210"


def test_odia_english_code_mixing() -> None:
    """Test OdiaITN with code-mixed English inputs."""
    itn = OdiaITN()

    # Currency
    assert itn.normalize("500 rupees") == "₹500"
    assert itn.normalize("ଦୁଇ hundred rupees") == "₹200"

    # Dates
    assert itn.normalize("25 December 2025") == "25 December 2025"

    # Time
    assert itn.normalize("5:30 pm") == "5:30 pm"

    # Percentage & Decimal
    assert itn.normalize("25 percent") == "25%"
    assert itn.normalize("3 point 14") == "3.14"

    # Phone & OTP
    assert (
        itn.normalize("phone number 9 8 7 6 5 4 3 2 1 0") == "phone number 9876543210"
    )
    assert itn.normalize("otp 6 5 4 3 2 1") == "otp 654321"
    assert itn.normalize("mobile number 9876543210") == "mobile number 9876543210"


def test_punjabi_english_code_mixing() -> None:
    """Test PunjabiITN with code-mixed English inputs."""
    itn = PunjabiITN()

    # Currency
    assert itn.normalize("500 rupees") == "₹500"
    assert itn.normalize("ਦੋ hundred rupees") == "₹200"
    assert itn.normalize("ਪੰਜ lakh rupees") == "₹5,00,000"

    # Dates
    assert itn.normalize("25 December 2025") == "25 December 2025"

    # Time
    assert itn.normalize("5:30 pm") == "5:30 pm"

    # Percentage & Decimal
    assert itn.normalize("25 percent") == "25%"
    assert itn.normalize("3 point 14") == "3.14"

    # Phone & OTP
    assert (
        itn.normalize("phone number 9 8 7 6 5 4 3 2 1 0") == "phone number 9876543210"
    )
    assert itn.normalize("otp 6 5 4 3 2 1") == "otp 654321"
    assert itn.normalize("mobile number 9876543210") == "mobile number 9876543210"
