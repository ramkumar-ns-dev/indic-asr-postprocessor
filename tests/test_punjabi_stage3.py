"""Comprehensive Stage 3 hardening and edge-case test suite for Punjabi ITN."""

import pytest
from indic_itn import PunjabiITN


@pytest.fixture(scope="module")
def itn() -> PunjabiITN:
    """Fixture providing a PunjabiITN normalizer."""
    return PunjabiITN()


class TestDialectalAndVariantNumbers:
    """Test Punjabi spelling variants and non-transparent compound numbers."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Variants for 19, 29, 39, 49, 59, 69, 79, 89, 99
            ("ਉੱਨੀ", "19"),
            ("ਉਨੀ", "19"),
            ("ਉਣੱਤੀ", "29"),
            ("ਉਨੱਤੀ", "29"),
            ("ਉਣਤਾਲੀ", "39"),
            ("ਉਨਤਾਲੀ", "39"),
            ("ਉਣੰਜਾ", "49"),
            ("ਉਨੰਜਾ", "49"),
            ("ਉਣਾਹਠ", "59"),
            ("ਉਨਾਹਠ", "59"),
            ("ਉਣੱਤਰ", "69"),
            ("ਉਨੱਤਰ", "69"),
            ("ਉਣਾਸੀ", "79"),
            ("ਉਨਾਸੀ", "79"),
            ("ਉਣਾਨਵੇਂ", "89"),
            ("ਉਨਾਨਵੇਂ", "89"),
            ("ਨੜਿੰਨਵੇਂ", "99"),
            ("ਨੜਿਨਵੇਂ", "99"),
            # Zero variants
            ("ਸਿਫ਼ਰ", "0"),
            ("ਸਿਫਰ", "0"),
            ("ਜ਼ੀਰੋ", "0"),
            # Multiplier variants
            ("ਇੱਕ ਸੌ", "100"),
            ("ਇੱਕ ਸੋ", "100"),
            ("ਇੱਕ ਹਜ਼ਾਰ", "1000"),
            ("ਇੱਕ ਹਜਾਰ", "1000"),
            ("ਇੱਕ ਲੱਖ", "100000"),
            ("ਇੱਕ ਲਖ", "100000"),
            ("ਇੱਕ ਕਰੋੜ", "10000000"),
            ("ਇੱਕ ਕ੍ਰੋੜ", "10000000"),
        ],
    )
    def test_spelling_variants(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization across Gurmukhi spelling variants and dialectal forms."""
        assert itn.normalize(input_text) == expected


class TestScaledFractionsHardening:
    """Test complex scaled fractions in Punjabi."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ਡੇਢ ਸੌ", "150"),
            ("ਢਾਈ ਸੌ", "250"),
            ("ਸਵਾ ਸੌ", "125"),
            ("ਸਾਢੇ ਤਿੰਨ ਸੌ", "350"),
            ("ਸਾਢੇ ਚਾਰ ਸੌ", "450"),
            ("ਸਾਢੇ ਪੰਜ ਸੌ", "550"),
            ("ਡੇਢ ਹਜ਼ਾਰ", "1500"),
            ("ਢਾਈ ਹਜ਼ਾਰ", "2500"),
            ("ਸਵਾ ਦੋ ਹਜ਼ਾਰ", "2250"),
            ("ਡੇਢ ਲੱਖ", "150000"),
            ("ਢਾਈ ਲੱਖ", "250000"),
            ("ਡੇਢ ਕਰੋੜ", "15000000"),
            ("ਢਾਈ ਕਰੋੜ", "25000000"),
            ("ਪੌਣੇ ਦੋ ਸੌ", "175"),
        ],
    )
    def test_scaled_fractions(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization of scaled fractions with hundred, thousand, lakh, and crore."""
        assert itn.normalize(input_text) == expected


class TestSpokenYearsHardening:
    """Test spoken year patterns in Punjabi including ASR hybrid artifacts."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ਉੱਨੀ ਸੌ ਸੰਤਾਲੀ", "1947"),
            ("ਉਨੀ ਸੌ ਪੰਜਾਹ", "1950"),
            ("ਉੱਨੀ ਸੌ ਬਿਆਸੀ", "1982"),
            ("ਉੱਨੀ ਸੌ ਚੁਰਾਨਵੇਂ", "1994"),
            ("ਉੱਨੀ ਸੌ ਨੜਿੰਨਵੇਂ", "1999"),
            ("ਦੋ ਹਜ਼ਾਰ", "2000"),
            ("ਦੋ ਹਜ਼ਾਰ ਇੱਕ", "2001"),
            ("ਦੋ ਹਜ਼ਾਰ ਚਾਰ", "2004"),
            ("ਦੋ ਹਜ਼ਾਰ ਦਸ", "2010"),
            ("ਦੋ ਹਜ਼ਾਰ ਵੀਹ", "2020"),
            ("ਦੋ ਹਜ਼ਾਰ ਚੌਵੀ", "2024"),
            ("ਦੋ ਹਜ਼ਾਰ ਛੱਬੀ", "2026"),
            # Hybrid ASR 1000 + 900 patterns
            ("1000 ਨੌਂ ਸੌ ਸੰਤਾਲੀ", "1947"),
            ("1000 ਨੌਂ ਸੌ ਪੰਜਾਹ", "1950"),
            ("2000 ਚਾਰ", "2004"),
            ("2000 ਚੌਵੀ", "2024"),
        ],
    )
    def test_spoken_years(
        self, itn: PunjabiITN, input_text: str, expected: str
    ) -> None:
        """Verify normalization of spoken year expressions and hybrid digit patterns."""
        assert itn.normalize(input_text) == expected


class TestIdempotency:
    """Verify that normalize(normalize(text)) == normalize(text)."""

    @pytest.mark.parametrize(
        "text",
        [
            "ਮੇਰੇ ਕੋਲ 5 ਕਿਤਾਬਾਂ ਹਨ",
            "ਉਹ 1947 ਵਿੱਚ ਆਇਆ ਸੀ",
            "ਮੁੱਲ ₹500 ਹੈ",
            "ਦੂਰੀ 10 km ਹੈ",
            "ਸਵੇਰੇ 8:00 ਵਜੇ ਮਿਲਦੇ ਹਾਂ",
            "ਤਾਪਮਾਨ -5°C ਹੈ",
            "ਮੈਂ ਇੱਕ ਕੁੜੀ ਹਾਂ।",
            "ਇੱਕ-ਇੱਕ ਕਰਕੇ ਆਓ",
            "ਇੱਕ ਨਾ ਇੱਕ ਦਿਨ ਸਭ ਠੀਕ ਹੋਵੇਗਾ",
            "5 ਤੋਂ 10 ਕਿਲੋਮੀਟਰ",
        ],
    )
    def test_normalization_idempotency(self, itn: PunjabiITN, text: str) -> None:
        """Verify that normalizing already normalized text produces identical output."""
        first = itn.normalize(text)
        second = itn.normalize(first)
        assert first == second
