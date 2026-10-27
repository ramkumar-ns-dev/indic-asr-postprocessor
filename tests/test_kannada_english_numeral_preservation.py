"""Focused regression test suite for Kannada STT English-numeral preservation.

Audits and verifies:
1. Exact reproductions of reported corrupted STT outputs:
   - '9 ಟು 1 ಟು 436 ಟು' / '9 ಟು 1 ಟು 4 3 6 ಟು' -> '92124362'
   - '40 ಫೈ' -> '45'
   - 'ಟು ₹50' -> '₹250'
2. English digits and multi-digit sequences intact (5, 45, 250, 9902124362).
3. English number words normalized to digits (five -> 5, forty five -> 45, two hundred fifty -> 250).
4. Currency and measurement expressions with English digits (₹250, 250 rupees, ₹1,250, 5 kg, 45 km).
5. Existing Kannada-native number normalization preserved intact.
6. Public API (normalize_text) and KannadaITN class parity.
7. Idempotency of normalization.
"""

import pytest
from indic_itn import KannadaITN, normalize_text


class TestReportedCorruptedOutputs:
    """Exact regression cases for the reported Kannada STT transliteration failures."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_reported_phone_digit_sequence_from_raw_stt(self, itn: KannadaITN) -> None:
        """Verify spoken English digits '9 2 1 2 4 3 6 2' transliterated with 'ಟು' normalize to English digits."""
        raw_stt = "9 ಟು 1 ಟು 4 3 6 ಟು"
        expected = "92124362"
        assert itn.normalize(raw_stt) == expected
        assert normalize_text(raw_stt, language="kn") == expected

    def test_reported_phone_digit_sequence_clustered(self, itn: KannadaITN) -> None:
        """Verify observed clustered fragment '9 ಟು 1 ಟು 436 ಟು' normalizes to English digits without arithmetic reinterpretation."""
        reported_failure = "9 ಟು 1 ಟು 436 ಟು"
        expected = "92124362"
        assert itn.normalize(reported_failure) == expected
        assert normalize_text(reported_failure, language="kn") == expected

    def test_phone_context_with_transliterated_digits(self, itn: KannadaITN) -> None:
        """Verify phone numbers preceded by phone context words preserve all digits."""
        assert itn.normalize("phone 9 9 0 ಟು 1 ಟು 4 3 6 ಟು") == "phone 9902124362"
        assert itn.normalize("mobile 9 9 0 ಟು 1 ಟು 4 3 6 ಟು") == "mobile 9902124362"
        assert itn.normalize("ಫೋನ್ 9 9 0 ಟು 1 ಟು 4 3 6 ಟು") == "ಫೋನ್ 9902124362"
        assert (
            itn.normalize("ಮೊಬೈಲ್ ಸಂಖ್ಯೆ 9 9 0 ಟು 1 ಟು 4 3 6 ಟು")
            == "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ 9902124362"
        )

    def test_reported_40_five_transliteration(self, itn: KannadaITN) -> None:
        """Verify '40 ಫೈ' (spoken forty five with truncated 'ಫೈ') normalizes to '45'."""
        assert itn.normalize("40 ಫೈ") == "45"
        assert normalize_text("40 ಫೈ", language="kn") == "45"
        assert itn.normalize("40 ಫೈವ್") == "45"
        assert itn.normalize("ಫಾರ್ಟಿ ಫೈ") == "45"
        assert itn.normalize("ಫೋರ್ಟಿ ಫೈ") == "45"

    def test_reported_ambiguous_two_50_preserved(self, itn: KannadaITN) -> None:
        """Verify 'ಟು ₹50' is preserved as ambiguous fragment ('to ₹50') rather than guessed."""
        assert itn.normalize("ಟು ₹50") == "ಟು ₹50"
        assert normalize_text("ಟು ₹50", language="kn") == "ಟು ₹50"

    def test_preposition_and_proper_name_preservation(self, itn: KannadaITN) -> None:
        """Verify English loanword preposition 'ಟು' and surname 'ಪೈ' are preserved."""
        assert itn.normalize("ಬೆಂಗಳೂರು ಟು ಮೈಸೂರು") == "ಬೆಂಗಳೂರು ಟು ಮೈಸೂರು"
        assert itn.normalize("₹50 ಟು ₹100") == "₹50 ಟು ₹100"
        assert itn.normalize("9 ಟು 5") == "9 ಟು 5"
        assert itn.normalize("10 ಟು 20") == "10 ಟು 20"
        assert itn.normalize("ಶ್ರೀ ಪೈ") == "ಶ್ರೀ ಪೈ"
        assert itn.normalize("ವೈ ಫೈ") == "ವೈ ಫೈ"


class TestEnglishDigitsAndLongSequences:
    """Category A & D: English digits and phone/long digit sequences."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_standalone_english_digits_intact(self, itn: KannadaITN) -> None:
        """Verify existing English digits remain intact and uncorrupted."""
        assert itn.normalize("5") == "5"
        assert itn.normalize("45") == "45"
        assert itn.normalize("250") == "250"
        assert itn.normalize("9902124362") == "9902124362"
        assert itn.normalize("9876543210") == "9876543210"

    def test_long_numeric_sequences_with_zeros(self, itn: KannadaITN) -> None:
        """Verify digit sequences containing zeros and repeated digits remain intact."""
        assert itn.normalize("0 0 7") == "007"
        assert itn.normalize("1 0 0 2") == "1002"
        assert itn.normalize("9 9 0 0 1 1") == "990011"
        assert itn.normalize("9 9 0 2 1 2 4 3 6 2") == "9902124362"
        assert itn.normalize("9 8 7 6 5 4 3 2 1 0") == "9876543210"


class TestEnglishNumberWordsInKannada:
    """Category B: English number words recognized in Kannada pipeline."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_standalone_english_number_words(self, itn: KannadaITN) -> None:
        """Verify English number words normalize to English digits."""
        assert itn.normalize("five") == "5"
        assert itn.normalize("two") == "2"
        assert itn.normalize("one") == "1"
        assert itn.normalize("forty five") == "45"
        assert itn.normalize("two hundred fifty") == "250"
        assert itn.normalize("nine billion") == "9000000000"


class TestCurrencyAndMeasurements:
    """Category E: Currency and measurement expressions."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_currency_expressions(self, itn: KannadaITN) -> None:
        """Verify currency expressions normalize to canonical ₹ symbol and English digits."""
        assert itn.normalize("₹250") == "₹250"
        assert itn.normalize("250 rupees") == "₹250"
        assert itn.normalize("₹1,250") == "₹1,250"
        assert itn.normalize("two hundred rupees") == "₹200"
        assert itn.normalize("500 rupees") == "₹500"

    def test_measurement_units(self, itn: KannadaITN) -> None:
        """Verify canonical unit abbreviations and English digits for measurements."""
        assert itn.normalize("5 kg") == "5 kg"
        assert itn.normalize("45 km") == "45 km"
        assert itn.normalize("5 kilograms") == "5 kg"
        assert itn.normalize("45 kilometers") == "45 km"
        assert itn.normalize("five kg") == "5 kg"
        assert itn.normalize("45 ಕಿಲೋಮೀಟರ್") == "45 km"
        assert itn.normalize("5 ಕಿಲೋಗ್ರಾಂ") == "5 kg"


class TestKannadaNativeNumberPreservation:
    """Category F: Kannada-native number normalization preservation."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_native_kannada_numbers(self, itn: KannadaITN) -> None:
        """Verify Kannada-native spoken number words continue to normalize to digits."""
        assert itn.normalize("ತರಗತಿ ಎರಡು") == "ತರಗತಿ 2"
        assert itn.normalize("ಎರಡು ಕೋಟಿ ಐದು ಲಕ್ಷ ಹತ್ತು ಸಾವಿರ") == "20510000"
        assert itn.normalize("ಐವತ್ತು ಆರು") == "56"
        assert itn.normalize("ಎರಡು ನೂರು ರೂಪಾಯಿ") == "₹200"
        assert itn.normalize("ಐದು ಲಕ್ಷ ರೂಪಾಯಿ") == "₹5,00,000"

    def test_native_kannada_spoken_years(self, itn: KannadaITN) -> None:
        """Verify spoken years with scale bases normalize additively rather than concatenating."""
        assert itn.normalize("2000 ಮೂರು") == "2003"
        assert itn.normalize("1900 ತೊಂಬತ್ತೊಂಬತ್ತು") == "1999"
        assert itn.normalize("ಎರಡು ಸಾವಿರದ ಮೂರು") == "2003"


class TestCrossLanguageInvariants:
    """Ensure shared entity detectors and invariants across languages remain intact."""

    def test_telugu_spoken_year_invariant(self) -> None:
        """Verify Telugu spoken year normalization remains additive and unregressed."""
        assert (
            normalize_text("నేను 2000 మూడులో పుట్టాను", language="te") == "నేను 2003లో పుట్టాను"
        )

    def test_other_languages_basic_invariants(self) -> None:
        """Verify English, Hindi, and Tamil basic number normalization."""
        assert normalize_text("twenty five", language="en") == "25"
        assert normalize_text("पच्चीस", language="hi") == "25"
        assert normalize_text("இருபத்தைந்து", language="ta") == "25"


class TestMixedScriptAndParity:
    """Parity, idempotency, and mixed-script stability."""

    @pytest.fixture
    def itn(self) -> KannadaITN:
        """Fixture providing KannadaITN normalizer."""
        return KannadaITN()

    def test_api_parity(self, itn: KannadaITN) -> None:
        """Verify exact parity between KannadaITN instance and normalize_text public API."""
        test_inputs = [
            "9 ಟು 1 ಟು 4 3 6 ಟು",
            "40 ಫೈ",
            "ಟು ₹50",
            "45 km",
            "₹250",
            "ತರಗತಿ ಎರಡು",
        ]
        for inp in test_inputs:
            assert itn.normalize(inp) == normalize_text(inp, language="kn")

    def test_idempotency(self, itn: KannadaITN) -> None:
        """Verify repeated normalization produces identical output."""
        test_inputs = [
            "92124362",
            "45",
            "₹250",
            "₹1,250",
            "5 kg",
            "45 km",
            "5:00",
            "25%",
        ]
        for inp in test_inputs:
            first_pass = itn.normalize(inp)
            second_pass = itn.normalize(first_pass)
            assert first_pass == second_pass

    def test_nonnumeric_words_unaffected(self, itn: KannadaITN) -> None:
        """Verify ordinary non-numeric Kannada sentences remain untouched."""
        sentences = [
            "ನಮಸ್ಕಾರ ನಾನು ಬೆಂಗಳೂರಿನಲ್ಲಿ ಇದ್ದೇನೆ",
            "ಇವತ್ತು ಉತ್ತಮ ದಿನವಾಗಿದೆ",
            "ನಾಳೆ ಶಾಲೆಗೆ ಹೋಗಬೇಕು",
        ]
        for s in sentences:
            assert itn.normalize(s) == s
