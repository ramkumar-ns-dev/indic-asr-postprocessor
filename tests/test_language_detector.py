"""Tests for standalone language detection and auto-normalization."""

from indic_itn import (
    IndicITN,
    LanguageDetectionResult,
    auto_normalize_text,
    detect_language,
    normalize_text,
)


def test_detect_language_hindi() -> None:
    """Test language detection on Hindi Devanagari text."""
    text = "पांच सौ रुपये"
    assert detect_language(text) == "hi"

    details = detect_language(text, return_details=True)
    assert isinstance(details, LanguageDetectionResult)
    assert details.language == "hi"
    assert details.script_name == "Devanagari"
    assert details.is_supported is True
    assert details.is_reliable is True
    assert details.confidence > 0.9


def test_detect_language_kannada() -> None:
    """Test language detection on Kannada text."""
    text = "ನೂರು ರೂಪಾಯಿ"
    assert detect_language(text) == "kn"

    details = detect_language(text, return_details=True)
    assert details.language == "kn"
    assert details.script_name == "Kannada"
    assert details.is_supported is True
    assert details.is_reliable is True


def test_detect_language_telugu() -> None:
    """Test language detection on Telugu text."""
    text = "రెండు వందల యాభై రూపాయలు"
    assert detect_language(text) == "te"

    details = detect_language(text, return_details=True)
    assert details.language == "te"
    assert details.script_name == "Telugu"
    assert details.is_supported is True
    assert details.is_reliable is True


def test_detect_language_tamil() -> None:
    """Test language detection on Tamil text."""
    text = "ஐந்து நூறு ரூபாய்"
    assert detect_language(text) == "ta"

    details = detect_language(text, return_details=True)
    assert details.language == "ta"
    assert details.script_name == "Tamil"
    assert details.is_supported is True
    assert details.is_reliable is True


def test_detect_language_mixed_script() -> None:
    """Test language detection on mixed Indic and Latin script text."""
    text = "ನನ್ನ phone number ಒಂಬತ್ತು ಎಂಟು"
    lang = detect_language(text)
    assert lang == "kn"

    details = detect_language(text, return_details=True)
    assert details.language == "kn"
    assert details.script_name == "Kannada"
    assert "kn" in details.script_counts
    assert "latin" in details.script_counts
    assert details.confidence < 1.0


def test_detect_language_empty_and_neutral() -> None:
    """Test language detection on empty strings and punctuation/numeric text."""
    assert detect_language("", default_lang="hi") == "hi"
    assert detect_language("", default_lang="kn") == "kn"

    details_empty = detect_language("", return_details=True)
    assert details_empty.language == "hi"
    assert details_empty.is_reliable is False
    assert details_empty.confidence == 0.0

    # Numeric only
    assert detect_language("12345 67890", default_lang="te") == "te"
    details_num = detect_language("12345", return_details=True)
    assert details_num.script_name == "Neutral"
    assert details_num.is_reliable is False


def test_detect_language_latin_only() -> None:
    """Test language detection fallback on pure Latin/English text."""
    text = "five hundred rupees"
    assert detect_language(text, default_lang="hi") == "hi"

    details = detect_language(text, return_details=True)
    assert details.script_name == "Latin"
    assert details.is_reliable is False
    assert "latin" in details.script_counts


def test_auto_normalize_text_hindi() -> None:
    """Test auto_normalize_text on Hindi input."""
    result = auto_normalize_text("पांच सौ रुपये")
    assert "500" in result or "₹" in result


def test_auto_normalize_text_kannada() -> None:
    """Test auto_normalize_text on Kannada input."""
    result = auto_normalize_text("ನೂರು ರೂಪಾಯಿ")
    assert "100" in result or "₹" in result


def test_auto_normalize_text_telugu() -> None:
    """Test auto_normalize_text on Telugu input."""
    result = auto_normalize_text("రెండు వందల రూపాయలు")
    assert "200" in result or "₹" in result


def test_auto_normalize_text_tamil() -> None:
    """Test auto_normalize_text on Tamil input."""
    result = auto_normalize_text("நூறு ரூபாய்")
    assert "100" in result or "₹" in result


def test_normalize_text_auto_parameter() -> None:
    """Test normalize_text with language='auto'."""
    result_hi = normalize_text("पांच सौ रुपये", language="auto")
    assert "500" in result_hi or "₹" in result_hi

    result_kn = normalize_text("ನೂರು ರೂಪಾಯಿ", language="auto")
    assert "100" in result_kn or "₹" in result_kn


def test_indic_itn_auto_mode() -> None:
    """Test IndicITN orchestrator initialized with lang='auto'."""
    itn = IndicITN(lang="auto")

    # Should dynamically normalize Hindi
    res_hi = itn.normalize("पांच सौ रुपये")
    assert "500" in res_hi or "₹" in res_hi

    # Should dynamically normalize Kannada
    res_kn = itn.normalize("ನೂರು ರೂಪಾಯಿ")
    assert "100" in res_kn or "₹" in res_kn


def test_indic_itn_class_methods() -> None:
    """Test class methods IndicITN.detect_language and IndicITN.auto_normalize."""
    assert IndicITN.detect_language("ನೂರು ರೂಪಾಯಿ") == "kn"

    res = IndicITN.auto_normalize("రెండు వందల రూపాయలు")
    assert "200" in res or "₹" in res
