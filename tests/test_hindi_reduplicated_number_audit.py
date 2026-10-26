"""Comprehensive regression test suite for Hindi ITN reduplicated number expressions.

Audits and verifies:
1. Reproduction of the 3 reported sentences preserving reduplicated expressions.
2. Repeated Hindi number words from 1 through 4 (and beyond).
3. Repeated expressions followed by 'करके'.
4. Repeated expressions before nouns.
5. Repeated expressions inside longer sentences.
6. Existing standalone numbers 11 and 22.
7. Hindi number words 'ग्यारह' and 'बाईस'.
8. Negative numbers and signed ranges.
9. Arithmetic expressions and binary subtraction.
10. Dates, phone numbers, and hyphenated identifiers.
11. Genuine numeric ranges (confirming hyphenated normalization is NOT suppressed).
12. Idempotency across all supported inputs.
13. Public API parity (HindiITN, IndicITNEngine, normalize_text, auto_normalize_text).
"""

import pytest
from indic_itn import HindiITN, IndicITNEngine, auto_normalize_text, normalize_text


class TestHindiReduplicatedReproductionCases:
    """Reproduction tests for the three reported Hindi voice conversation sentences."""

    @pytest.fixture
    def itn(self) -> HindiITN:
        """Fixture providing HindiITN normalizer."""
        return HindiITN()

    def test_reproduction_case_1_karke(self, itn: HindiITN) -> None:
        """Verify: 'मैंने एक-एक करके हर इंसान से बातचीत करी।' is preserved textually."""
        input_text = "मैंने एक-एक करके हर इंसान से बातचीत करी।"
        expected = "मैंने एक-एक करके हर इंसान से बातचीत करी।"
        assert itn.normalize(input_text) == expected

    def test_reproduction_case_2_noun_context(self, itn: HindiITN) -> None:
        """Verify: 'मैंने एक-एक बच्चे को चॉकलेट दी।' preserves 'एक-एक'."""
        input_text = "मैंने एक-एक बच्चे को चॉकलेट दी।"
        expected = "मैंने एक-एक बच्चे को चॉकलेट दी।"
        assert itn.normalize(input_text) == expected

    def test_reproduction_case_3_mixed_quantities(self, itn: HindiITN) -> None:
        """Verify: 'मैंने दो-दो चॉकलेट हर एक बच्चे को दीं।' preserves 'दो-दो' while normalizing 'एक'."""
        input_text = "मैंने दो-दो चॉकलेट हर एक बच्चे को दीं।"
        expected = "मैंने दो-दो चॉकलेट हर 1 बच्चे को दीं।"
        assert itn.normalize(input_text) == expected


class TestHindiRepeatedNumberWords:
    """Test repeated Hindi number words from one through four and beyond."""

    @pytest.fixture
    def itn(self) -> HindiITN:
        """Fixture providing HindiITN normalizer."""
        return HindiITN()

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("एक-एक", "एक-एक"),
            ("दो-दो", "दो-दो"),
            ("तीन-तीन", "तीन-तीन"),
            ("चार-चार", "चार-चार"),
            ("पाँच-पाँच", "पाँच-पाँच"),
            ("पांच-पांच", "पांच-पांच"),
            ("दस-दस", "दस-दस"),
            ("सौ-सौ", "सौ-सौ"),
            ("हजार-हजार", "हजार-हजार"),
            # With spacing around hyphen
            ("एक - एक", "एक - एक"),
            ("दो - दो", "दो - दो"),
            # Multiple repetitions
            ("एक-एक-एक", "एक-एक-एक"),
            ("दो-दो-दो", "दो-दो-दो"),
        ],
    )
    def test_standalone_reduplicated_words(
        self, itn: HindiITN, input_text: str, expected: str
    ) -> None:
        """Verify standalone reduplicated number words remain textual."""
        assert itn.normalize(input_text) == expected


class TestHindiReduplicatedInContext:
    """Test reduplicated number expressions in various contextual surroundings."""

    @pytest.fixture
    def itn(self) -> HindiITN:
        """Fixture providing HindiITN normalizer."""
        return HindiITN()

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Followed by करके
            ("एक-एक करके", "एक-एक करके"),
            ("दो-दो करके", "दो-दो करके"),
            ("तीन-तीन करके", "तीन-तीन करके"),
            ("चार-चार करके", "चार-चार करके"),
            # Before nouns
            ("एक-एक बच्चे को", "एक-एक बच्चे को"),
            ("दो-दो चॉकलेट", "दो-दो चॉकलेट"),
            ("तीन-तीन किताबें", "तीन-तीन किताबें"),
            ("चार-चार सेब", "चार-चार सेब"),
            # Inside sentences
            (
                "कक्षा में दो-दो छात्र बैठे थे।",
                "कक्षा में दो-दो छात्र बैठे थे।",
            ),
            (
                "उसने मुझे तीन-तीन बार फोन किया।",
                "उसने मुझे तीन-तीन बार फोन किया।",
            ),
            (
                "हम चार-चार लोग मिलकर काम करेंगे।",
                "हम चार-चार लोग मिलकर काम करेंगे।",
            ),
            # Co-occurrence with other numbers in the same sentence
            (
                "मैंने एक-एक करके पांच किताबें खरीदीं।",
                "मैंने एक-एक करके 5 किताबें खरीदीं।",
            ),
            (
                "दो-दो बच्चे और तीन शिक्षक थे।",
                "दो-दो बच्चे और 3 शिक्षक थे।",
            ),
            (
                "उसने दो-दो सेब 10 रुपये में बेचे।",
                "उसने दो-दो सेब ₹10 में बेचे।",
            ),
        ],
    )
    def test_contextual_reduplicated_expressions(
        self, itn: HindiITN, input_text: str, expected: str
    ) -> None:
        """Verify contextual reduplicated expressions are preserved."""
        assert itn.normalize(input_text) == expected


class TestHindiOrdinaryNumbersAndElevenTwentyTwo:
    """Verify that ordinary numbers, 11, 22, gyarah, and baees normalize correctly."""

    @pytest.fixture
    def itn(self) -> HindiITN:
        """Fixture providing HindiITN normalizer."""
        return HindiITN()

    def test_standalone_ascii_eleven_and_twenty_two(self, itn: HindiITN) -> None:
        """Verify existing numeric 11 and 22 are preserved."""
        assert itn.normalize("11") == "11"
        assert itn.normalize("22") == "22"

    def test_hindi_words_gyarah_and_baees(self, itn: HindiITN) -> None:
        """Verify spoken words 'ग्यारह' and 'बाईस' normalize to '11' and '22'."""
        assert itn.normalize("ग्यारह") == "11"
        assert itn.normalize("बाईस") == "22"
        assert itn.normalize("कक्षा ग्यारह") == "कक्षा 11"
        assert itn.normalize("कमरा नंबर बाईस") == "कमरा नंबर 22"

    def test_ordinary_number_contexts(self, itn: HindiITN) -> None:
        """Verify ordinary number contexts like 'हर एक' and 'एक और एक'."""
        assert itn.normalize("हर एक बच्चे को") == "हर 1 बच्चे को"
        assert itn.normalize("एक और एक") == "1 और 1"
        assert itn.normalize("एक और एक मिलकर") == "1 और 1 मिलकर"


class TestDistinguishRangesAndArithmetic:
    """Verify genuine numeric ranges, subtraction, and negatives are not suppressed."""

    @pytest.fixture
    def itn(self) -> HindiITN:
        """Fixture providing HindiITN normalizer."""
        return HindiITN()

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Spoken numeric ranges (different numbers joined by hyphen)
            ("एक-दो", "1-2"),
            ("दो-तीन", "2-3"),
            ("तीन-चार", "3-4"),
            ("दस-पंद्रह", "10-15"),
            # Pre-existing numeric ranges
            ("1-2", "1-2"),
            ("10-12", "10-12"),
            ("5-10", "5-10"),
            # Binary subtraction
            ("10 - 5", "10 - 5"),
            ("10 माइनस 5", "10 माइनस 5"),
            ("दस माइनस पांच", "10 माइनस 5"),
            # Negatives and signed ranges
            ("-5", "-5"),
            ("माइनस पांच", "-5"),
            ("ऋण पांच", "-5"),
            ("माइनस पांच से दस", "-5 से 10"),
            # Dates, phones, identifiers
            ("12-08-2026", "12-08-2026"),
            ("98765-43210", "98765-43210"),
            ("COVID-19", "COVID-19"),
        ],
    )
    def test_ranges_arithmetic_identifiers(
        self, itn: HindiITN, input_text: str, expected: str
    ) -> None:
        """Verify numeric ranges and arithmetic are properly distinguished from reduplication."""
        assert itn.normalize(input_text) == expected


class TestHindiReduplicatedParityAndIdempotency:
    """Verify normalization parity across public APIs and idempotency."""

    @pytest.fixture
    def itn(self) -> HindiITN:
        """Fixture providing HindiITN normalizer."""
        return HindiITN()

    @pytest.mark.parametrize(
        "text",
        [
            "मैंने एक-एक करके हर इंसान से बातचीत करी।",
            "मैंने एक-एक बच्चे को चॉकलेट दी।",
            "मैंने दो-दो चॉकलेट हर एक बच्चे को दीं।",
            "एक-एक",
            "दो-दो",
            "तीन-तीन",
            "चार-चार",
            "एक-एक करके",
            "एक-एक बच्चे को",
            "दो-दो चॉकलेट",
            "हर एक बच्चे को",
            "एक और एक",
            "ग्यारह",
            "बाईस",
            "एक-दो",
            "10-12",
            "-5",
            "10 - 5",
            "COVID-19",
        ],
    )
    def test_idempotency(self, itn: HindiITN, text: str) -> None:
        """Verify normalizing already normalized text produces identical output."""
        pass1 = itn.normalize(text)
        pass2 = itn.normalize(pass1)
        assert pass1 == pass2

    def test_public_api_parity(self) -> None:
        """Verify HindiITN, IndicITNEngine, normalize_text, auto_normalize_text parity."""
        text = "मैंने एक-एक करके हर इंसान से बातचीत करी।"
        expected = "मैंने एक-एक करके हर इंसान से बातचीत करी।"

        assert HindiITN().normalize(text) == expected
        assert IndicITNEngine(lang="hi").normalize(text) == expected
        assert normalize_text(text, language="hi") == expected
        assert auto_normalize_text(text) == expected
