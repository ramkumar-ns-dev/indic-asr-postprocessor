"""Regression and unit test suite for the optional currency formatting layer."""

import pytest
from indic_itn import (
    CurrencyFormatter,
    EnglishITN,
    HindiITN,
    KannadaITN,
    MarathiITN,
    OdiaITN,
    PipelineConfig,
    TamilITN,
    TeluguITN,
    auto_normalize_text,
    format_currency_amounts,
    normalize_text,
)


def test_original_reported_issue_two_stages() -> None:
    """Verify original reported Hindi case across both stages separately.

    Stage 1: Existing ITN output remains unformatted without separators.
    Stage 2: Standalone currency formatter adds the thousands separator.
    Stage 3: Opt-in PipelineConfig(format_currency=True) integrates seamlessly.
    """
    raw_spoken = "मुझे एक हज़ार रुपये चाहिए।"
    processor_default = HindiITN()

    # Stage 1: Default normalization enables currency formatting automatically
    stage1_output = processor_default.normalize(raw_spoken)
    assert stage1_output == "मुझे ₹1,000 चाहिए।"

    # Stage 2: Standalone currency formatter is idempotent on already-formatted output
    stage2_output = format_currency_amounts(stage1_output)
    assert stage2_output == "मुझे ₹1,000 चाहिए।"

    # Stage 3: Explicitly enabled config matches default
    processor_opt_in = HindiITN(config=PipelineConfig(format_currency=True))
    assert processor_opt_in.normalize(raw_spoken) == "मुझे ₹1,000 चाहिए।"

    # Stage 4: Explicitly disabled config opts out of formatting
    processor_disabled = HindiITN(config=PipelineConfig(format_currency=False))
    assert processor_disabled.normalize(raw_spoken) == "मुझे ₹1000 चाहिए।"


def test_indian_grouping_scales() -> None:
    """Verify Indian numbering grouping for thousands, lakhs, and crores."""
    # Thousands
    assert format_currency_amounts("₹1000") == "₹1,000"
    assert format_currency_amounts("₹10000") == "₹10,000"
    # Lakhs (1,00,000 and 10,00,000)
    assert format_currency_amounts("₹100000") == "₹1,00,000"
    assert format_currency_amounts("₹1000000") == "₹10,00,000"
    # Crores (1,00,00,000 and 10,00,00,000)
    assert format_currency_amounts("₹10000000") == "₹1,00,00,000"
    assert format_currency_amounts("₹100000000") == "₹10,00,00,000"
    # 100 Crores
    assert format_currency_amounts("₹1000000000") == "₹1,00,00,00,000"
    # Arbitrary large integer
    assert format_currency_amounts("₹1234567890") == "₹1,23,45,67,890"


def test_small_amounts_no_separator() -> None:
    """Verify amounts with 3 or fewer digits require no grouping separators."""
    assert format_currency_amounts("₹0") == "₹0"
    assert format_currency_amounts("₹5") == "₹5"
    assert format_currency_amounts("₹50") == "₹50"
    assert format_currency_amounts("₹250") == "₹250"
    assert format_currency_amounts("₹999") == "₹999"


def test_decimal_amounts() -> None:
    """Verify decimal precision and fractional parts are preserved exactly."""
    assert format_currency_amounts("₹12.50") == "₹12.50"
    assert format_currency_amounts("₹0.50") == "₹0.50"
    assert format_currency_amounts("₹1000.50") == "₹1,000.50"
    assert format_currency_amounts("₹100000.00") == "₹1,00,000.00"
    assert format_currency_amounts("₹10000000.75") == "₹1,00,00,000.75"
    assert format_currency_amounts("₹1000.5") == "₹1,000.5"
    assert format_currency_amounts("₹1000.12345") == "₹1,000.12345"


def test_negative_and_signed_amounts() -> None:
    """Verify negative and positive signs are preserved across formats."""
    # Leading sign
    assert format_currency_amounts("-₹1000") == "-₹1,000"
    assert format_currency_amounts("-₹100000") == "-₹1,00,000"
    assert format_currency_amounts("-₹12.50") == "-₹12.50"
    assert format_currency_amounts("+₹1000") == "+₹1,000"

    # Inner sign
    assert format_currency_amounts("₹-1000") == "₹-1,000"
    assert format_currency_amounts("₹-100000") == "₹-1,00,000"

    # Other symbols with sign
    assert format_currency_amounts("-$5000") == "-$5,000"
    assert format_currency_amounts("$-5000") == "$-5,000"
    assert format_currency_amounts("-€25000") == "-€25,000"


def test_already_grouped_amounts_and_idempotency() -> None:
    """Verify idempotency and preservation of already correctly grouped amounts."""
    assert format_currency_amounts("₹1,000") == "₹1,000"
    assert format_currency_amounts("₹10,000") == "₹10,000"
    assert format_currency_amounts("₹1,00,000") == "₹1,00,000"
    assert format_currency_amounts("₹10,00,000") == "₹10,00,000"
    assert format_currency_amounts("₹1,00,00,000") == "₹1,00,00,000"

    # Re-running the formatter multiple times must yield identical output
    sample = "खाते में ₹10000000 और ₹5000.50 जमा हैं।"
    first_pass = format_currency_amounts(sample)
    second_pass = format_currency_amounts(first_pass)
    third_pass = format_currency_amounts(second_pass)

    assert first_pass == "खाते में ₹1,00,00,000 और ₹5,000.50 जमा हैं।"
    assert second_pass == first_pass
    assert third_pass == first_pass


def test_international_grouping() -> None:
    """Verify international 3-digit grouping option."""
    assert format_currency_amounts("₹1000", grouping="international") == "₹1,000"
    assert format_currency_amounts("₹10000", grouping="international") == "₹10,000"
    assert format_currency_amounts("₹100000", grouping="international") == "₹100,000"
    assert format_currency_amounts("₹1000000", grouping="international") == "₹1,000,000"
    assert (
        format_currency_amounts("₹10000000", grouping="international") == "₹10,000,000"
    )
    assert format_currency_amounts("$1000000", grouping="international") == "$1,000,000"

    # Integration test with PipelineConfig
    itn = EnglishITN(
        config=PipelineConfig(format_currency=True, currency_grouping="international")
    )
    assert (
        itn.normalize("He transferred ten lakh rupees") == "He transferred ₹1,000,000"
    )


def test_multiple_amounts_in_one_sentence() -> None:
    """Verify sentences containing multiple distinct currency amounts."""
    text1 = "वह मुझे ₹2000 और ₹50000 देगा"
    assert format_currency_amounts(text1) == "वह मुझे ₹2,000 और ₹50,000 देगा"

    text2 = "भुगतान: ₹1000, ₹2500, तथा ₹10000000"
    assert format_currency_amounts(text2) == "भुगतान: ₹1,000, ₹2,500, तथा ₹1,00,00,000"


def test_currency_ranges_preservation() -> None:
    """Verify currency range boundaries are preserved and amounts formatted independently."""
    # Hyphen without spaces
    assert format_currency_amounts("₹1000-₹2000") == "₹1,000-₹2,000"
    # Hyphen with spaces
    assert format_currency_amounts("₹1000 - ₹2000") == "₹1,000 - ₹2,000"
    # Word 'to'
    assert format_currency_amounts("₹1000 to ₹2000") == "₹1,000 to ₹2,000"
    # Indic range word 'से'
    assert format_currency_amounts("₹1000 से ₹2000") == "₹1,000 से ₹2,000"
    # Slash separator
    assert format_currency_amounts("₹1000/₹2000") == "₹1,000/₹2,000"
    # En-dash separator
    assert format_currency_amounts("₹50000–₹100000") == "₹50,000–₹1,00,000"
    # Negative range
    assert format_currency_amounts("-₹1000 to -₹2000") == "-₹1,000 to -₹2,000"


def test_other_supported_symbols_and_codes() -> None:
    """Verify various currency symbols, codes, abbreviations, and suffix words."""
    # Symbols
    assert format_currency_amounts("$1000") == "$1,000"
    assert format_currency_amounts("€50000") == "€50,000"
    assert format_currency_amounts("£100000") == "£1,00,000"
    assert format_currency_amounts("¥10000") == "¥10,000"

    # Currency Codes & Abbreviations
    assert format_currency_amounts("INR 100000") == "INR 1,00,000"
    assert format_currency_amounts("USD 5000") == "USD 5,000"
    assert format_currency_amounts("EUR 25000") == "EUR 25,000"
    assert format_currency_amounts("Rs. 1000") == "Rs. 1,000"
    assert format_currency_amounts("Rs 1000") == "Rs 1,000"
    assert format_currency_amounts("Re. 1000") == "Re. 1,000"

    # Suffix words (used when currency_format='text' or in text expressions)
    assert format_currency_amounts("1000 rupees") == "1,000 rupees"
    assert format_currency_amounts("100000 rupees") == "1,00,000 rupees"
    assert format_currency_amounts("1000 रुपये") == "1,000 रुपये"
    assert format_currency_amounts("100000 INR") == "1,00,000 INR"
    assert format_currency_amounts("10000 dollars") == "10,000 dollars"


def test_non_currency_numbers_remain_untouched() -> None:
    """Verify non-currency numbers, phone numbers, years, dates, times, and measurements remain unchanged."""
    cases = [
        # Phone numbers
        "मेरा नंबर 9876543210 है।",
        "फ़ोन: +91 9876543210",
        "हेल्पलाइन 1800-111-222 पर कॉल करें।",
        # Years & Dates
        "साल 1998 में जन्म हुआ।",
        "2024-10-27 को बैठक है।",
        "15 अगस्त 1947 को स्वतंत्रता मिली।",
        # Times
        "समय 10:10 AM है।",
        "दोपहर 02:30 बजे मिलेंगे।",
        # Measurements & Units
        "तापमान 1000 डिग्री है।",
        "दूरी 1000 किमी है।",
        "वजन 5000 किग्रा है।",
        # Percentages
        "ब्याज दर 10% है।",
        "वृद्धि 1000% हुई।",
        # Identifiers, OTPs, PINs
        "COVID-19",
        "10-12",
        "OTP 123456 दर्ज करें।",
        "पिन कोड 560001 है।",
        "मॉडल A1000 उपलब्ध है।",
        "रेश्यो 1000:2000 है।",
        # Plain decimals without currency
        "मान 3.14159 है।",
        "स्कोर 1000.5 रहा।",
    ]
    for text in cases:
        assert format_currency_amounts(text) == text


def test_currency_formatter_class_api() -> None:
    """Verify CurrencyFormatter object-oriented interface and validation."""
    formatter_in = CurrencyFormatter()
    assert formatter_in.format("₹100000") == "₹1,00,000"

    formatter_intl = CurrencyFormatter(grouping="international")
    assert formatter_intl.format("₹100000") == "₹100,000"

    # Empty string handling
    assert formatter_in.format("") == ""
    assert format_currency_amounts("") == ""

    # Suffix symbols
    assert format_currency_amounts("1000₹") == "1,000₹"
    assert format_currency_amounts("1000 ₹") == "1,000 ₹"
    assert format_currency_amounts("50000$") == "50,000$"

    # Helper function tests
    from indic_itn.postprocessing.currency_formatter import (
        group_integer_digits,
        is_already_grouped,
    )

    assert not is_already_grouped("1000")
    assert is_already_grouped("1,00,000", grouping="indian", preserve_any_valid=False)
    assert not is_already_grouped(
        "1,00,000", grouping="international", preserve_any_valid=False
    )
    assert is_already_grouped(
        "100,000", grouping="international", preserve_any_valid=False
    )
    assert not is_already_grouped(
        "100,000", grouping="indian", preserve_any_valid=False
    )
    assert not is_already_grouped(
        "100,000", grouping="unknown", preserve_any_valid=False
    )

    with pytest.raises(ValueError, match="Unsupported grouping strategy"):
        group_integer_digits("1000", grouping="unsupported")

    # Invalid grouping raises ValueError
    with pytest.raises(ValueError, match="Unsupported grouping strategy"):
        CurrencyFormatter(grouping="unknown")

    with pytest.raises(ValueError, match="Unsupported grouping strategy"):
        format_currency_amounts("₹1000", grouping="invalid")


def test_enabled_vs_disabled_behavior_all_languages() -> None:
    """Verify all supported languages preserve existing output by default and format when enabled."""
    languages_and_samples: list[tuple[str, str, str, str]] = [
        # (lang, raw_text, expected_default, expected_formatted)
        (
            "hi",
            "मुझे एक हज़ार रुपये चाहिए।",
            "मुझे ₹1000 चाहिए।",
            "मुझे ₹1,000 चाहिए।",
        ),
        (
            "te",
            "నాకు వెయ్యి రూపాయలు కావాలి",
            "నాకు ₹1000 కావాలి",
            "నాకు ₹1,000 కావాలి",
        ),
        (
            "kn",
            "ಫೈವ್ ಹಂಡ್ರೆಡ್ ರೂಪೀಸ್",
            "₹500",
            "₹500",  # <= 3 digits unchanged
        ),
        (
            "ta",
            "இரண்டு நூறு ரூபாய்",
            "₹200",
            "₹200",  # <= 3 digits unchanged
        ),
        (
            "en",
            "I need two thousand rupees",
            "I need ₹2000",
            "I need ₹2,000",
        ),
        (
            "mr",
            "मला पाच लाख साठ हजार रुपये पाहिजे",
            "मला ₹560000 पाहिजे",
            "मला ₹5,60,000 पाहिजे",
        ),
        (
            "or",
            "ଦୁଇ ହଜାର ଟଙ୍କା",
            "₹2000",
            "₹2,000",
        ),
    ]

    for lang, raw, exp_def, exp_fmt in languages_and_samples:
        # Default normalization: now formats currency by default
        out_def = normalize_text(raw, language=lang)
        assert out_def == exp_fmt, f"Failed default for {lang}: {out_def} != {exp_fmt}"

        # Explicitly disabled: opts out of formatting, matches unformatted baseline
        out_disabled = normalize_text(
            raw, language=lang, config=PipelineConfig(format_currency=False)
        )
        assert (
            out_disabled == exp_def
        ), f"Failed disabled for {lang}: {out_disabled} != {exp_def}"

        # Explicitly enabled: matches default
        out_opt_in = normalize_text(
            raw, language=lang, config=PipelineConfig(format_currency=True)
        )
        assert (
            out_opt_in == exp_fmt
        ), f"Failed opt-in for {lang}: {out_opt_in} != {exp_fmt}"


def test_auto_normalize_text_integration() -> None:
    """Verify auto_normalize_text formats currency by default and supports opt-out."""
    raw = "मुझे एक हज़ार रुपये चाहिए।"
    assert auto_normalize_text(raw) == "मुझे ₹1,000 चाहिए।"
    assert (
        auto_normalize_text(raw, config=PipelineConfig(format_currency=False))
        == "मुझे ₹1000 चाहिए।"
    )
    assert (
        auto_normalize_text(raw, config=PipelineConfig(format_currency=True))
        == "मुझे ₹1,000 चाहिए।"
    )


def test_custom_mode_indic_itn_currency_formatting() -> None:
    """Verify custom component pipeline respects format_currency."""
    from indic_itn import IndicITN
    from indic_itn.rewriter import SimpleRewriter

    itn = IndicITN(
        lang="hi",
        rewriter=SimpleRewriter(),
        config=PipelineConfig(format_currency=True),
    )
    assert itn.normalize("वह मुझे दो सौ रुपये देगा") == "वह मुझे ₹200 देगा"
    assert itn.normalize("वह मुझे एक हजार रुपये देगा") == "वह मुझे ₹1,000 देगा"


def test_adversarial_token_boundaries_and_identifiers() -> None:
    """Verify adversarial identifiers, malformed symbols, and technical strings remain unchanged."""
    adversarial_cases = [
        # Identifiers and attached strings
        "model-1000",
        "COVID-19",
        "A1000",
        "item_1000",
        "var$1000",
        "DINR1000",
        "SPINNER1000",
        "USD1000ABC",
        "₹1000abc",
        "₹1000_id",
        "1000₹abc",
        "1000rupees_and_more",
        "1000INR123",
        # Technical formats & versions
        "v1.0.0",
        "IP 192.168.1.1",
        "10:10:00",
        "10:10 AM",
        # Duplicate/malformed symbols
        "$$1000",
        "₹₹1000",
        "1000₹₹",
        "₹",
        "₹-",
        "₹.",
        "₹..50",
        # Math & non-currency ranges
        "1000+2000",
        "1000*2000",
        "1000/2000",
        "1000-2000",
        # Measurements
        "1000 kg",
        "1000 km",
        "1000 m",
        "1000 ms",
        "1000 rpm",
        "1000 MB",
        "1000 GB",
        "1000%",
        # Phone numbers, OTPs, PINs, Dates
        "+91 9876543210",
        "1800-111-222",
        "9876543210",
        "560001",
        "123456",
        "2024-10-27",
        "15/08/1947",
    ]
    for case in adversarial_cases:
        assert (
            format_currency_amounts(case) == case
        ), f"Failed preserving adversarial case: {case!r}"


def test_backward_compatibility_and_defaults() -> None:
    """Verify default configurations, constructor backward compatibility, and single formatting invocation."""
    # Default configuration options: format_currency is True by default
    cfg = PipelineConfig()
    assert cfg.format_currency is True
    assert cfg.currency_grouping == "indian"

    # Default engine execution produces formatted currency amounts without config changes
    itn_hi = HindiITN()
    res_default = itn_hi.normalize("मुझे एक हज़ार रुपये चाहिए।")
    assert res_default == "मुझे ₹1,000 चाहिए।"

    # Opt-out is available by explicitly setting format_currency=False
    itn_opt_out = HindiITN(config=PipelineConfig(format_currency=False))
    res_opt_out = itn_opt_out.normalize("मुझे एक हज़ार रुपये चाहिए।")
    assert res_opt_out == "मुझे ₹1000 चाहिए।"

    # Explicit format_currency=True matches default behavior
    itn_opt = HindiITN(config=PipelineConfig(format_currency=True))
    res_opt = itn_opt.normalize("मुझे एक हज़ार रुपये चाहिए।")
    assert res_opt == "मुझे ₹1,000 चाहिए।"

    # Applying standalone formatter on already formatted result is strictly idempotent
    res_reapplied = format_currency_amounts(res_opt)
    assert res_reapplied == "मुझे ₹1,000 चाहिए।"


class TestHindiVoiceFlowIntegration:
    """Comprehensive end-to-end integration tests for Hindi voice conversation flows."""

    def test_hindi_voice_flow_reported_issue(self) -> None:
        """Verify the exact reported Hindi voice case across all configuration modes."""
        raw_text = "मुझे एक हज़ार रुपये चाहिए।"

        # 1. Default construction enables formatting automatically
        itn_default = HindiITN()
        assert itn_default.normalize(raw_text) == "मुझे ₹1,000 चाहिए।"

        # 2. Feature explicitly disabled (opt-out)
        itn_disabled = HindiITN(config=PipelineConfig(format_currency=False))
        assert itn_disabled.normalize(raw_text) == "मुझे ₹1000 चाहिए।"

        # 3. Feature enabled via PipelineConfig(format_currency=True)
        itn_opt_in = HindiITN(config=PipelineConfig(format_currency=True))
        assert itn_opt_in.normalize(raw_text) == "मुझे ₹1,000 चाहिए।"

        # 4. Feature enabled via PipelineConfig.for_voice_conversation()
        itn_voice = HindiITN(config=PipelineConfig.for_voice_conversation())
        assert itn_voice.normalize(raw_text) == "मुझे ₹1,000 चाहिए।"

    def test_hindi_voice_flow_larger_currency_amounts(self) -> None:
        """Verify lakhs, crores, and large currency amounts in spoken Hindi voice flow."""
        itn_default = HindiITN()
        itn_opt_out = HindiITN(config=PipelineConfig(format_currency=False))

        # Lakhs (1,00,000)
        lakh_spoken = "मुझे एक लाख रुपये चाहिए"
        assert itn_default.normalize(lakh_spoken) == "मुझे ₹1,00,000 चाहिए"
        assert itn_opt_out.normalize(lakh_spoken) == "मुझे ₹100000 चाहिए"

        # Five Lakhs Sixty Thousand (5,60,000)
        multi_lakh_spoken = "मुझे पांच लाख साठ हजार रुपये चाहिए"
        assert itn_default.normalize(multi_lakh_spoken) == "मुझे ₹5,60,000 चाहिए"
        assert itn_opt_out.normalize(multi_lakh_spoken) == "मुझे ₹560000 चाहिए"

        # Crores (1,00,00,000)
        crore_spoken = "मुझे एक करोड़ रुपये चाहिए"
        assert itn_default.normalize(crore_spoken) == "मुझे ₹1,00,00,000 चाहिए"
        assert itn_opt_out.normalize(crore_spoken) == "मुझे ₹10000000 चाहिए"

        # Ten Crores (10,00,00,000)
        ten_crore_spoken = "मुझे दस करोड़ रुपये चाहिए"
        assert itn_default.normalize(ten_crore_spoken) == "मुझे ₹10,00,00,000 चाहिए"
        assert itn_opt_out.normalize(ten_crore_spoken) == "मुझे ₹100000000 चाहिए"

        # Pre-existing numeric currency in text transcript
        assert itn_default.normalize("₹100000") == "₹1,00,000"
        assert itn_default.normalize("₹10000000") == "₹1,00,00,000"

    def test_hindi_voice_flow_non_currency_protection(self) -> None:
        """Verify non-currency entities remain strictly unchanged in voice conversation flow."""
        itn_default = HindiITN()

        # Phone numbers
        phone_spoken = "मेरा नंबर नौ आठ सात छह पाँच चार तीन दो एक शून्य है"
        assert itn_default.normalize(phone_spoken) == "मेरा नंबर 9876543210 है"

        # Years
        year_text = "साल 1998 में जन्म हुआ था"
        assert itn_default.normalize(year_text) == year_text

        # Dates
        date_spoken = "पंद्रह अगस्त 1947 को स्वतंत्रता मिली"
        assert itn_default.normalize(date_spoken) == "15 अगस्त 1947 को स्वतंत्रता मिली"

        # Times
        time_spoken = "बैठक शाम पाँच बजे है"
        assert itn_default.normalize(time_spoken) == "बैठक शाम 5:00 बजे है"

        # Measurements and units
        meas_text = "तापमान 45 डिग्री है"
        assert itn_default.normalize(meas_text) == meas_text

        # Alphanumeric identifiers and models
        model_text = "मॉडल A1000 उपलब्ध है"
        assert itn_default.normalize(model_text) == model_text

        # OTPs and PIN codes
        pin_text = "पिन कोड 560001 पर भेजें"
        assert itn_default.normalize(pin_text) == pin_text

    def test_hindi_voice_flow_all_entry_points(self) -> None:
        """Verify formatting applies exactly once across all library orchestrator entry points."""
        raw = "मुझे एक हज़ार रुपये चाहिए।"

        # 1. HindiITN default
        out_hi = HindiITN().normalize(raw)
        assert out_hi == "मुझे ₹1,000 चाहिए।"

        # 2. IndicITN with lang="hi"
        from indic_itn import IndicITN

        out_indic = IndicITN(lang="hi").normalize(raw)
        assert out_indic == "मुझे ₹1,000 चाहिए।"

        # 3. Functional normalize_text
        out_fn = normalize_text(raw, language="hi")
        assert out_fn == "मुझे ₹1,000 चाहिए।"

        # 4. auto_normalize_text
        out_auto = auto_normalize_text(raw)
        assert out_auto == "मुझे ₹1,000 चाहिए।"

        # 5. IndicITN custom pipeline mode
        from indic_itn.rewriter import SimpleRewriter

        out_custom = IndicITN(lang="hi", rewriter=SimpleRewriter()).normalize(raw)
        assert out_custom == "मुझे ₹1,000 चाहिए।"

    def test_language_isolation_and_invariance(self) -> None:
        """Verify default formatting and opt-out behavior across all languages."""
        # Default behavior: all languages format currency by default
        en = EnglishITN()
        assert en.config.format_currency is True
        assert en.normalize("I need two thousand rupees") == "I need ₹2,000"

        te = TeluguITN()
        assert te.config.format_currency is True
        assert te.normalize("నాకు వెయ్యి రూపాయలు కావాలి") == "నాకు ₹1,000 కావాలి"

        kn = KannadaITN()
        assert kn.config.format_currency is True
        assert kn.normalize("ಎರಡು ಸಾವಿರ ರೂಪಾಯಿ") == "₹2,000"

        ta = TamilITN()
        assert ta.config.format_currency is True
        assert ta.normalize("இரண்டு ஆயிரம் ரூபாய்") == "₹2,000"

        mr = MarathiITN()
        assert mr.config.format_currency is True
        assert mr.normalize("दोन हजार रुपये") == "₹2,000"

        odia = OdiaITN()
        assert odia.config.format_currency is True
        assert odia.normalize("ଦୁଇ ହଜାର ଟଙ୍କା") == "₹2,000"

        # Opt-out is universally respected across languages
        en_opt_out = EnglishITN(config=PipelineConfig(format_currency=False))
        assert en_opt_out.normalize("I need two thousand rupees") == "I need ₹2000"

        te_opt_out = TeluguITN(config=PipelineConfig(format_currency=False))
        assert te_opt_out.normalize("నాకు వెయ్యి రూపాయలు కావాలి") == "నాకు ₹1000 కావాలి"

        # Non-currency entities remain untouched across languages
        assert (
            en.normalize(
                "My number is nine eight seven six five four three two one zero"
            )
            == "My number is 9876543210"
        )
        assert (
            te.normalize("నా నంబర్ తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా")
            == "నా నంబర్ 9876543210"
        )
