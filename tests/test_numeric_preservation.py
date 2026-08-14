"""Comprehensive regression and invariant test suite for preserving existing English/ASCII numeric digits in multilingual ITN."""

import pytest
from indic_itn import (
    HindiITN,
    IndicITNEngine,
    KannadaITN,
    PipelineConfig,
    TamilITN,
    TeluguITN,
    normalize_text,
)

# ==============================================================================
# 1. Core Rule & Language Regression Tests (Section 22)
# ==============================================================================


def test_hindi_numeric_preservation() -> None:
    """Hindi regression tests for existing digits vs spoken numbers."""
    itn = HindiITN()

    # Existing phone digits unchanged
    assert itn.normalize("मेरा नंबर 9876543210 है") == "मेरा नंबर 9876543210 है"

    # Spoken numbers converted
    assert itn.normalize("मेरी उम्र twenty five साल है") == "मेरी उम्र 25 साल है"

    # Mixed in same sentence
    assert (
        itn.normalize("मेरा नंबर 9876543210 है और मेरी उम्र twenty five साल है")
        == "मेरा नंबर 9876543210 है और मेरी उम्र 25 साल है"
    )

    # Existing digit in age
    assert itn.normalize("मेरी उम्र 25 साल है") == "मेरी उम्र 25 साल है"


def test_tamil_numeric_preservation() -> None:
    """Tamil regression tests for existing digits vs spoken numbers."""
    itn = TamilITN()

    # Existing phone digits unchanged
    assert itn.normalize("என் போன் நம்பர் 9876543210") == "என் போன் நம்பர் 9876543210"
    assert (
        itn.normalize("என்னுடைய phone number 9876543210")
        == "என்னுடைய phone number 9876543210"
    )

    # Spoken numbers converted
    assert itn.normalize("எனக்கு twenty five வயது") == "எனக்கு 25 வயது"

    # Mixed in same sentence
    assert (
        itn.normalize("என் phone number 9876543210, என் வயது twenty five")
        == "என் phone number 9876543210, என் வயது 25"
    )

    # Existing digit in age
    assert itn.normalize("எனக்கு 25 வயது") == "எனக்கு 25 வயது"

    # Existing decimal with currency word preserved
    assert itn.normalize("விலை 99.99 ரூபாய்") == "விலை 99.99 ரூபாய்"


def test_telugu_numeric_preservation() -> None:
    """Telugu regression tests for existing digits vs spoken numbers."""
    itn = TeluguITN()

    # Existing phone digits unchanged
    assert itn.normalize("నా ఫోన్ నంబర్ 9876543210") == "నా ఫోన్ నంబర్ 9876543210"

    # Spoken numbers converted
    assert itn.normalize("నా వయస్సు twenty five సంవత్సరాలు") == "నా వయస్సు 25 సంవత్సరాలు"

    # Existing digit in age
    assert itn.normalize("నా వయస్సు 25 సంవత్సరాలు") == "నా వయస్సు 25 సంవత్సరాలు"


def test_kannada_numeric_preservation() -> None:
    """Kannada regression tests for existing digits vs spoken numbers."""
    itn = KannadaITN()

    # Existing phone digits unchanged
    assert itn.normalize("ನನ್ನ ಫೋನ್ ನಂಬರ್ 9876543210") == "ನನ್ನ ಫೋನ್ ನಂಬರ್ 9876543210"

    # Spoken numbers converted
    assert itn.normalize("ನನ್ನ ವಯಸ್ಸು twenty five ವರ್ಷ") == "ನನ್ನ ವಯಸ್ಸು 25 ವರ್ಷ"

    # Existing digit in age
    assert itn.normalize("ನನ್ನ ವಯಸ್ಸು 25 ವರ್ಷ") == "ನನ್ನ ವಯಸ್ಸು 25 ವರ್ಷ"


# ==============================================================================
# 2. Phone-Specific Regression Tests (Section 23)
# ==============================================================================


@pytest.mark.parametrize(
    ("input_text", "expected_text"),
    [
        ("phone 9876543210", "phone 9876543210"),
        ("phone +919876543210", "phone +919876543210"),
        ("phone 09876543210", "phone 09876543210"),
        ("phone 98765-43210", "phone 98765-43210"),
        ("phone 98765 43210", "phone 98765 43210"),
        ("என் phone 9876543210", "என் phone 9876543210"),
        ("मेरा phone 9876543210", "मेरा phone 9876543210"),
        ("నా phone 9876543210", "నా phone 9876543210"),
        ("ನನ್ನ phone 9876543210", "ನನ್ನ phone 9876543210"),
    ],
)
def test_phone_exact_digit_preservation(input_text: str, expected_text: str) -> None:
    """Every test must verify that existing phone digits remain EXACTLY unchanged."""
    assert normalize_text(input_text, language="hi") == expected_text
    assert normalize_text(input_text, language="ta") == expected_text
    assert normalize_text(input_text, language="te") == expected_text
    assert normalize_text(input_text, language="kn") == expected_text


# ==============================================================================
# 3. Numeric Entity Types (Decimals, Dates, Times, Percentages, Currencies, Plain Digits)
# ==============================================================================


def test_decimal_preservation() -> None:
    """Verify existing decimal expressions remain untouched."""
    for lang in ("hi", "ta", "te", "kn"):
        assert normalize_text("12.5", language=lang) == "12.5"
        assert normalize_text("12.50", language=lang) == "12.50"
        assert normalize_text("3.14", language=lang) == "3.14"
        assert normalize_text("99.99", language=lang) == "99.99"
        assert (
            normalize_text("price is 12.50 dollars", language=lang)
            == "price is 12.50 dollars"
        )


def test_date_preservation() -> None:
    """Verify existing date expressions remain untouched."""
    for lang in ("hi", "ta", "te", "kn"):
        assert (
            normalize_text("meeting 12/08/2026", language=lang) == "meeting 12/08/2026"
        )
        assert (
            normalize_text("meeting 12-08-2026", language=lang) == "meeting 12-08-2026"
        )
        assert (
            normalize_text("meeting 2026-08-12", language=lang) == "meeting 2026-08-12"
        )


def test_time_preservation() -> None:
    """Verify existing time expressions remain untouched."""
    for lang in ("hi", "ta", "te", "kn"):
        assert normalize_text("meeting 5:30", language=lang) == "meeting 5:30"
        assert normalize_text("meeting 05:30", language=lang) == "meeting 05:30"
        assert normalize_text("meeting 5:30 PM", language=lang) == "meeting 5:30 PM"
        assert normalize_text("meeting 17:30", language=lang) == "meeting 17:30"


def test_percentage_preservation() -> None:
    """Verify existing percentage expressions remain untouched."""
    for lang in ("hi", "ta", "te", "kn"):
        assert normalize_text("growth 25%", language=lang) == "growth 25%"
        assert normalize_text("growth 12.5%", language=lang) == "growth 12.5%"


def test_currency_preservation() -> None:
    """Verify existing currency expressions remain untouched."""
    for lang in ("hi", "ta", "te", "kn"):
        assert normalize_text("₹500", language=lang) == "₹500"
        assert normalize_text("Rs 500", language=lang) == "Rs 500"
        assert normalize_text("INR 500", language=lang) == "INR 500"
        assert normalize_text("$500", language=lang) == "$500"
        assert normalize_text("500 INR", language=lang) == "500 INR"


def test_leading_zero_and_codes_preservation() -> None:
    """Verify leading zeroes in codes/OTPs/PINs are not stripped (e.g. 007 -> 007)."""
    for lang in ("hi", "ta", "te", "kn"):
        assert normalize_text("007", language=lang) == "007"
        assert (
            normalize_text("my agent code is 007", language=lang)
            == "my agent code is 007"
        )
        assert normalize_text("pin 0123", language=lang) == "pin 0123"
        assert normalize_text("123", language=lang) == "123"
        assert normalize_text("12345", language=lang) == "12345"
        assert normalize_text("year 2026", language=lang) == "year 2026"


# ==============================================================================
# 4. Mixed Digit Sequences and Spoken Digits (Section 11)
# ==============================================================================


def test_mixed_digit_sequence_and_spoken_digits() -> None:
    """Handle cases where part of a phone entity is written and part is spoken."""
    text = "my number is 98765 four three two one zero"
    expected = "my number is 9876543210"
    assert normalize_text(text, language="hi") == expected


# ==============================================================================
# 5. Preservation Invariants (Section 24)
# ==============================================================================


@pytest.mark.parametrize(
    ("prefix", "existing_numeric", "suffix", "lang"),
    [
        ("मेरा फोन नंबर", "9876543210", "है", "hi"),
        ("என் போன்", "98765-43210", "நாளை", "ta"),
        ("నా ఖాతా", "12.50", "రూపాయలు", "te"),
        ("ನನ್ನ ಮೀಟಿಂಗ್", "12/08/2026", "ರಂದು", "kn"),
        ("the percentage is", "25%", "overall", "hi"),
        ("call", "+919876543210", "immediately", "ta"),
        ("scheduled for", "5:30 PM", "tomorrow", "te"),
        ("code is", "007", "confidential", "kn"),
    ],
)
def test_preservation_invariants(
    prefix: str, existing_numeric: str, suffix: str, lang: str
) -> None:
    """Enforce invariants: normalized_span == original_span, prefix and suffix unchanged."""
    engine = IndicITNEngine(lang=lang)
    full_text = f"{prefix} {existing_numeric} {suffix}"

    result = engine.normalize(full_text)

    # 1. Prefix unchanged
    assert result.startswith(prefix)
    # 2. Suffix unchanged
    assert result.endswith(suffix)
    # 3. Numeric span unchanged
    assert existing_numeric in result
    assert result == full_text


# ==============================================================================
# 6. Diagnostic Mode Tests (Section 26)
# ==============================================================================


def test_diagnostic_mode_output_structure() -> None:
    """Verify debug=True returns rich structured diagnostic info."""
    engine = IndicITNEngine(lang="ta")
    text = "என் phone number 9876543210, என் வயது twenty five"

    diag = engine.normalize(text, debug=True)

    assert isinstance(diag, dict)
    assert diag["original_text"] == text
    assert diag["original"] == text
    assert diag["final_text"] == "என் phone number 9876543210, என் வயது 25"
    assert diag["normalized_text"] == "என் phone number 9876543210, என் வயது 25"

    assert "tokens" in diag
    assert len(diag["tokens"]) > 0

    assert "detected_entities" in diag
    assert "protected_spans" in diag
    assert "normalized_spans" in diag

    # Check protected span properties
    protected_spans = diag["protected_spans"]
    assert len(protected_spans) >= 1
    assert any(
        s["text"] == "9876543210" and s["protected"] is True for s in protected_spans
    )

    # Check functional API debug=True
    func_diag = normalize_text(text, language="ta", debug=True)
    assert func_diag["final_text"] == "என் phone number 9876543210, என் வயது 25"


# ==============================================================================
# 7. Pipeline Configuration Toggles (Section 21)
# ==============================================================================


def test_pipeline_configuration_options() -> None:
    """Verify that preserve_* flags in PipelineConfig are respected."""
    # By default, all preserve flags are True
    cfg_default = PipelineConfig()
    assert cfg_default.preserve_existing_numbers is True
    assert cfg_default.preserve_phone_numbers is True
    assert cfg_default.preserve_dates is True
    assert cfg_default.preserve_times is True
    assert cfg_default.preserve_decimals is True
    assert cfg_default.preserve_percentages is True
    assert cfg_default.preserve_currency_numbers is True
