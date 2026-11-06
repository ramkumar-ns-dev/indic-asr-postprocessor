"""Test suite for Odia Stage 2 ITN implementation, architecture, and strict runtime isolation.

Verifies:
1. Odia distributive expression handling (hyphenated, spaced, and adverbial repetitions).
2. Odia number vocabulary and composition (colloquial forms, compounds, scales).
3. Odia classifier recognition (ଜଣ, ଖଣ୍ଡ, ଗୋଟି, ଟି, ଟା, ଯୋଡ଼ା).
4. Odia time-expression recognition and parsing (periods, H:MM, particles ବେଳେ/ରେ, loanwords).
5. Odia contextual disambiguation and prose protection (ଗ୍ରାମ vs g, ଛୋଟା/କଟା, noun vs clock).
6. Indefinite article and copular predicate protection (ଜଣେ).
7. Strict runtime language isolation (zero impact on Punjabi, Hindi, and other languages).
"""

import pytest
from indic_itn import IndicITN, OdiaITN, normalize_text


@pytest.fixture
def itn() -> OdiaITN:
    """Fixture providing OdiaITN instance."""
    return OdiaITN()


# ==============================================================================
# 1. Odia Distributive Expression Handling
# ==============================================================================


class TestOdiaDistributiveExpressions:
    """Audit and verify preservation of Odia distributive repeated expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଏକ-ଏକ", "ଏକ-ଏକ"),
            ("ଦୁଇ-ଦୁଇ", "ଦୁଇ-ଦୁଇ"),
            ("ତିନି-ତିନି", "ତିନି-ତିନି"),
            ("ଚାରି-ଚାରି", "ଚାରି-ଚାରି"),
            ("ପାଞ୍ଚ-ପାଞ୍ଚ", "ପାଞ୍ଚ-ପାଞ୍ଚ"),
            ("ଦଶ-ଦଶ", "ଦଶ-ଦଶ"),
            ("ଶହ-ଶହ", "ଶହ-ଶହ"),
            ("ହଜାର-ହଜାର", "ହଜାର-ହଜାର"),
            ("ଲକ୍ଷ-ଲକ୍ଷ", "ଲକ୍ଷ-ଲକ୍ଷ"),
            ("କୋଟି-କୋଟି", "କୋଟି-କୋଟି"),
            ("ଏକ - ଏକ", "ଏକ - ଏକ"),
            ("ଦୁଇ - ଦୁଇ", "ଦୁଇ - ଦୁଇ"),
            ("ଏକ-ଏକ-ଏକ", "ଏକ-ଏକ-ଏକ"),
            ("ଦୁଇ-ଦୁଇ-ଦୁଇ", "ଦୁଇ-ଦୁଇ-ଦୁଇ"),
        ],
    )
    def test_hyphenated_reduplicated_words(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify hyphenated reduplicated spoken number words remain textual."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଏକ ଏକ କରି ସମସ୍ତେ ଆସନ୍ତୁ", "ଏକ ଏକ କରି ସମସ୍ତେ ଆସନ୍ତୁ"),
            ("ଗୋଟିଏ ଗୋଟିଏ କରି ଦିଅ", "ଗୋଟିଏ ଗୋଟିଏ କରି ଦିଅ"),
            ("ଜଣ ଜଣ କରି ପଚାରନ୍ତୁ", "ଜଣ ଜଣ କରି ପଚାରନ୍ତୁ"),
            ("ଏକା ଏକା ଯିବା ଅନୁଚିତ", "ଏକା ଏକା ଯିବା ଅନୁଚିତ"),
            ("ଗୋଟିଏ ନା ଗୋଟିଏ ଉପାୟ ମିଳିବ", "ଗୋଟିଏ ନା ଗୋଟିଏ ଉପାୟ ମିଳିବ"),
            ("ସେମାନେ ଏକାଠି ବସିଲେ", "ସେମାନେ ଏକାଠି ବସିଲେ"),
            ("ଏକାଥରେ ସବୁ କାମ ସରିଲା", "ଏକାଥରେ ସବୁ କାମ ସରିଲା"),
        ],
    )
    def test_distributive_adverbials_and_idioms(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify Odia distributive adverbials and idiomatic collocations remain intact."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଦୁଇ ଦୁଇ ଜଣ ଆସିଲେ", "ଦୁଇ-ଦୁଇ ଜଣ ଆସିଲେ"),
            ("ତିନି ତିନି ଜଣ ଛିଡ଼ା ହେଲେ", "ତିନି-ତିନି ଜଣ ଛିଡ଼ା ହେଲେ"),
            ("ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ଦୁଇ ଦୁଇଟି ବହି ଦିଅ", "ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ଦୁଇ-ଦୁଇଟି ବହି ଦିଅ"),
        ],
    )
    def test_space_delimited_repetitions_before_classifiers(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify space-delimited repetitions before classifiers are protected from number concatenation."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# 2. Odia Number Vocabulary and Composition
# ==============================================================================


class TestOdiaNumberVocabularyComposition:
    """Audit and verify Odia number vocabulary, orthographic forms, and compositions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଶୂନ", "0"),
            ("ଏକ", "1"),
            ("ଗୋଟାଏ", "1"),
            ("ଦୁଇ", "2"),
            ("ତିନି", "3"),
            ("ଚାରି", "4"),
            ("ପାଞ୍ଚ", "5"),
            ("ଛଅ", "6"),
            ("ଛ'", "6"),
            ("ସାତ", "7"),
            ("ଆଠ", "8"),
            ("ନଅ", "9"),
            ("ନ'", "9"),
            ("ଦଶ", "10"),
            ("ଶହେ", "100"),
            ("ଦୁଇ ଶହ", "200"),
            ("ପାଞ୍ଚ ହଜାର", "5000"),
            ("ଦଶ ଲକ୍ଷ", "1000000"),
            ("ଏକ କୋଟି", "10000000"),
        ],
    )
    def test_basic_and_colloquial_numbers(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify basic digits, colloquial orthographic forms, and large scales."""
        assert itn.normalize(input_text) == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଶହେ and ପାଞ୍ଚ", "105"),
            ("ଶହେ ଏଣ୍ଡ ପାଞ୍ଚ", "105"),
            ("ୱାନ ହଣ୍ଡ୍ରେଡ and ଟୁଏଣ୍ଟି", "120"),
        ],
    )
    def test_number_connectors_and_compounds(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify number phrases connected by 'and' or 'ଏଣ୍ଡ'."""
        assert itn.normalize(input_text) == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଦେଢ଼", "1.5"),
            ("ଅଢ଼େଇ", "2.5"),
            ("ସାଢ଼େ ତିନି", "3.5"),
            ("ସବା ଦୁଇ", "2.25"),
            ("ପୌଣେ ଚାରି", "3.75"),
        ],
    )
    def test_fractional_compounds(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify spoken fractional compounds."""
        assert itn.normalize(input_text) == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ୱାନ୍", "1"),
            ("ଥ୍ରି", "3"),
            ("ଫାଇଭ୍", "5"),
            ("ଟେନ୍", "10"),
            ("ଫିଫ୍ଟିନ୍", "15"),
            ("ଟୁଏଣ୍ଟି", "20"),
            ("ଫର୍ଟି", "40"),
            ("ହଣ୍ଡ୍ରେଡ", "100"),
        ],
    )
    def test_cross_script_english_numbers(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify cross-script English numbers transcribed phonetically in Odia script."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# 3. Odia Classifier Recognition
# ==============================================================================


class TestOdiaClassifierRecognition:
    """Audit and verify Odia numeral classifier phrases."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଦୁଇ ଜଣ", "2 ଜଣ"),
            ("ପାଞ୍ଚ ଜଣ", "5 ଜଣ"),
            ("ଦଶ ଜଣ", "10 ଜଣ"),
            ("ଦୁଇ ଖଣ୍ଡ", "2 ଖଣ୍ଡ"),
            ("ପାଞ୍ଚ ଗୋଟି", "5 ଗୋଟି"),
            ("ଦୁଇ ଯୋଡ଼ା", "2 ଯୋଡ଼ା"),
            ("ଚାରି ଜଣ ଲୋକ", "4 ଜଣ ଲୋକ"),
        ],
    )
    def test_numeral_classifiers(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify numerals preceding Odia classifiers normalize correctly."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# 4. Odia Time-Expression Recognition and Parsing
# ==============================================================================


class TestOdiaTimeExpressions:
    """Audit and verify Odia time expressions across periods, hour-minute, and bound particles."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ସକାଳ ୮ଟା", "ସକାଳ 8:00"),
            ("ସକାଳ ଆଠଟା", "ସକାଳ 8:00"),
            ("ସନ୍ଧ୍ୟା ୭ଟା", "ସନ୍ଧ୍ୟା 7:00"),
            ("ରାତି ୯ଟା", "ରାତି 9:00"),
            ("ଅପରାହ୍ନ ୩ଟା", "ଅପରାହ୍ନ 3:00"),
        ],
    )
    def test_period_and_hour(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify day period words combined with hour representations."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ପାଞ୍ଚଟା ତିରିଶ", "5:30"),
            ("୮ଟା ୩୦ ମିନିଟ", "8:30"),
            ("ଦଶଟା ବାଜି ପନ୍ଦର ମିନିଟ", "10:15"),
            ("ପାଞ୍ଚଟା ପନ୍ଦର", "5:15"),
            ("ଚାରିଟା ଚାଳିଶ", "4:40"),
        ],
    )
    def test_hour_and_minute(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify hour and minute combinations."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଦେଢ଼ଟା", "1:30"),
            ("ଅଢ଼େଇଟା", "2:30"),
            ("ସାଢ଼େ ପାଞ୍ଚଟା", "5:30"),
            ("ସବା ପାଞ୍ଚଟା", "5:15"),
            ("ପୌଣେ ଛଅଟା", "5:45"),
        ],
    )
    def test_fractional_clock_times(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify compound fractional clock times."""
        assert itn.normalize(input_text) == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ପାଞ୍ଚଟା ବେଳେ", "5:00 ବେଳେ"),
            ("୫ଟା ବେଳେ", "5:00 ବେଳେ"),
            ("ପାଞ୍ଚଟାରେ", "5:00ରେ"),
            ("୫ଟାରେ", "5:00ରେ"),
            ("ସାଢ଼େ ପାଞ୍ଚଟାରେ", "5:30ରେ"),
            ("ଦେଢ଼ଟାରେ", "1:30ରେ"),
            ("ଅଢ଼େଇଟାରେ", "2:30ରେ"),
        ],
    )
    def test_bound_particles_and_locatives(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify clock times followed by temporal particles (ବେଳେ) or bound locative (-ରେ)."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଟେନ ଫିଫ୍ଟିନ", "10:15"),
            ("ଟ୍ୱେଲଭ ଥର୍ଟି", "12:30"),
        ],
    )
    def test_english_loanword_clock_times(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify cross-script English spoken clock time combinations."""
        assert itn.normalize(input_text) == expected


# ==============================================================================
# 5. Odia Contextual Disambiguation and Prose Protection
# ==============================================================================


class TestOdiaContextualDisambiguationAndProseProtection:
    """Audit and verify disambiguation of homophones, units vs nouns, and noun classifier phrases."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ପାଞ୍ଚଟା ବହି", "ପାଞ୍ଚଟା ବହି"),
            ("୫ଟା ବହି", "୫ଟା ବହି"),
            ("ଛୋଟା ଭାଇ", "ଛୋଟା ଭାଇ"),
            ("କାଠ କଟା ହେଲା", "କାଠ କଟା ହେଲା"),
            ("ଗ୍ରାମ ପଞ୍ଚାୟତ", "ଗ୍ରାମ ପଞ୍ଚାୟତ"),
            ("୫୦୦ ଗ୍ରାମ", "500 g"),
            ("କଟକରୁ ଭୁବନେଶ୍ୱର", "କଟକରୁ ଭୁବନେଶ୍ୱର"),
            ("ରାମ ଏଣ୍ଡ ହରି", "ରାମ ଏଣ୍ଡ ହରି"),
        ],
    )
    def test_prose_protection_and_homophones(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify non-time classifier phrases, homophones, and prose words are preserved."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ମୁଁ ଜଣେ ଡାକ୍ତର ଅଟେ", "ମୁଁ ଜଣେ ଡାକ୍ତର ଅଟେ"),
            ("ସେ ଜଣେ ଶିକ୍ଷକ ଅଟନ୍ତି", "ସେ ଜଣେ ଶିକ୍ଷକ ଅଟନ୍ତି"),
            ("ମୁଁ 1 ଜଣ ଡାକ୍ତର ଅଟେ", "ମୁଁ ଜଣେ ଡାକ୍ତର ଅଟେ"),
        ],
    )
    def test_indefinite_article_copula_protection(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        """Verify indefinite article 'ଜଣେ' in predicate copular clauses is preserved textually."""
        assert itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# 6. Strict Runtime Language Isolation
# ==============================================================================


class TestOdiaStrictRuntimeIsolation:
    """Audit and verify strict language isolation between Odia and all other languages."""

    def test_indic_itn_language_dispatch(self) -> None:
        """Verify IndicITN correctly configures and binds language instances."""
        itn_or = IndicITN(lang="or")
        itn_pa = IndicITN(lang="pa")
        itn_hi = IndicITN(lang="hi")
        itn_mr = IndicITN(lang="mr")
        itn_ta = IndicITN(lang="ta")

        assert itn_or.lang == "or"
        assert itn_pa.lang == "pa"
        assert itn_hi.lang == "hi"
        assert itn_mr.lang == "mr"
        assert itn_ta.lang == "ta"

        assert itn_or._engine.language.lang_code == "or"
        assert itn_pa._engine.language.lang_code == "pa"
        assert itn_hi._engine.language.lang_code == "hi"
        assert itn_mr._engine.language.lang_code == "mr"
        assert itn_ta._engine.language.lang_code == "ta"

    def test_non_odia_language_isolation_on_odia_text(self) -> None:
        """Verify other languages do not execute Odia time rules on Odia text."""
        odia_time_text = "ସକାଳ ୮ଟା"
        assert normalize_text(odia_time_text, language="or") == "ସକାଳ 8:00"

        # Hindi and Punjabi normalizers do not have Odia rules and must not produce Odia clock times
        hi_out = normalize_text(odia_time_text, language="hi")
        pa_out = normalize_text(odia_time_text, language="pa")
        assert hi_out == odia_time_text
        assert pa_out == odia_time_text

    def test_hindi_regression_isolation(self) -> None:
        """Verify Hindi normalization remains identical and unimpacted."""
        itn_hi = IndicITN(lang="hi")
        hindi_sentence = "मैंने एक-एक करके हर इंसान से बातचीत करी।"
        assert itn_hi.normalize(hindi_sentence) == hindi_sentence
        assert normalize_text("दस बजे", language="hi") == "10:00 बजे"
        assert normalize_text("पांच सौ रुपये", language="hi") == "₹500"

    def test_punjabi_regression_isolation(self) -> None:
        """Verify Punjabi normalization remains identical and completely unimpacted."""
        itn_pa = IndicITN(lang="pa")
        punjabi_sentence = "ਮੈਂ ਦੋ-ਦੋ ਕਰਕੇ ਗੱਲ ਕੀਤੀ।"
        assert itn_pa.normalize(punjabi_sentence) == punjabi_sentence
        assert normalize_text("ਦਸ ਵਜੇ", language="pa") == "10:00"
        assert normalize_text("ਪੰਜ ਸੌ ਰੁਪਏ", language="pa") == "₹500"
