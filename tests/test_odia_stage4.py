"""Odia ITN Stage 4 Comprehensive Regression and Hardening Test Suite.

Covers:
1. Protected Odia demonstratives in initial, medial, and final positions.
2. Inflected demonstratives with case markers (-ର, -ରେ, -କୁ, -ରୁ).
3. Interrogative, relative, and plural demonstrative forms.
4. Sentences containing BOTH demonstratives AND legitimate numbers.
5. Cross-script English numbers with attached Odia classifiers (-ଟି, -ଟା, -ଜଣ).
6. Cross-script -ty vs digit+ଟି disambiguation (forty vs four-ti, seventy vs seven-ti, etc.).
7. Cross-script -teen numbers vs inflected number words.
8. Complete set of literary Odia numbers with dirgha-ikara ୀ (59, 60-79).
9. Literary compound numbers and currency expressions.
10. Clock times with standard temporal verb conjugations (ବାଜିଲେ, ବାଜିବ, etc.).
11. Preservation of ordinary prose, idioms, and reduplications.
12. 100% public API consistency across all 5 supported Odia entry points.
"""

import pytest
from indic_itn import IndicITN, OdiaITN, auto_normalize_text, normalize_text


@pytest.fixture
def itn_or() -> IndicITN:
    return IndicITN(lang="or")


@pytest.fixture
def odia_itn() -> OdiaITN:
    return OdiaITN()


# ==============================================================================
# Category 1: Protected Demonstratives (Initial, Medial, Final)
# ==============================================================================
class TestDemonstrativesPositions:
    """Ordinary Odia demonstratives must never normalize into numbers."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Sentence-initial
            ("ଏଇଟା ମୋ ବହି", "ଏଇଟା ମୋ ବହି"),
            ("ଏଇଟି ତୁମର କଲମ", "ଏଇଟି ତୁମର କଲମ"),
            ("ସେଇଟା ମୋ ଘର", "ସେଇଟା ମୋ ଘର"),
            ("ସେଇଟି ତାଙ୍କ ଗାଡ଼ି", "ସେଇଟି ତାଙ୍କ ଗାଡ଼ି"),
            ("ଏଟା ଠିକ୍ ନୁହେଁ", "ଏଟା ଠିକ୍ ନୁହେଁ"),
            ("ଏଟି ତାଙ୍କର ସାଇକେଲ", "ଏଟି ତାଙ୍କର ସାଇକେଲ"),
            ("ସେଟା ବହୁତ ଭଲ", "ସେଟା ବହୁତ ଭଲ"),
            ("ସେଟି କାହାର କଲମ", "ସେଟି କାହାର କଲମ"),
            # Sentence-medial
            ("ମୋତେ ଏଇଟା ଦିଅନ୍ତୁ", "ମୋତେ ଏଇଟା ଦିଅନ୍ତୁ"),
            ("ସେ ଏଇଟି ପସନ୍ଦ କଲେ", "ସେ ଏଇଟି ପସନ୍ଦ କଲେ"),
            ("ଆମେ ସେଇଟା ଦେଖିଲୁ", "ଆମେ ସେଇଟା ଦେଖିଲୁ"),
            ("ସେମାନେ ସେଇଟି କିଣିଲେ", "ସେମାନେ ସେଇଟି କିଣିଲେ"),
            ("ତୁମେ ଏଟା ବୁଝିଲ କି", "ତୁମେ ଏଟା ବୁଝିଲ କି"),
            ("ଆପଣ ସେଟା ଜାଣନ୍ତି", "ଆପଣ ସେଟା ଜାଣନ୍ତି"),
            # Sentence-final
            ("ମୁଁ ଚାହେଁ ଏଇଟା", "ମୁଁ ଚାହେଁ ଏଇଟା"),
            ("ତୁମେ ନିଅ ଏଇଟି", "ତୁମେ ନିଅ ଏଇଟି"),
            ("ସେ ନେଲେ ସେଇଟା", "ସେ ନେଲେ ସେଇଟା"),
            ("ଆମେ ପାଇଲୁ ସେଇଟି", "ଆମେ ପାଇଲୁ ସେଇଟି"),
            ("ସେ କହିଲେ ଏଟା", "ସେ କହିଲେ ଏଟା"),
            ("ଆମେ ରଖିଲୁ ସେଟା", "ଆମେ ରଖିଲୁ ସେଟା"),
        ],
    )
    def test_demonstrative_positions(
        self, odia_itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert odia_itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category 2: Inflected Demonstratives with Case Markers
# ==============================================================================
class TestInflectedDemonstratives:
    """Inflected demonstratives (-ର, -ରେ, -କୁ, -ରୁ) must remain ordinary prose."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Genitive (-ର)
            ("ଏଇଟାର ରଙ୍ଗ ନାଲି", "ଏଇଟାର ରଙ୍ଗ ନାଲି"),
            ("ଏଇଟିର ଦାମ କେତେ", "ଏଇଟିର ଦାମ କେତେ"),
            ("ସେଇଟାର ମୂଲ୍ୟ ଅଧିକ", "ସେଇଟାର ମୂଲ୍ୟ ଅଧିକ"),
            ("ସେଇଟିର ଆକାର ଛୋଟ", "ସେଇଟିର ଆକାର ଛୋଟ"),
            ("ଏଟାର ଗଠନ ଭଲ", "ଏଟାର ଗଠନ ଭଲ"),
            ("ସେଟାର ଉପକାରିତା ବହୁତ", "ସେଟାର ଉପକାରିତା ବହୁତ"),
            # Locative (-ରେ)
            ("ଏଇଟାରେ କିଛି ନାହିଁ", "ଏଇଟାରେ କିଛି ନାହିଁ"),
            ("ଏଇଟିରେ ପାଣି ଅଛି", "ଏଇଟିରେ ପାଣି ଅଛି"),
            ("ସେଇଟାରେ ତେଲ ଅଛି", "ସେଇଟାରେ ତେଲ ଅଛି"),
            ("ସେଇଟିରେ କଲମ ରଖ", "ସେଇଟିରେ କଲମ ରଖ"),
            ("ଏଟାରେ କଣ ଅଛି", "ଏଟାରେ କଣ ଅଛି"),
            ("ସେଟାରେ ଧୂଳି ଜମିଛି", "ସେଟାରେ ଧୂଳି ଜମିଛି"),
            # Dative/Accusative (-କୁ)
            ("ଏଇଟାକୁ ସଫା କର", "ଏଇଟାକୁ ସଫା କର"),
            ("ଏଇଟିକୁ ଏଠି ରଖ", "ଏଇଟିକୁ ଏଠି ରଖ"),
            ("ସେଇଟାକୁ ଆଣନ୍ତୁ", "ସେଇଟାକୁ ଆଣନ୍ତୁ"),
            ("ସେଇଟିକୁ ଦେଖନ୍ତୁ", "ସେଇଟିକୁ ଦେଖନ୍ତୁ"),
            ("ଏଟାକୁ ବନ୍ଦ କର", "ଏଟାକୁ ବନ୍ଦ କର"),
            ("ସେଟାକୁ ଧ୍ୟାନ ଦିଅ", "ସେଟାକୁ ଧ୍ୟାନ ଦିଅ"),
            # Ablative (-ରୁ)
            ("ଏଇଟାରୁ କିଛି ମିଳିବ ନାହିଁ", "ଏଇଟାରୁ କିଛି ମିଳିବ ନାହିଁ"),
            ("ଏଇଟିରୁ ପାଣି ପଡୁଛି", "ଏଇଟିରୁ ପାଣି ପଡୁଛି"),
            ("ସେଇଟାରୁ ଗନ୍ଧ ଆସୁଛି", "ସେଇଟାରୁ ଗନ୍ଧ ଆସୁଛି"),
            ("ସେଇଟିରୁ ସଫା କରନ୍ତୁ", "ସେଇଟିରୁ ସଫା କରନ୍ତୁ"),
            ("ଏଟାରୁ ଦୂରେଇ ରୁହ", "ଏଟାରୁ ଦୂରେଇ ରୁହ"),
            ("ସେଟାରୁ ଲାଭ ହେବ", "ସେଟାରୁ ଲାଭ ହେବ"),
        ],
    )
    def test_inflected_demonstratives(
        self, odia_itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert odia_itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category 3: Interrogative, Relative, and Adverbial Pronouns
# ==============================================================================
class TestPronounsAndDeterminers:
    """Interrogative, relative, locative, and manner determiners."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("କେଉଁଟା ତୁମର ବହି", "କେଉଁଟା ତୁମର ବହି"),
            ("କେଉଁଟି ଭଲ ଅଟେ", "କେଉଁଟି ଭଲ ଅଟେ"),
            ("କୋଉଟା ଆଣିବୁ", "କୋଉଟା ଆଣିବୁ"),
            ("କୋଉଟି ନେବ", "କୋଉଟି ନେବ"),
            ("କେଉଁଟାରେ ଅଛି", "କେଉଁଟାରେ ଅଛି"),
            ("କେଉଁଟିକୁ ଦେବ", "କେଉଁଟିକୁ ଦେବ"),
            ("କୋଉଟାରୁ ଆସିଲା", "କୋଉଟାରୁ ଆସିଲା"),
            ("ଯେଉଁଟା ଇଚ୍ଛା ନିଅ", "ଯେଉଁଟା ଇଚ୍ଛା ନିଅ"),
            ("ଯେଉଁଟି ଦରକାର କୁହ", "ଯେଉଁଟି ଦରକାର କୁହ"),
            ("ଯୋଉଟା ପସନ୍ଦ ରଖ", "ଯୋଉଟା ପସନ୍ଦ ରଖ"),
            ("ଯୋଉଟି ଠିକ୍ ଲାଗୁଛି", "ଯୋଉଟି ଠିକ୍ ଲାଗୁଛି"),
            ("ଏଗୁଡ଼ିକ ଆମର", "ଏଗୁଡ଼ିକ ଆମର"),
            ("ସେଗୁଡ଼ିକ ତାଙ୍କର", "ସେଗୁଡ଼ିକ ତାଙ୍କର"),
            ("ଏଇଠି ବସନ୍ତୁ", "ଏଇଠି ବସନ୍ତୁ"),
            ("ଏଇଠାରେ ରୁହନ୍ତୁ", "ଏଇଠାରେ ରୁହନ୍ତୁ"),
            ("ଏଇଠୁ ଯାଆନ୍ତୁ", "ଏଇଠୁ ଯାଆନ୍ତୁ"),
            ("ଏଇଠାରୁ ଦୂର", "ଏଇଠାରୁ ଦୂର"),
            ("ସେଇଠି ଅଛି", "ସେଇଠି ଅଛି"),
            ("ସେଇଠାରେ ଦେଖ", "ସେଇଠାରେ ଦେଖ"),
            ("ସେଇଠୁ ଆଣ", "ସେଇଠୁ ଆଣ"),
            ("ସେଇଠାରୁ ନିଅ", "ସେଇଠାରୁ ନିଅ"),
            ("ଏଇପରି କରନ୍ତୁ", "ଏଇପରି କରନ୍ତୁ"),
            ("ଏଇଭଳି ହେଲା", "ଏଇଭଳି ହେଲା"),
            ("ସେଇପରି କଥା", "ସେଇପରି କଥା"),
            ("ସେଇଭଳି ଦିଶୁଛି", "ସେଇଭଳି ଦିଶୁଛି"),
            ("ଏଇଥର ଆସିବି", "ଏଇଥର ଆସିବି"),
            ("ଏଇଥିପାଇଁ ହେଲା", "ଏଇଥିପାଇଁ ହେଲା"),
            ("ଏଇଥିରେ ରଖନ୍ତୁ", "ଏଇଥିରେ ରଖନ୍ତୁ"),
            ("ଏଇଥିରୁ ନିଅନ୍ତୁ", "ଏଇଥିରୁ ନିଅନ୍ତୁ"),
            ("ଏଇ ବହି ମୋର", "ଏଇ ବହି ମୋର"),
            ("ସେଇ ଘର ତାଙ୍କର", "ସେଇ ଘର ତାଙ୍କର"),
        ],
    )
    def test_pronouns_and_determiners(
        self, odia_itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert odia_itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category 4: Sentences with BOTH Demonstratives AND Valid Numbers
# ==============================================================================
class TestMixedDemonstrativesAndNumbers:
    """Demonstratives are preserved while numbers elsewhere are normalized."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଏଇଟାରେ ତିନୋଟି କଲମ ଅଛି", "ଏଇଟାରେ 3ଟି କଲମ ଅଛି"),
            ("ସେଇଟାରେ ପାଞ୍ଚଟି ବହି ରଖ", "ସେଇଟାରେ 5ଟି ବହି ରଖ"),
            ("ଏଇଟିର ଦାମ ପଚାଶ ଟଙ୍କା", "ଏଇଟିର ଦାମ ₹50"),
            ("ସେଇଟିର ମୂଲ୍ୟ ଏକ ଶହ ଟଙ୍କା", "ସେଇଟିର ମୂଲ୍ୟ ₹100"),
            ("ଏଇଟାକୁ ଦୁଇ ଖଣ୍ଡ କର", "ଏଇଟାକୁ 2 ଖଣ୍ଡ କର"),
            ("କେଉଁଟାରେ ଚାରୋଟି ପେନ୍ ଅଛି", "କେଉଁଟାରେ 4ଟି ପେନ୍ ଅଛି"),
            ("ଏଇ ବାକ୍ସରେ ଦଶଟି ଆମ୍ବ ଅଛି", "ଏଇ ବାକ୍ସରେ 10ଟି ଆମ୍ବ ଅଛି"),
            ("ସେଇ ଥାକରେ କୋଡ଼ିଏଟି ବହି ଅଛି", "ସେଇ ଥାକରେ 20ଟି ବହି ଅଛି"),
            ("ଏଇଟା ମୋର ତିନି ନମ୍ବର ଘର", "ଏଇଟା ମୋର 3 ନମ୍ବର ଘର"),
            ("ସେଇଟା ତାଙ୍କର ଦୁଇଟି କାର୍", "ସେଇଟା ତାଙ୍କର 2ଟି କାର୍"),
            ("ଏଇଟିରେ ଛଅଟି ଆପଲ୍ ଅଛି", "ଏଇଟିରେ 6ଟି ଆପଲ୍ ଅଛି"),
            ("ସେଇଟିରୁ ସାତଟି କଲମ ବାହାର କର", "ସେଇଟିରୁ 7ଟି କଲମ ବାହାର କର"),
            ("ଏଇଟାରେ ବାରଟି କମଳା ଅଛି", "ଏଇଟାରେ 12ଟି କମଳା ଅଛି"),
            ("ସେଇଟାରେ ପନ୍ଦରଟି ପୁସ୍ତକ ଅଛି", "ସେଇଟାରେ 15ଟି ପୁସ୍ତକ ଅଛି"),
        ],
    )
    def test_mixed_demonstratives_and_numbers(
        self, odia_itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert odia_itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category 5: Cross-Script English Numbers with Classifiers
# ==============================================================================
class TestCrossScriptWithClassifiers:
    """Attached Odia classifiers must be preserved on English number words."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ବ୍ୟାଗରେ ନାଇନଟି ପୁସ୍ତକ ଅଛି", "ବ୍ୟାଗରେ 9ଟି ପୁସ୍ତକ ଅଛି"),
            ("କୋଠରୀରେ ଇଲେଭେନଟି ଚେୟାର ଅଛି", "କୋଠରୀରେ 11ଟି ଚେୟାର ଅଛି"),
            ("ସେ ଟ୍ୱେଲଭଟି ଅଣ୍ଡା ଆଣିଲେ", "ସେ 12ଟି ଅଣ୍ଡା ଆଣିଲେ"),
            ("ରାସ୍ତାରେ ଫୋରଟି କାର୍ ଅଛି", "ରାସ୍ତାରେ 4ଟି କାର୍ ଅଛି"),
            ("ଟେବୁଲ୍ ଉପରେ ୱାନଟି ପେନ୍ ଅଛି", "ଟେବୁଲ୍ ଉପରେ 1ଟି ପେନ୍ ଅଛି"),
            ("ଦୋକାନରେ ଟୁଟି ଘଣ୍ଟା ଅଛି", "ଦୋକାନରେ 2ଟି ଘଣ୍ଟା ଅଛି"),
            ("ବାକ୍ସରେ ଥ୍ରୀଟି ବଲ୍ ଅଛି", "ବାକ୍ସରେ 3ଟି ବଲ୍ ଅଛି"),
            ("ପ୍ଲେଟରେ ଫାଇଭଟି ଫଳ ଅଛି", "ପ୍ଲେଟରେ 5ଟି ଫଳ ଅଛି"),
            ("ଗ୍ୟାରେଜରେ ଟେନଟି ସାଇକେଲ ଅଛି", "ଗ୍ୟାରେଜରେ 10ଟି ସାଇକେଲ ଅଛି"),
            ("ଆଲମାରୀରେ ଟ୍ୱେଣ୍ଟିଟି ବହି ଅଛି", "ଆଲମାରୀରେ 20ଟି ବହି ଅଛି"),
            ("ଡେସ୍କରେ ଥର୍ଟିଟି କଲମ ଅଛି", "ଡେସ୍କରେ 30ଟି କଲମ ଅଛି"),
            ("ପାର୍କିଂରେ ଫୋର୍ଟିଟି ଗାଡ଼ି ଅଛି", "ପାର୍କିଂରେ 40ଟି ଗାଡ଼ି ଅଛି"),
            ("ଶ୍ରେଣୀରେ ଫିଫ୍ଟିଟି ପିଲା ଅଛନ୍ତି", "ଶ୍ରେଣୀରେ 50ଟି ପିଲା ଅଛନ୍ତି"),
            ("ହଲରେ ସିକ୍ସଟିଟି କୁର୍ସି ଅଛି", "ହଲରେ 60ଟି କୁର୍ସି ଅଛି"),
            ("ଟୁଜଣ ଛାତ୍ର ଆସିଲେ", "2ଜଣ ଛାତ୍ର ଆସିଲେ"),
            ("ଥ୍ରୀଜଣ ଶିକ୍ଷକ ଉପସ୍ଥିତ ଥିଲେ", "3ଜଣ ଶିକ୍ଷକ ଉପସ୍ଥିତ ଥିଲେ"),
            ("ଫୋରଜଣ ଲୋକ ଛିଡ଼ା ହୋଇଛନ୍ତି", "4ଜଣ ଲୋକ ଛିଡ଼ା ହୋଇଛନ୍ତି"),
            ("ଫାଇଭଜଣ ଖେଳାଳି ପଡ଼ିଆରେ ଅଛନ୍ତି", "5ଜଣ ଖେଳାଳି ପଡ଼ିଆରେ ଅଛନ୍ତି"),
        ],
    )
    def test_cross_script_classifiers(
        self, odia_itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert odia_itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category 6: Cross-Script -ty vs Digit + ଟି Disambiguation
# ==============================================================================
class TestCrossScriptTyVsClassifierDisambiguation:
    """Ensure -ty numbers (40, 70, 80, 90) and digit+ti (4ଟି, 7ଟି, 8ଟି, 9ଟି) never collide."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Bare -ty numbers
            ("ଟ୍ୱେଣ୍ଟି", "20"),
            ("ଥର୍ଟି", "30"),
            ("ଫୋର୍ଟି", "40"),
            ("ଫର୍ଟି", "40"),
            ("ଫିଫ୍ଟି", "50"),
            ("ସିକ୍ସଟି", "60"),
            ("ସେଭେଣ୍ଟି", "70"),
            ("ଏଇଟୀ", "80"),
            ("ନାଇଣ୍ଟି", "90"),
            # Digit + ti forms
            ("ଫୋରଟି କାର୍", "4ଟି କାର୍"),
            ("ଫୋର୍ଟି ଗାଡ଼ି", "40 ଗାଡ଼ି"),
            ("ସେଭେନଟି ଚୌକି", "7ଟି ଚୌକି"),
            ("ସେଭେଣ୍ଟି ଲୋକ", "70 ଲୋକ"),
            ("ନାଇନଟି ବହି", "9ଟି ବହି"),
            ("ନାଇଣ୍ଟି କଲମ", "90 କଲମ"),
            # Teen numbers
            ("ଥର୍ଟିନ", "13"),
            ("ଫୋର୍ଟିନ", "14"),
            ("ଫିଫ୍ଟିନ", "15"),
            ("ସିକ୍ସଟିନ", "16"),
            ("ସେଭେନଟିନ", "17"),
            ("ଏଇଟିନ", "18"),
            ("ନାଇନଟିନ", "19"),
        ],
    )
    def test_cross_script_disambiguation(
        self, odia_itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert odia_itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category 7: Literary Odia Numbers with Dirgha-Ikara ୀ (59, 60-79)
# ==============================================================================
class TestLiteraryOdiaNumbers:
    """Standard literary Odia spelling variants using dirgha-ikara ୀ."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଅଣଷଠୀ", "59"),
            ("ଉନଷଠୀ", "59"),
            ("ଉଣଷଠି", "59"),
            ("ଉଣଷଠୀ", "59"),
            ("ଷାଠୀ", "60"),
            ("ଏକଷଠୀ", "61"),
            ("ବାଷଠୀ", "62"),
            ("ତେଷଠୀ", "63"),
            ("ଚଉଷଠୀ", "64"),
            ("ପଞ୍ଚଷଠୀ", "65"),
            ("ପଇଁଷଠୀ", "65"),
            ("ଛଅଷଠୀ", "66"),
            ("ଛେଷଠୀ", "66"),
            ("ସତଷଠୀ", "67"),
            ("ଅଠଷଠୀ", "68"),
            ("ଅଣସ୍ତରୀ", "69"),
            ("ଅଣସତୁରୀ", "69"),
            ("ସତୁରୀ", "70"),
            ("ଏକସ୍ତରୀ", "71"),
            ("ଏକସତୁରୀ", "71"),
            ("ବାସ୍ତରୀ", "72"),
            ("ବାସତୁରୀ", "72"),
            ("ତେସ୍ତରୀ", "73"),
            ("ତେସତୁରୀ", "73"),
            ("ଚଉସ୍ତରୀ", "74"),
            ("ଚଉସତୁରୀ", "74"),
            ("ପଞ୍ଚସ୍ତରୀ", "75"),
            ("ପଞ୍ଚସତୁରୀ", "75"),
            ("ଛୟାସ୍ତରୀ", "76"),
            ("ଛଅସତୁରୀ", "76"),
            ("ଛୟାସତୁରୀ", "76"),
            ("ଛୟାସତୁରି", "76"),
            ("ସତସ୍ତରୀ", "77"),
            ("ସତସତୁରୀ", "77"),
            ("ଅଠସ୍ତରୀ", "78"),
            ("ଅଠସତୁରୀ", "78"),
            ("ଅଣଅଶୀ", "79"),
        ],
    )
    def test_literary_odia_numbers(
        self, odia_itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert odia_itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category 8: Literary Compound Numbers and Currency
# ==============================================================================
class TestLiteraryCompoundsAndCurrency:
    """Literary numbers in arithmetic composition and monetary expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            (
                "ତାଙ୍କ ବ୍ୟାଙ୍କ ଖାତାରେ ପଞ୍ଚସ୍ତରୀ ହଜାର ଟଙ୍କା ଅଛି",
                "ତାଙ୍କ ବ୍ୟାଙ୍କ ଖାତାରେ ₹75,000 ଅଛି",
            ),
            ("ବାସ୍ତରୀ ଲକ୍ଷ ଟଙ୍କା", "₹72,00,000"),
            ("ତେସ୍ତରୀ ହଜାର ପାଞ୍ଚ ଶହ", "73500"),
            ("ଏକସ୍ତରୀ ହଜାର ଦୁଇ ଶହ", "71200"),
            ("ଚଉସ୍ତରୀ ଲକ୍ଷ", "7400000"),
            ("ଷାଠୀ ହଜାର ଟଙ୍କା", "₹60,000"),
            ("ସତସ୍ତରୀ କୋଟି ଟଙ୍କା", "₹77,00,00,000"),
            ("ଅଠସ୍ତରୀ ହଜାର ତିନି ଶହ", "78300"),
            ("ଛୟାସ୍ତରୀ ହଜାର ଟଙ୍କା", "₹76,000"),
            ("ବାଷଠୀ ହଜାର ଚାରି ଶହ", "62400"),
            ("ପଞ୍ଚଷଠୀ ଲକ୍ଷ ଟଙ୍କା", "₹65,00,000"),
            ("ଅଣସ୍ତରୀ ହଜାର", "69000"),
        ],
    )
    def test_literary_compounds(
        self, odia_itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert odia_itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category 9: Temporal Verb Conjugations in Clock Time
# ==============================================================================
class TestTemporalVerbsClockTime:
    """Odia temporal verb forms in clock-time expressions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ସେ ତିନିଟା ବାଜିଲେ ବାହାରିବେ", "ସେ 3:00 ବାହାରିବେ"),
            ("ଚାରିଟା ବାଜିଲେ ସଭା ଆରମ୍ଭ ହେବ", "4:00 ସଭା ଆରମ୍ଭ ହେବ"),
            ("ପାଞ୍ଚଟା ବାଜିଲେ ଆମେ ଘରକୁ ଫେରିବୁ", "5:00 ଆମେ ଘରକୁ ଫେରିବୁ"),
            ("ଦୁଇଟା ବାଜିଲେ ଫୋନ କରିବ", "2:00 ଫୋନ କରିବ"),
            ("ଛଅଟା ବାଜିଲେ ଖେଳ ଶେଷ ହେବ", "6:00 ଖେଳ ଶେଷ ହେବ"),
            ("ସାତଟା ବାଜିଲା", "7:00"),
            ("ଆଠଟା ବାଜିଛି", "8:00"),
            ("ଦଶଟା ବାଜୁଛି", "10:00"),
            ("ଏଗାରଟା ବାଜିଥିଲା", "11:00"),
            ("ବାରଟା ବାଜିଲା", "12:00"),
            ("ଦୁଇଟା ବାଜିଛି", "2:00"),
            ("ପାଞ୍ଚଟା ବାଜି ତିରିଶ ମିନିଟ", "5:30"),
            ("ଚାରିଟା ବାଜି ପନ୍ଦର ମିନିଟ", "4:15"),
            ("ନଅଟା ବାଜି ପଞ୍ଚଚାଳିଶ ମିନିଟ", "9:45"),
        ],
    )
    def test_temporal_verbs(
        self, odia_itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert odia_itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category 10: Ordinary Prose, Idioms, and Reduplications
# ==============================================================================
class TestProseAndIdiomPreservation:
    """Non-numeric sentences, idioms, and reduplications must remain untouched."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଆଜି ପାଗ ବହୁତ ଭଲ ଅଛି", "ଆଜି ପାଗ ବହୁତ ଭଲ ଅଛି"),
            ("ସେ ପ୍ରତିଦିନ ସକାଳେ ଚାଲନ୍ତି", "ସେ ପ୍ରତିଦିନ ସକାଳେ ଚାଲନ୍ତି"),
            ("ଏହା ସୁନ୍ଦର ଐତିହାସିକ ସ୍ଥାନ", "ଏହା ସୁନ୍ଦର ଐତିହାସିକ ସ୍ଥାନ"),
            ("ସେମାନେ ନଦୀ କୂଳରେ ବସିଛନ୍ତି", "ସେମାନେ ନଦୀ କୂଳରେ ବସିଛନ୍ତି"),
            ("ଗାଁରେ ଅନେକ ବଡ଼ ବଡ଼ ଗଛ ଅଛି", "ଗାଁରେ ଅନେକ ବଡ଼ ବଡ଼ ଗଛ ଅଛି"),
            ("ମନ୍ଦିର ପ୍ରାଙ୍ଗଣ ବହୁତ ସୁନ୍ଦର", "ମନ୍ଦିର ପ୍ରାଙ୍ଗଣ ବହୁତ ସୁନ୍ଦର"),
            ("ସେ କଠିନ ପରିଶ୍ରମ କରୁଛନ୍ତି", "ସେ କଠିନ ପରିଶ୍ରମ କରୁଛନ୍ତି"),
            ("ପିଲାମାନେ ପଡ଼ିଆରେ ଖେଳୁଛନ୍ତି", "ପିଲାମାନେ ପଡ଼ିଆରେ ଖେଳୁଛନ୍ତି"),
            ("ଶିକ୍ଷକ ଛାତ୍ରମାନଙ୍କୁ ପଢ଼ାଉଛନ୍ତି", "ଶିକ୍ଷକ ଛାତ୍ରମାନଙ୍କୁ ପଢ଼ାଉଛନ୍ତି"),
            ("ଜଣ ଜଣ କରି ଆସନ୍ତୁ", "ଜଣ ଜଣ କରି ଆସନ୍ତୁ"),
            ("ଜଣେ ଜଣେ କରି ଯାଆନ୍ତୁ", "ଜଣେ ଜଣେ କରି ଯାଆନ୍ତୁ"),
            ("ଦୁଇ-ଦୁଇଟି ପୁରସ୍କାର", "ଦୁଇ-ଦୁଇଟି ପୁରସ୍କାର"),
            ("ଗୋଟିଏ ନା ଗୋଟିଏ ଦିନ ସଫଳତା ମିଳିବ", "ଗୋଟିଏ ନା ଗୋଟିଏ ଦିନ ସଫଳତା ମିଳିବ"),
            ("ଏକାଠି ବସନ୍ତୁ", "ଏକାଠି ବସନ୍ତୁ"),
            ("ଏକାଥରେ ସବୁ ସାରିଦେଲେ", "ଏକାଥରେ ସବୁ ସାରିଦେଲେ"),
            ("ପାଞ୍ଚଟା ବାଜିବାକୁ ଦଶ ମିନିଟ", "5 ବାଜିବାକୁ 10 ମିନିଟ"),
        ],
    )
    def test_prose_and_idioms(
        self, odia_itn: OdiaITN, input_text: str, expected: str
    ) -> None:
        assert odia_itn.normalize(input_text) == expected
        assert normalize_text(input_text, language="or") == expected


# ==============================================================================
# Category 11: Public API Consistency
# ==============================================================================
class TestPublicAPIConsistency:
    """All 5 public APIs must produce identical outputs on diverse Odia inputs."""

    @pytest.mark.parametrize(
        "input_text",
        [
            "ଏଇଟା ମୋ ବହି",
            "ଏଇଟି ତୁମର କଲମ",
            "ସେଇଟାରେ ତିନୋଟି କଲମ ଅଛି",
            "ତାଙ୍କ ବ୍ୟାଙ୍କ ଖାତାରେ ପଞ୍ଚସ୍ତରୀ ହଜାର ଟଙ୍କା ଅଛି",
            "ସେ ତିନିଟା ବାଜିଲେ ବାହାରିବେ",
            "ବ୍ୟାଗରେ ନାଇନଟି ପୁସ୍ତକ ଅଛି",
            "କୋଠରୀରେ ଇଲେଭେନଟି ଚେୟାର ଅଛି",
            "ସେ ଟ୍ୱେଲଭଟି ଅଣ୍ଡା ଆଣିଲେ",
            "ରାସ୍ତାରେ ଫୋରଟି କାର୍ ଅଛି",
            "ଗଛରେ ଛଟି ଚଢ଼େଇ ବସିଛନ୍ତି",
            "ନଟି ତାରକା ଆକାଶରେ ଚମକୁଛି",
            "ଆଜି ପାଗ ବହୁତ ଭଲ ଅଛି",
            "ସେଭେଣ୍ଟି ଲୋକ ଆସିଲେ",
            "ପଞ୍ଚସ୍ତରୀ ଟଙ୍କା",
            "ଦୁଇ ଶହ ପଚାଶଟି ଗାଡି",
        ],
    )
    def test_api_consistency(self, input_text: str) -> None:
        out1 = normalize_text(input_text, language="or")
        out2 = IndicITN(lang="or").normalize(input_text)
        out3 = auto_normalize_text(input_text)
        out4 = IndicITN().auto_normalize(input_text)
        out5 = OdiaITN().normalize(input_text)
        assert out1 == out2 == out3 == out4 == out5
