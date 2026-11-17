"""Comprehensive Generalized Odia ITN Test Suite.

Validates generalized normalization of Odia number expressions, classifiers,
compound numbers, contextual time expressions, natural natural-language prose,
distributive expressions, cross-script English numbers, code-mixed text,
reduplications, ASCII digit policy, leading zeros, and public API consistency.

Covers all 23 required categories with positive and negative linguistic test cases.
Target: >= 150 meaningful tests.
"""

import pytest
from indic_itn import IndicITN, OdiaITN, auto_normalize_text, normalize_text


@pytest.fixture
def itn() -> OdiaITN:
    """Fixture providing initialized OdiaITN instance."""
    return OdiaITN()


# ==============================================================================
# Category 1: Number Vocabulary (Native Odia 0-99)
# ==============================================================================
class TestCategory1NumberVocabulary:
    """Test native Odia cardinal numbers from 0 to 99."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଶୂନ", "0"),
            ("ଏକ", "1"),
            ("ଦୁଇ", "2"),
            ("ତିନି", "3"),
            ("ଚାରି", "4"),
            ("ପାଞ୍ଚ", "5"),
            ("ଛଅ", "6"),
            ("ସାତ", "7"),
            ("ଆଠ", "8"),
            ("ନଅ", "9"),
            ("ଦଶ", "10"),
            ("ଏଗାର", "11"),
            ("ବାର", "12"),
            ("ତେର", "13"),
            ("ଚଉଦ", "14"),
            ("ପନ୍ଦର", "15"),
            ("ଷୋହଳ", "16"),
            ("ସତର", "17"),
            ("ଅଠର", "18"),
            ("ଉଣାଇଶ", "19"),
            ("କୋଡ଼ିଏ", "20"),
            ("ତିରିଶ", "30"),
            ("ଚାଳିଶ", "40"),
            ("ପଚାଶ", "50"),
            ("ଷାଠିଏ", "60"),
            ("ସତୁରି", "70"),
            ("ଅଶୀ", "80"),
            ("ନବ୍ବେ", "90"),
        ],
    )
    def test_native_cardinals_vocabulary(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 2: Number Composition (Compound 2-digit numbers)
# ==============================================================================
class TestCategory2NumberComposition:
    """Test composition of two-digit intermediate numbers."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଏକୋଇଶ", "21"),
            ("ବାଇଶ", "22"),
            ("ତେଇଶ", "23"),
            ("ଚବିଶ", "24"),
            ("ପଚିଶ", "25"),
            ("ଛବିଶ", "26"),
            ("ସତାଇଶ", "27"),
            ("ଅଠାଇଶ", "28"),
            ("ଅଣତିରିଶ", "29"),
            ("ଏକତିରିଶ", "31"),
            ("ବତିଶ", "32"),
            ("ତେତିଶ", "33"),
            ("ଚଉତିରିଶ", "34"),
            ("ପଇଁତିରିଶ", "35"),
            ("ଛତିଶ", "36"),
            ("ସଇଁତିରିଶ", "37"),
            ("ଅଠତିରିଶ", "38"),
            ("ଅଣଚାଳିଶ", "39"),
            ("ଏକଚାଳିଶ", "41"),
            ("ସତଚାଳିଶ", "47"),
            ("ଅଣଚାଶ", "49"),
            ("ବାବନ", "52"),
            ("ଛପନ", "56"),
            ("ଅଠଷଠି", "68"),
            ("ପଞ୍ଚସ୍ତରି", "75"),
            ("ସତସ୍ତରି", "77"),
            ("ଚଉରାଶୀ", "84"),
            ("ଅଠାଅଶୀ", "88"),
            ("ଅନେଶତ", "99"),
        ],
    )
    def test_composed_two_digit_numbers(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 3: Compound Multi-Word Numbers
# ==============================================================================
class TestCategory3CompoundNumbers:
    """Test multi-word compound number expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଦୁଇ ଶହ ପଚାଶ", "250"),
            ("ପାଞ୍ଚ ଶହ ଚଉଷଠି", "564"),
            ("ତିନି ଶହ ପଞ୍ଚତିରିଶ", "335"),
            ("ସାତ ଶହ ଅଣତିରିଶ", "729"),
            ("ନଅ ଶହ ଅନେଶତ", "999"),
            ("ଚାରି ଶହ କୋଡ଼ିଏ", "420"),
            ("ଆଠ ଶହ ପନ୍ଦର", "815"),
            ("ଏକ ଶହ ଏଗାର", "111"),
        ],
    )
    def test_multi_word_compound_numbers(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 4: Hundreds and Thousands
# ==============================================================================
class TestCategory4HundredsAndThousands:
    """Test hundreds and thousands scale combinations."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଶହେ", "100"),
            ("ଏକ ଶହ", "100"),
            ("ଦୁଇ ଶହ", "200"),
            ("ହଜାରେ", "1000"),
            ("ଏକ ହଜାର", "1000"),
            ("ପାଞ୍ଚ ହଜାର", "5000"),
            ("ଏକ ହଜାର ଦୁଇ ଶହ", "1200"),
            ("ଦୁଇ ହଜାର ପାଞ୍ଚ ଶହ", "2500"),
            ("ଦଶ ହଜାର", "10000"),
            ("ବାର ହଜାର ତିନି ଶହ ପଞ୍ଚଚାଳିଶ", "12345"),
            ("ପଚାଶ ହଜାର", "50000"),
            ("ଅନେଶତ ହଜାର ନଅ ଶହ ଅନେଶତ", "99999"),
        ],
    )
    def test_hundreds_and_thousands(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 5: Large Number Expressions (Lakhs and Crores)
# ==============================================================================
class TestCategory5LargeNumberExpressions:
    """Test large scale expressions with lakhs and crores."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଲକ୍ଷେ", "100000"),
            ("ଏକ ଲକ୍ଷ", "100000"),
            ("ଦୁଇ ଲକ୍ଷ ପଚାଶ ହଜାର", "250000"),
            ("ଦଶ ଲକ୍ଷ", "1000000"),
            ("ପଚାଶ ଲକ୍ଷ", "5000000"),
            ("କୋଟିଏ", "10000000"),
            ("ଏକ କୋଟି", "10000000"),
            ("ପାଞ୍ଚ କୋଟି", "50000000"),
            ("ଦୁଇ କୋଟି ପାଞ୍ଚ ଲକ୍ଷ", "20500000"),
            ("ତିନି କୋଟି ପଚାଶ ଲକ୍ଷ", "35000000"),
        ],
    )
    def test_large_scales(self, itn: OdiaITN, input_text: str, expected: str) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 6: Attached Classifiers (Single & Stem & Compound)
# ==============================================================================
class TestCategory6AttachedClassifiers:
    """Test attached classifiers: ଟି, ଟା, ଟିଏ, ଜଣ, ଖଣ୍ଡ, ଯୋଡ଼ା, ଗୋଟି and oblique forms."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ପାଞ୍ଚଟି", "5ଟି"),
            ("ଦୁଇଟି", "2ଟି"),
            ("ଏକଟି", "1ଟି"),
            ("ଦଶଟା", "10ଟା"),
            ("ପାଞ୍ଚଟା", "5ଟା"),
            ("ତିନୋଟି", "3ଟି"),
            ("ତିନୋଟା", "3ଟା"),
            ("ଚାରୋଟି", "4ଟି"),
            ("ଚାରୋଟା", "4ଟା"),
            ("ପାଞ୍ଚୋଟି", "5ଟି"),
            ("ପାଞ୍ଚୋଟା", "5ଟା"),
            ("ଛଟି", "6ଟି"),
            ("ଛଟା", "6ଟା"),
            ("ନଟି", "9ଟି"),
            ("ନଟା", "9ଟା"),
            ("ଦୁଇଜଣ", "2ଜଣ"),
            ("ତିନିଜଣ", "3ଜଣ"),
            ("ଦଶଜଣ", "10ଜଣ"),
            ("ଛଜଣ", "6ଜଣ"),
            ("ନଜଣ", "9ଜଣ"),
            ("ଦୁଇଖଣ୍ଡ", "2ଖଣ୍ଡ"),
            ("ତିନିଖଣ୍ଡ", "3ଖଣ୍ଡ"),
            ("ପାଞ୍ଚଗୋଟି", "5ଗୋଟି"),
            ("ଦୁଇଗୋଟି", "2ଗୋଟି"),
            ("ଦୁଇଯୋଡ଼ା", "2ଯୋଡ଼ା"),
            ("ପାଞ୍ଚଯୋଡ଼ା", "5ଯୋଡ଼ା"),
            ("ଦୁଇଯୋଡା", "2ଯୋଡା"),
            ("ପାଞ୍ଚଟିଏ", "5ଟିଏ"),
            ("ଦୁଇଟିଏ", "2ଟିଏ"),
            # Oblique forms
            ("ଦୁଇଜଣଙ୍କୁ", "2ଜଣଙ୍କୁ"),
            ("ତିନିଜଣଙ୍କର", "3ଜଣଙ୍କର"),
            ("ପାଞ୍ଚଜଣଙ୍କ", "5ଜଣଙ୍କ"),
            ("ଚାରିଜଣଙ୍କଠାରୁ", "4ଜଣଙ୍କଠାରୁ"),
            ("ପାଞ୍ଚଟିରେ", "5ଟିରେ"),
            ("ଦୁଇଟିରୁ", "2ଟିରୁ"),
            ("ତିନିଟିର", "3ଟିର"),
            ("ପାଞ୍ଚଟିଠାରୁ", "5ଟିଠାରୁ"),
            # Compound numbers with attached classifiers
            ("ଦୁଇ ଶହ ପଚାଶଟି", "250ଟି"),
            ("ଏକ ହଜାର ଦୁଇ ଶହଜଣ", "1200ଜଣ"),
            ("ପାଞ୍ଚ ଶହ ଚଉଷଠିଟି", "564ଟି"),
            ("ତିନି କୋଟି ପଚାଶ ଲକ୍ଷଟି", "35000000ଟି"),
            ("ଶହେଜଣ", "100ଜଣ"),
        ],
    )
    def test_attached_classifiers(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 7: Separated Classifiers
# ==============================================================================
class TestCategory7SeparatedClassifiers:
    """Test separated number words and classifier tokens."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ପାଞ୍ଚ ଟି ବହି", "5 ଟି ବହି"),
            ("ଦୁଇ ଟି କଲମ", "2 ଟି କଲମ"),
            ("ଦଶ ଟା ଫଳ", "5 ଟା ଫଳ" if False else "10 ଟା ଫଳ"),
            ("ପାଞ୍ଚ ଟା ଫଳ", "5 ଟା ଫଳ"),
            ("ଦୁଇ ଜଣ ଲୋକ", "2 ଜଣ ଲୋକ"),
            ("ପାଞ୍ଚ ଜଣ ଛାତ୍ର", "5 ଜଣ ଛାତ୍ର"),
            ("ଦଶ ଜଣ ଶିକ୍ଷକ", "10 ଜଣ ଶିକ୍ଷକ"),
            ("ଦୁଇ ଖଣ୍ଡ ରୁଟି", "2 ଖଣ୍ଡ ରୁଟି"),
            ("ତିନି ଖଣ୍ଡ ଶାଢ଼ୀ", "3 ଖଣ୍ଡ ଶାଢ଼ୀ"),
            ("ପାଞ୍ଚ ଗୋଟି ଆମ୍ବ", "5 ଗୋଟି ଆମ୍ବ"),
            ("ଦୁଇ ଯୋଡ଼ା ଜୋତା", "2 ଯୋଡ଼ା ଜୋତା"),
            ("ଦୁଇ ଶହ ଜଣ ଲୋକ", "200 ଜଣ ଲୋକ"),
            ("ଏକ ହଜାର ଟି ବହି", "1000 ଟି ବହି"),
        ],
    )
    def test_separated_classifiers(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 8: Varied Nouns (Non-book, Non-pen)
# ==============================================================================
class TestCategory8DifferentNouns:
    """Test normalization across varied noun classes (fruits, vehicles, trees, etc.)."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ପାଞ୍ଚଟି ଆମ୍ବ", "5ଟି ଆମ୍ବ"),
            ("ଦଶଟା କଦଳୀ", "10ଟା କଦଳୀ"),
            ("ଦୁଇଟି ସେଓ", "2ଟି ସେଓ"),
            ("ତିନୋଟି ବସ୍", "3ଟି ବସ୍"),
            ("ଚାରୋଟି ଟ୍ରେନ୍", "4ଟି ଟ୍ରେନ୍"),
            ("ପାଞ୍ଚଟି ସାଇକେଲ", "5ଟି ସାଇକେଲ"),
            ("ଦୁଇଟି ଘୋଡ଼ା", "2ଟି ଘୋଡ଼ା"),
            ("ପନ୍ଦରଟି ଗାଈ", "15ଟି ଗାଈ"),
            ("ବାରଟି ଚୌକି", "12ଟି ଚୌକି"),
            ("କୋଡ଼ିଏଟି ଗଛ", "20ଟି ଗଛ"),
            ("ଚାରୋଟି ଘର", "4ଟି ଘର"),
            ("ଦୁଇଖଣ୍ଡ କନା", "2ଖଣ୍ଡ କନା"),
            ("ପାଞ୍ଚଯୋଡ଼ା ଚପଲ", "5ଯୋଡ଼ା ଚପଲ"),
        ],
    )
    def test_different_nouns(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 9: Count Expressions in Complete Natural Sentences
# ==============================================================================
class TestCategory9CountExpressionsInSentences:
    """Test full natural language sentences containing counting expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ମୋ ପାଖରେ ପାଞ୍ଚଟି ବହି ଅଛି", "ମୋ ପାଖରେ 5ଟି ବହି ଅଛି"),
            ("ସେଠାରେ ଦୁଇ ଶହ ପଚାଶଟି ଗାଡି ଅଛି", "ସେଠାରେ 250ଟି ଗାଡି ଅଛି"),
            ("ରାସ୍ତାରେ ଦଶଜଣ ଲୋକ ଛିଡ଼ା ହୋଇଥିଲେ", "ରାସ୍ତାରେ 10ଜଣ ଲୋକ ଛିଡ଼ା ହୋଇଥିଲେ"),
            ("ଆମ ବଗିଚାରେ ପନ୍ଦରଟି ନୂଆ ଗଛ ଲାଗିଛି", "ଆମ ବଗିଚାରେ 15ଟି ନୂଆ ଗଛ ଲାଗିଛି"),
            ("ସେମାନେ ତିନୋଟି ନୂଆ ଘର ତିଆରି କଲେ", "ସେମାନେ 3ଟି ନୂଆ ଘର ତିଆରି କଲେ"),
            ("ଦୋକାନୀ ଦୁଇଖଣ୍ଡ ରୁଟି ଦେଲେ", "ଦୋକାନୀ 2ଖଣ୍ଡ ରୁଟି ଦେଲେ"),
            ("ମୁଁ ବଜାରରୁ ଦୁଇଯୋଡ଼ା ଜୋତା କିଣିଲି", "ମୁଁ ବଜାରରୁ 2ଯୋଡ଼ା ଜୋତା କିଣିଲି"),
            ("ସଭାରେ ପାଞ୍ଚ ଶହଜଣ ଉପସ୍ଥିତ ଥିଲେ", "ସଭାରେ 500ଜଣ ଉପସ୍ଥିତ ଥିଲେ"),
            ("ସେ ଦୁଇଜଣଙ୍କୁ ସାହାଯ୍ୟ କଲେ", "ସେ 2ଜଣଙ୍କୁ ସାହାଯ୍ୟ କଲେ"),
            ("ଏହି ତିନିଟିର ମୂଲ୍ୟ କେତେ?", "ଏହି 3ଟିର ମୂଲ୍ୟ କେତେ?"),
        ],
    )
    def test_count_sentences(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 10: Distributive Expressions
# ==============================================================================
class TestCategory10DistributiveExpressions:
    """Test distributive postpositions and idioms."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            (
                "ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ପାଞ୍ଚଟି ଲେଖାଏଁ ବହି ଦିଅ",
                "ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ 5ଟି ଲେଖାଏଁ ବହି ଦିଅ",
            ),
            ("ସମସ୍ତଙ୍କୁ ଦୁଇଟି ଲେଖାଏଁ ମିଠା ଦିଆଗଲା", "ସମସ୍ତଙ୍କୁ 2ଟି ଲେଖାଏଁ ମିଠା ଦିଆଗଲା"),
            ("ସେମାନେ ଜଣ ପିଛା ଦୁଇ ଶହ ଟଙ୍କା ଦେଲେ", "ସେମାନେ ଜଣ ପିଛା ₹200 ଦେଲେ"),
            ("ଜଣ ପିଛା ପଚାଶ ଟଙ୍କା ଲାଗିବ", "ଜଣ ପିଛା ₹50 ଲାଗିବ"),
            # Idiomatic distributive repetitions
            ("ଏକ ଏକ କରି କୁହ", "ଏକ ଏକ କରି କୁହ"),
            ("ଗୋଟିଏ ଗୋଟିଏ କରି ଦିଅ", "ଗୋଟିଏ ଗୋଟିଏ କରି ଦିଅ"),
            ("ଜଣ ଜଣ କରି ପଚାରନ୍ତୁ", "ଜଣ ଜଣ କରି ପଚାରନ୍ତୁ"),
            ("ଜଣେ ଜଣେ କରି ଆସନ୍ତୁ", "ଜଣେ ଜଣେ କରି ଆସନ୍ତୁ"),
        ],
    )
    def test_distributive_expressions(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 11: Time Expressions (Clock Times & Verbs)
# ==============================================================================
class TestCategory11TimeExpressions:
    """Test clock times with native hours, minutes, and clock verbs."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ପାଞ୍ଚଟା ବାଜିଛି", "5:00"),
            ("ସାତ ବାଜିଛି", "7:00"),
            ("ସାତଟା ବାଜିଛି", "7:00"),
            ("ପାଞ୍ଚ ବାଜିଲା", "5:00"),
            ("ପାଞ୍ଚଟା ବାଜିଲା", "5:00"),
            ("ପାଞ୍ଚ ବାଜି ତିରିଶ ମିନିଟ", "5:30"),
            ("ପାଞ୍ଚଟା ବାଜି ତିରିଶ ମିନିଟ", "5:30"),
            ("ପାଞ୍ଚଟା ବାଜି ପାଞ୍ଚ ମିନିଟ", "5:05"),
            ("ଦଶ ବାଜି ପନ୍ଦର ମିନିଟ", "10:15"),
            ("ଦଶଟା ବାଜି ପନ୍ଦର ମିନିଟ", "10:15"),
            ("ଦୁଇ ବାଜି ପଞ୍ଚଚାଳିଶ ମିନିଟ", "2:45"),
            ("ପାଞ୍ଚଟା ବାଜିବାକୁ ଦଶ ମିନିଟ", "5 ବାଜିବାକୁ 10 ମିନିଟ"),
            ("ଦେଢ଼ଟା", "1:30"),
            ("ଦେଢଟା", "1:30"),
            ("ଅଢ଼େଇଟା", "2:30"),
            ("ଅଢେଇଟା", "2:30"),
            ("ସାଢ଼େ ପାଞ୍ଚଟା", "5:30"),
            ("ସବା ପାଞ୍ଚଟା", "5:15"),
            ("ପୌଣେ ଛଅଟା", "5:45"),
            ("ପୌଣେ ଏକଟା", "12:45"),
        ],
    )
    def test_time_expressions(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 12: Time Expressions Embedded in Full Sentences
# ==============================================================================
class TestCategory12TimeEmbeddedInSentences:
    """Test clock times embedded in complete natural conversational sentences."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ସେ ଦଶଟା ବେଳେ ଆସିବେ", "ସେ 10:00 ବେଳେ ଆସିବେ"),
            ("ସକାଳ ଆଠଟାରେ ବୈଠକ ଅଛି", "ସକାଳ 8:00ରେ ବୈଠକ ଅଛି"),
            ("ସନ୍ଧ୍ୟା ସାତଟା ବେଳେ ଖେଳ ଆରମ୍ଭ ହେବ", "ସନ୍ଧ୍ୟା 7:00 ବେଳେ ଖେଳ ଆରମ୍ଭ ହେବ"),
            ("ରାତି ଦଶଟାରେ ଶୋଇବାକୁ ଯାଅ", "ରାତି 10:00ରେ ଶୋଇବାକୁ ଯାଅ"),
            ("ଦିନ ବାରଟାରେ ଆମେ ଖାଇବା", "ଦିନ 12:00ରେ ଆମେ ଖାଇବା"),
            ("ଅପରାହ୍ନ ତିନିଟାରେ ଟ୍ରେନ ଅଛି", "ଅପରାହ୍ନ 3:00ରେ ଟ୍ରେନ ଅଛି"),
            ("ସକାଳ ନଅଟା ତିରିଶରେ କ୍ଲାସ ଅଛି", "ସକାଳ 9:30ରେ କ୍ଲାସ ଅଛି"),
            (
                "ସେ ତିନିଟାରୁ ପାଞ୍ଚଟା ପର୍ଯ୍ୟନ୍ତ କାମ କଲେ",
                "ସେ 3:00 ରୁ 5:00 ପର୍ଯ୍ୟନ୍ତ କାମ କଲେ",
            ),
            (
                "ସକାଳ ୧୦ଟାରୁ ସନ୍ଧ୍ୟା ୬ଟା ପର୍ଯ୍ୟନ୍ତ ଦୋକାନ ଖୋଲା",
                "ସକାଳ 10:00 ରୁ ସନ୍ଧ୍ୟା 6:00 ପର୍ଯ୍ୟନ୍ତ ଦୋକାନ ଖୋଲା",
            ),
            ("ସଭା ଦେଢ଼ଟାରେ ଆରମ୍ଭ ହେବ", "ସଭା 1:30ରେ ଆରମ୍ଭ ହେବ"),
            ("ବୈଠକ ସାଢ଼େ ପାଞ୍ଚଟାରେ ସରିଲା", "ବୈଠକ 5:30ରେ ସରିଲା"),
        ],
    )
    def test_time_in_sentences(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 13: Temporal Suffixes and Postpositions
# ==============================================================================
class TestCategory13TemporalSuffixesAndPostpositions:
    """Test attached temporal suffixes: ରେ, ବେଳେ, ପର୍ଯ୍ୟନ୍ତ, ଠାରୁ, ranges."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ପାଞ୍ଚଟାରେ", "5:00ରେ"),
            ("୫ଟାରେ", "5:00ରେ"),
            ("ଆଠଟାରେ", "8:00ରେ"),
            ("ପାଞ୍ଚଟା ବେଳେ", "5:00 ବେଳେ"),
            ("୫ଟା ବେଳେ", "5:00 ବେଳେ"),
            ("ଆଠଟା ବେଳକୁ", "8:00 ବେଳକୁ"),
            ("ପାଞ୍ଚଟା ପର୍ଯ୍ୟନ୍ତ", "5:00 ପର୍ଯ୍ୟନ୍ତ"),
            ("ଦଶଟା ପର୍ଯ୍ୟନ୍ତ", "10:00 ପର୍ଯ୍ୟନ୍ତ"),
            ("୩ଟାରୁ ୫ଟା", "3:00 ରୁ 5:00"),
            ("ଦଶଟାରୁ ବାରଟା", "10:00 ରୁ 12:00"),
            ("ତିନିଟା ଠାରୁ ପାଞ୍ଚଟା", "3:00 ଠାରୁ 5:00"),
        ],
    )
    def test_temporal_suffixes(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 14: Colloquial Forms
# ==============================================================================
class TestCategory14ColloquialForms:
    """Test colloquial Odia contractions, stems, and durations."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଛ'ଟି କଲମ", "6ଟି କଲମ"),
            ("ଛ'ଟା ବେଳେ", "6:00 ବେଳେ"),
            ("ନ'ଜଣ ଲୋକ", "9ଜଣ ଲୋକ"),
            ("ନ'ଟା ଫଳ", "9ଟା ଫଳ"),
            ("ଛ' ବାଜିଛି", "6:00"),
            ("ନ' ବାଜିଲା", "9:00"),
            ("ଦେଢ଼ ଘଣ୍ଟା", "1:30 ଘଣ୍ଟା"),
            ("ଅଢ଼େଇ ଘଣ୍ଟା", "2:30 ଘଣ୍ଟା"),
            ("ସାଢ଼େ ପାଞ୍ଚ ଘଣ୍ଟା", "5:30 ଘଣ୍ଟା"),
            ("ସବା ଘଣ୍ଟା", "1:15 ଘଣ୍ଟା"),
        ],
    )
    def test_colloquial_forms(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 15: Cross-Script English Number Words
# ==============================================================================
class TestCategory15CrossScriptEnglishNumbers:
    """Test English number words transcribed in Odia script."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ୱାନ", "1"),
            ("ଟୁ", "2"),
            ("ଥ୍ରୀ", "3"),
            ("ଫୋର", "4"),
            ("ଫାଇଭ", "5"),
            ("ସିକ୍ସ", "6"),
            ("ସେଭେନ", "7"),
            ("ଏଇଟ", "8"),
            ("ନାଇନ", "9"),
            ("ଟେନ", "10"),
            ("ଟ୍ୱେଣ୍ଟି", "20"),
            ("ଥର୍ଟି", "30"),
            ("ଫୋର୍ଟି", "40"),
            ("ଫର୍ଟି", "40"),
            ("ଫିଫ୍ଟି", "50"),
            ("ସିକ୍ସଟି", "60"),
            ("ସେଭେଣ୍ଟି", "70"),
            ("ଏଇଟୀ", "80"),
            ("ନାଇଣ୍ଟି", "90"),
            ("ଟ୍ୱେଣ୍ଟି ଫାଇଭ", "25"),
            ("ଫୋର୍ଟି ଫାଇଭ", "45"),
            ("ନାଇନଟିନ ଫୋର୍ଟି ସେଭେନ", "1947"),
            ("ଟ୍ୱେଣ୍ଟି ଟ୍ୱେଣ୍ଟି", "2020"),
            ("ଟ୍ୱେଣ୍ଟି ଟ୍ୱେଣ୍ଟି ସିକ୍ସ", "2026"),
            ("ଟେନ ଫିଫ୍ଟିନ", "10:15"),
            ("ଟ୍ୱେଲଭ ଥର୍ଟି", "12:30"),
        ],
    )
    def test_cross_script_numbers(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 16: Code-Mixed Odia-English Sentences
# ==============================================================================
class TestCategory16CodeMixedSentences:
    """Test natural code-mixed Odia-English sentences."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଆମ ପାଖରେ କୋଡ଼ିଏଟି ଲାପଟପ ଅଛି", "ଆମ ପାଖରେ 20ଟି ଲାପଟପ ଅଛି"),
            ("ଅଫିସରେ ଦଶଜଣ ଷ୍ଟାଫ କାମ କରୁଛନ୍ତି", "ଅଫିସରେ 10ଜଣ ଷ୍ଟାଫ କାମ କରୁଛନ୍ତି"),
            ("ମୋର ଟେନ ଫିଫ୍ଟିନରେ ମିଟିଂ ଅଛି", "ମୋର 10:15ରେ ମିଟିଂ ଅଛି"),
            ("ସେ ପାଞ୍ଚଟି ଟିକେଟ ବୁକ କଲେ", "ସେ 5ଟି ଟିକେଟ ବୁକ କଲେ"),
            ("ଟ୍ରେନ ପ୍ଲାଟଫର୍ମ ନମ୍ବର ତିନିକୁ ଆସିବ", "ଟ୍ରେନ ପ୍ଲାଟଫର୍ମ ନମ୍ବର 3କୁ ଆସିବ"),
            ("ୱାନ ହଣ୍ଡ୍ରେଡ ଏଣ୍ଡ ଫିଫ୍ଟି ସେଭେନ ଟଙ୍କା", "₹157"),
            ("ୱାନ ଥାଉଜେଣ୍ଡ ଏଣ୍ଡ ଫିଫ୍ଟି ଟଙ୍କା", "₹1,050"),
        ],
    )
    def test_code_mixed_sentences(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 17: Reduplication (Protected Repetitions)
# ==============================================================================
class TestCategory17Reduplication:
    """Test protected numeric repetitions and reduplications."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଦୁଇ-ଦୁଇଟି", "ଦୁଇ-ଦୁଇଟି"),
            ("ଦୁଇ-ଦୁଇ", "ଦୁଇ-ଦୁଇ"),
            ("ତିନି-ତିନି", "ତିନି-ତିନି"),
            ("ଚାରି-ଚାରି", "ଚାରି-ଚାରି"),
            ("ପାଞ୍ଚ-ପାଞ୍ଚ", "ପାଞ୍ଚ-ପାଞ୍ଚ"),
            ("ଶହ-ଶହ", "ଶହ-ଶହ"),
            ("ହଜାର-ହଜାର", "ହଜାର-ହଜାର"),
            ("ଲକ୍ଷ-ଲକ୍ଷ", "ଲକ୍ଷ-ଲକ୍ଷ"),
            ("କୋଟି-କୋଟି", "କୋଟି-କୋଟି"),
            ("ଦୁଇ ଦୁଇ ଜଣ ଆସିଲେ", "ଦୁଇ-ଦୁଇ ଜଣ ଆସିଲେ"),
            ("ତିନି ତିନି ଜଣ ଛିଡ଼ା ହେଲେ", "ତିନି-ତିନି ଜଣ ଛିଡ଼ା ହେଲେ"),
            (
                "ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ଦୁଇ ଦୁଇଟି ବହି ଦିଅ",
                "ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ଦୁଇ-ଦୁଇଟି ବହି ଦିଅ",
            ),
        ],
    )
    def test_reduplication(self, itn: OdiaITN, input_text: str, expected: str) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 18: Idiom Protection
# ==============================================================================
class TestCategory18IdiomProtection:
    """Test protection of Odia idiomatic number phrases."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଏକ ଏକ କରି", "ଏକ ଏକ କରି"),
            ("ଏକ-ଏକ କରି", "ଏକ-ଏକ କରି"),
            ("ଗୋଟିଏ ଗୋଟିଏ କରି", "ଗୋଟିଏ ଗୋଟିଏ କରି"),
            ("ଗୋଟେ ଗୋଟେ କରି", "ଗୋଟେ ଗୋଟେ କରି"),
            ("ଜଣ ଜଣ କରି", "ଜଣ ଜଣ କରି"),
            ("ଜଣେ ଜଣେ କରି", "ଜଣେ ଜଣେ କରି"),
            ("ଜଣ ପିଛା", "ଜଣ ପିଛା"),
            ("ଜଣେ ପିଛା", "ଜଣେ ପିଛା"),
            ("ଏକା ଏକା", "ଏକା ଏକା"),
            ("ଗୋଟିଏ ନା ଗୋଟିଏ ଦିନ", "ଗୋଟିଏ ନା ଗୋଟିଏ ଦିନ"),
            ("ଗୋଟିଏ ନା ଗୋଟିଏ", "ଗୋଟିଏ ନା ଗୋଟିଏ"),
            ("ଗୋଟେ ନା ଗୋଟେ", "ଗୋଟେ ନା ଗୋଟେ"),
            ("ଏକ ନା ଏକ", "ଏକ ନା ଏକ"),
            ("ଏକାଠି", "ଏକାଠି"),
            ("ଏକାଥରେ", "ଏକାଥରେ"),
        ],
    )
    def test_idiom_protection(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 19: Greeting and Ordinary Natural Prose Protection
# ==============================================================================
class TestCategory19GreetingAndProseProtection:
    """Test that greetings, questions, commands, and non-numeric prose remain untouched."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ନମସ୍କାର, ଆପଣ କେମିତି ଅଛନ୍ତି?", "ନମସ୍କାର, ଆପଣ କେମିତି ଅଛନ୍ତି?"),
            ("ଧନ୍ୟବାଦ, ବହୁତ ଭଲ ଲାଗିଲା", "ଧନ୍ୟବାଦ, ବହୁତ ଭଲ ଲାଗିଲା"),
            ("ଶୁଭ ସକାଳ, ସମସ୍ତଙ୍କୁ ସ୍ୱାଗତ", "ଶୁଭ ସକାଳ, ସମସ୍ତଙ୍କୁ ସ୍ୱାଗତ"),
            ("ଆପଣ କେଉଁଠାକୁ ଯାଉଛନ୍ତି?", "ଆପଣ କେଉଁଠାକୁ ଯାଉଛନ୍ତି?"),
            ("କାଲି ସକାଳେ ଦେଖା ହେବ", "କାଲି ସକାଳେ ଦେଖା ହେବ"),
            ("ସେ ଆସିଲେ ଏବଂ ଗଲେ", "ସେ ଆସିଲେ ଏବଂ ଗଲେ"),
            ("ଘର ବାଟ କଟକ", "ଘର ବାଟ କଟକ"),
            ("ସେମାନେ ଚାରିଆଡ଼େ ଖୋଜିଲେ", "ସେମାନେ ଚାରିଆଡ଼େ ଖୋଜିଲେ"),
            ("ମୁଁ ବ୍ୟାଙ୍କ ଗଲି", "ମୁଁ ବ୍ୟାଙ୍କ ଗଲି"),
            ("ଆମ ଗ୍ରାମ ବହୁତ ସୁନ୍ଦର", "ଆମ ଗ୍ରାମ ବହୁତ ସୁନ୍ଦର"),
            ("ସେ ଜଣେ ଶିକ୍ଷକ ଅଟନ୍ତି", "ସେ ଜଣେ ଶିକ୍ଷକ ଅଟନ୍ତି"),
            ("ମୁଁ ଜଣେ ଡାକ୍ତର ଅଟେ", "ମୁଁ ଜଣେ ଡାକ୍ତର ଅଟେ"),
        ],
    )
    def test_prose_protection(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 20: Proper Noun and Non-Number Word Protection
# ==============================================================================
class TestCategory20ProperNounProtection:
    """Test that words resembling number suffixes or scales are never corrupted."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଆଜି ପାର୍ଟି ଅଛି", "ଆଜି ପାର୍ଟି ଅଛି"),
            ("କାଲି ସ୍କୁଲ ଛୁଟି ଅଛି", "କାଲି ସ୍କୁଲ ଛୁଟି ଅଛି"),
            ("ସେ ଗରମ ରୁଟି ଖାଇଲେ", "ସେ ଗରମ ରୁଟି ଖାଇଲେ"),
            ("ମାଟି ଘର ସୁରକ୍ଷିତ", "ମାଟି ଘର ସୁରକ୍ଷିତ"),
            ("କାଠ କଟା ହେଲା", "କାଠ କଟା ହେଲା"),
            ("ମୋର ଛୋଟା ଭାଇ ଅଛି", "ମୋର ଛୋଟା ଭାଇ ଅଛି"),
            ("ମୋଟା ଲୋକ ଦୌଡ଼ିଲା", "ମୋଟା ଲୋକ ଦୌଡ଼ିଲା"),
            ("ଘଣ୍ଟା ବାଜିଲା", "ଘଣ୍ଟା ବାଜିଲା"),
            ("ଝାଡ଼ଖଣ୍ଡର ରାଜଧାନୀ ରାଞ୍ଚି ଅଟେ", "ଝାଡ଼ଖଣ୍ଡର ରାଜଧାନୀ ରାଞ୍ଚି ଅଟେ"),
            ("ଉତ୍ତରାଖଣ୍ଡ ଯାତ୍ରା ଭଲ ଥିଲା", "ଉତ୍ତରାଖଣ୍ଡ ଯାତ୍ରା ଭଲ ଥିଲା"),
            ("କିଛି ଅଜଣା ଶବ୍ଦ ଏଠାରେ ଅଛି", "କିଛି ଅଜଣା ଶବ୍ଦ ଏଠାରେ ଅଛି"),
            ("କଟକରୁ ଭୁବନେଶ୍ୱର", "କଟକରୁ ଭୁବନେଶ୍ୱର"),
            ("ରାମ ଏଣ୍ଡ ହରି", "ରାମ ଏଣ୍ଡ ହରି"),
            ("ଗ୍ରାମ ପଞ୍ଚାୟତ ବୈଠକ", "ଗ୍ରାମ ପଞ୍ଚାୟତ ବୈଠକ"),
        ],
    )
    def test_proper_nouns_and_homophones(
        self, itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 21: ASCII Digit Policy
# ==============================================================================
class TestCategory21AsciiDigitPolicy:
    """Test that native Odia digits are normalized to ASCII digits 0-9."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ମୋ ପାଖରେ ୫ଟି ବହି ଅଛି", "ମୋ ପାଖରେ 5ଟି ବହି ଅଛି"),
            ("୫ଜଣ ଛାତ୍ର ଆସିଲେ", "5ଜଣ ଛାତ୍ର ଆସିଲେ"),
            ("୧୦ଟା ଗାଡି ଯାଉଛି", "10ଟା ଗାଡି ଯାଉଛି"),
            ("୫ଟା", "5ଟା"),
            ("ସେଠାରେ ୨୫ଟି ଗଛ ଅଛି", "ସେଠାରେ 25ଟି ଗଛ ଅଛି"),
            ("୫୦ କିମି", "50 km"),
            ("୧୦୦ ମିଟର", "100 m"),
            ("୨୫ କେଜି", "25 kg"),
            ("୫୦୦ ଟଙ୍କା", "₹500"),
            ("ପୃଷ୍ଠା ୨୩", "ପୃଷ୍ଠା 23"),
            ("୧୫ ଅଗଷ୍ଟ ୧୯୪୭", "15 ଅଗଷ୍ଟ 1947"),
            ("୨୬ ଜାନୁଆରୀ ୧୯୫୦", "26 ଜାନୁଆରୀ 1950"),
        ],
    )
    def test_ascii_digits(self, itn: OdiaITN, input_text: str, expected: str) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 22: Leading-Zero Preservation
# ==============================================================================
class TestCategory22LeadingZeroPreservation:
    """Test that leading zeros are strictly preserved in identifiers and codes."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଓଟିପି ୦୧୨୩", "ଓଟିପି 0123"),
            ("ଓଟିପି ୦୫୨୧", "ଓଟିପି 0521"),
            ("କୋଡ ୦୦୭", "କୋଡ 007"),
            ("ରୁମ ନମ୍ବର ୦୫", "ରୁମ ନମ୍ବର 05"),
            ("ପିନ୍ ୦୮୯୨", "ପିନ୍ 0892"),
            ("ଆଇଡି ୦୦୧", "ଆଇଡି 001"),
            ("ଓଟିପି ଶୂନ ପାଞ୍ଚ ଦୁଇ ଏକ", "ଓଟିପି 0521"),
            ("ଓଟିପି 0123", "ଓଟିପି 0123"),
        ],
    )
    def test_leading_zeros(self, itn: OdiaITN, input_text: str, expected: str) -> None:
        assert itn.normalize(input_text) == expected


# ==============================================================================
# Category 23: Public API Consistency
# ==============================================================================
class TestCategory23PublicApiConsistency:
    """Verify that all 5 public Odia API entry points produce identical output."""

    @pytest.mark.parametrize(
        "text",
        [
            "ମୋ ପାଖରେ ପାଞ୍ଚଟି ବହି ଅଛି",
            "ସେଠାରେ ଦୁଇ ଶହ ପଚାଶଟି ଗାଡି ଅଛି",
            "ତିନିଜଣ ଲୋକ ଆସିଲେ",
            "ସକାଳ ଆଠଟାରେ ବୈଠକ ଅଛି",
            "ପାଞ୍ଚଟା ବାଜିଛି",
            "ମୋ ପାଖରେ ପାଞ୍ଚ ଟଙ୍କା ଅଛି",
            "ଓଟିପି ୦୧୨୩",
            "ଆଜି ପାର୍ଟି ଅଛି",
            "ନମସ୍କାର, ଆପଣ କେମିତି ଅଛନ୍ତି?",
            "ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ଦୁଇ ଦୁଇଟି ବହି ଦିଅ",
        ],
    )
    def test_all_entry_points_consistent(self, text: str) -> None:
        r1 = normalize_text(text, language="or")
        r2 = IndicITN(lang="or").normalize(text)
        r3 = auto_normalize_text(text)
        r4 = IndicITN().auto_normalize(text)
        r5 = OdiaITN().normalize(text)

        assert r1 == r2, f"normalize_text != IndicITN(lang='or') for '{text}'"
        assert r2 == r5, f"IndicITN(lang='or') != OdiaITN for '{text}'"
        assert r3 == r1, f"auto_normalize_text != normalize_text for '{text}'"
        assert r4 == r1, f"IndicITN().auto_normalize != normalize_text for '{text}'"
