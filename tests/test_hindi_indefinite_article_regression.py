"""Focused regression test suite for Hindi indefinite article vs numeric quantity normalization.

Verifies:
1. Prevention of spurious numeric translation ('a 1 girl') by retaining Hindi 'एक'
   for indefinite article usage in copular predicate contexts.
2. Acceptance tests for 'मैं 1 लड़की हूँ।' and 'मैं एक लड़की हूँ।' producing 'मैं एक लड़की हूँ।'.
3. Preservation of genuine numeric quantities across all required test sentences.
4. Correctness of plural nouns, cardinals, currency, phone numbers, and dates.
5. Invariance across all public API entry points (HindiITN, IndicITNEngine, normalize_text, auto_normalize_text).
"""

import pytest
from indic_itn import HindiITN, IndicITNEngine, auto_normalize_text, normalize_text


class TestRequiredAcceptance:
    """Acceptance tests specified in Section A of the bug report."""

    @pytest.fixture
    def itn(self) -> HindiITN:
        """Fixture providing HindiITN instance."""
        return HindiITN()

    @pytest.mark.parametrize(
        ("input_text", "expected_output"),
        [
            ("मैं 1 लड़की हूँ।", "मैं एक लड़की हूँ।"),
            ("मैं एक लड़की हूँ।", "मैं एक लड़की हूँ।"),
            # Variations with alternate spelling / punctuation
            ("मैं 1 लड़की हूँ", "मैं एक लड़की हूँ"),
            ("मैं एक लड़की हूँ", "मैं एक लड़की हूँ"),
            ("मैं 1 लड़की हूं।", "मैं एक लड़की हूं।"),
            ("मैं एक लड़की हूं।", "मैं एक लड़की हूं।"),
            # Masculine singular noun
            ("मैं 1 लड़का हूँ।", "मैं एक लड़का हूँ।"),
            ("मैं एक लड़का हूँ।", "मैं एक लड़का हूँ।"),
            ("मैं 1 लड़का हूं।", "मैं एक लड़का हूं।"),
            ("मैं एक लड़का हूं।", "मैं एक लड़का हूं।"),
            # Third-person singular copular sentences
            ("वह 1 लड़की है।", "वह एक लड़की है।"),
            ("वह एक लड़की है।", "वह एक लड़की है।"),
            ("वह 1 लड़का है।", "वह एक लड़का है।"),
            ("वह एक लड़का है।", "वह एक लड़का है।"),
            # With focus / emphatic particles
            ("मैं भी 1 लड़की हूँ।", "मैं भी एक लड़की हूँ।"),
            ("मैं भी एक लड़की हूँ।", "मैं भी एक लड़की हूँ।"),
            # Negated copula
            ("मैं 1 लड़की नहीं हूँ।", "मैं एक लड़की नहीं हूँ।"),
            ("मैं एक लड़की नहीं हूँ।", "मैं एक लड़की नहीं हूँ।"),
            # Compound sentence
            (
                "मेरा नाम सीता है और मैं 1 लड़की हूँ।",
                "मेरा नाम सीता है और मैं एक लड़की हूँ।",
            ),
        ],
    )
    def test_acceptance_cases(
        self, itn: HindiITN, input_text: str, expected_output: str
    ) -> None:
        """Verify Hindi output is normalized to 'एक' to ensure English MT produces 'I am a girl.'."""
        assert itn.normalize(input_text) == expected_output


class TestNumericQuantityPreservation:
    """Verification of Section B: actual numeric quantities must remain numeric."""

    @pytest.fixture
    def itn(self) -> HindiITN:
        """Fixture providing HindiITN instance."""
        return HindiITN()

    @pytest.mark.parametrize(
        ("input_text", "expected_output"),
        [
            ("मेरे पास 1 किताब है।", "मेरे पास 1 किताब है।"),
            ("मेरे पास 1 कार है।", "मेरे पास 1 कार है।"),
            ("मुझे 1 किलो चावल चाहिए।", "मुझे 1 किलो चावल चाहिए।"),
            ("1 लड़की और 2 लड़के आए।", "1 लड़की और 2 लड़के आए।"),
            ("1 रुपये का अंतर है।", "₹1 का अंतर है।"),
            # Spoken numeric quantities should also normalize to numeric digits
            ("मेरे पास एक किताब है।", "मेरे पास 1 किताब है।"),
            ("मेरे पास एक कार है।", "मेरे पास 1 कार है।"),
            ("मुझे एक किलो चावल चाहिए।", "मुझे 1 किलो चावल चाहिए।"),
            ("एक लड़की और दो लड़के आए।", "1 लड़की और 2 लड़के आए।"),
            ("एक रुपये का अंतर है।", "₹1 का अंतर है।"),
        ],
    )
    def test_numeric_quantities_preserved(
        self, itn: HindiITN, input_text: str, expected_output: str
    ) -> None:
        """Verify meaningful numeric counts and measurements are strictly preserved."""
        assert itn.normalize(input_text) == expected_output


class TestOtherHindiContexts:
    """Verification of Section C: standard Hindi normalization and plurals remain stable."""

    @pytest.fixture
    def itn(self) -> HindiITN:
        """Fixture providing HindiITN instance."""
        return HindiITN()

    def test_scale_numbers_normalized(self, itn: HindiITN) -> None:
        """Confirm 'एक' before scales correctly normalizes to numbers."""
        assert itn.normalize("एक सौ") == "100"
        assert itn.normalize("एक हजार") == "1000"
        assert itn.normalize("एक लाख") == "100000"
        assert itn.normalize("एक करोड़") == "10000000"

    def test_cardinal_positions(self, itn: HindiITN) -> None:
        """Confirm 'एक' as ordinal or position index normalizes to digits."""
        assert itn.normalize("कक्षा एक") == "कक्षा 1"
        assert itn.normalize("पेज एक") == "पेज 1"
        assert itn.normalize("कमरा नंबर एक") == "कमरा नंबर 1"

    def test_plural_nouns_unchanged(self, itn: HindiITN) -> None:
        """Confirm plural nouns are preserved and not corrupted."""
        assert itn.normalize("तीन किताबें") == "3 किताबें"
        assert itn.normalize("पाँच लड़कियाँ आईं") == "5 लड़कियाँ आईं"
        assert itn.normalize("दस लड़के") == "10 लड़के"

    def test_existing_pipeline_entities(self, itn: HindiITN) -> None:
        """Confirm phone numbers, currencies, and dates continue to normalize properly."""
        assert (
            itn.normalize("मेरा नंबर नौ आठ सात छह पाँच चार तीन दो एक शून्य है")
            == "मेरा नंबर 9876543210 है"
        )
        assert itn.normalize("दो सौ रुपये") == "₹200"
        assert itn.normalize("पच्चीस प्रतिशत") == "25%"
        assert itn.normalize("नौ दशमलव पाँच") == "9.5"

    def test_api_parity(self) -> None:
        """Confirm all entry points behave identically on the reported scenario."""
        text = "मैं 1 लड़की हूँ।"
        expected = "मैं एक लड़की हूँ।"

        assert HindiITN().normalize(text) == expected
        assert IndicITNEngine(lang="hi").normalize(text) == expected
        assert normalize_text(text, language="hi") == expected
        assert auto_normalize_text(text) == expected

    def test_diagnostics_mode(self) -> None:
        """Confirm diagnostics mode returns 'मैं एक लड़की हूँ।' in final_text and normalized_text."""
        engine = IndicITNEngine(lang="hi")
        res = engine.normalize("मैं 1 लड़की हूँ।", return_entities=True)
        assert res["normalized_text"] == "मैं एक लड़की हूँ।"
        assert res["final_text"] == "मैं एक लड़की हूँ।"
