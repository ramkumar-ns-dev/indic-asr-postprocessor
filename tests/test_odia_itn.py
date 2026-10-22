"""Unit and integration test suite for Odia (or) language ITN normalization (Stage 1)."""

import pytest
from indic_itn import (
    IndicITN,
    IndicITNEngine,
    OdiaEntityDetector,
    OdiaITN,
    OdiaTokenizer,
    auto_normalize_text,
    detect_language,
    get_language,
    get_supported_languages,
    list_registered_languages,
    load_odia_resource,
    normalize_text,
)
from indic_itn.core.span import Span
from indic_itn.entities.ordinal import OrdinalEntityHandler
from indic_itn.languages.odia.normalizer import OdiaLanguage
from indic_itn.parsers import OdiaDecimalParser, OdiaNumberParser


class TestOdiaRegistryAndPublicAPI:
    """Test Odia language registration, plugin instantiation, and public API interfaces."""

    def test_odia_registered_in_registry(self) -> None:
        """Verify that 'or' is present in registered languages and resolves to OdiaLanguage."""
        registered = list_registered_languages()
        assert "or" in registered

        plugin = get_language("or")
        assert isinstance(plugin, OdiaLanguage)
        assert plugin.lang_code == "or"

    def test_odia_in_supported_languages(self) -> None:
        """Verify that 'or' is included in get_supported_languages."""
        supported = get_supported_languages()
        assert "or" in supported
        assert IndicITN.get_supported_languages() == supported

    def test_load_odia_resources(self) -> None:
        """Verify loading Odia resources via load_odia_resource."""
        numbers_data = load_odia_resource("numbers")
        assert numbers_data["digits"]["ଶୂନ"] == 0
        assert numbers_data["numbers"]["କୋଡ଼ିଏ"] == 20
        assert numbers_data["hundreds"]["ଶହ"] == 100
        assert numbers_data["multipliers"]["ହଜାର"] == 1000

        ordinals_data = load_odia_resource("ordinals")
        assert ordinals_data["ordinals"]["ପ୍ରଥମ"] == 1
        assert ordinals_data["ordinals"]["ଦଶମ"] == 10

        keywords_data = load_odia_resource("keywords")
        assert "script_range" in keywords_data
        assert "script_digits" in keywords_data
        assert keywords_data["script_digits"]["୧"] == "1"

        temporal_data = load_odia_resource("temporal")
        assert temporal_data["weekdays"]["ସୋମବାର"] == 1

    def test_odia_itn_instantiation(self) -> None:
        """Verify instantiation of OdiaITN and IndicITN with lang='or'."""
        itn1 = OdiaITN()
        assert itn1.lang == "or"
        assert itn1.normalize("ଦୁଇ") == "2"

        itn2 = IndicITN(lang="or")
        assert itn2.lang == "or"
        assert itn2.normalize("ପାଞ୍ଚ ଶହ") == "500"

    def test_direct_component_instantiation(self) -> None:
        """Verify direct instantiation of Odia helper classes."""
        tokenizer = OdiaTokenizer()
        tokens = tokenizer.tokenize("ପାଞ୍ଚ ଶହ")
        assert len(tokens) == 2
        assert tokens[0].text == "ପାଞ୍ଚ"
        assert tokens[1].text == "ଶହ"

        detector = OdiaEntityDetector()
        entities = detector.detect(tokens)
        assert len(entities) == 1
        assert entities[0].entity_type == "number"

        num_parser = OdiaNumberParser()
        assert num_parser.entity_type == "number"

        dec_parser = OdiaDecimalParser()
        assert dec_parser.entity_type == "decimal"

    def test_detect_language_and_auto_normalize_odia(self) -> None:
        """Verify automatic script detection and auto_normalize_text for Odia."""
        text = "ପାଞ୍ଚ ଶହ ପଚାଶ"
        assert detect_language(text) == "or"

        details = detect_language(text, return_details=True)
        assert details.language == "or"
        assert details.script_name == "Odia"
        assert details.is_supported is True
        assert details.is_reliable is True

        assert auto_normalize_text("ଦୁଇ ଶହ ପଚାଶ") == "250"


class TestOdiaCardinalNumbers:
    """Test cardinal numbers from zero through twenty, tens, and compound two-digit numbers."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ଶୂନ", "0"),
            ("ଶୂନ୍ୟ", "0"),
            ("ଜିରୋ", "0"),
            ("ଏକ", "1"),
            ("ଗୋଟିଏ", "1"),
            ("ଗୋଟେ", "1"),
            ("ଦୁଇ", "2"),
            ("ତିନି", "3"),
            ("ଚାରି", "4"),
            ("ପାଞ୍ଚ", "5"),
            ("ଛଅ", "6"),
            ("ଛ", "6"),
            ("ସାତ", "7"),
            ("ଆଠ", "8"),
            ("ନଅ", "9"),
            ("ନ", "9"),
            ("ଦଶ", "10"),
            ("ଏଗାର", "11"),
            ("ବାର", "12"),
            ("ତେର", "13"),
            ("ଚଉଦ", "14"),
            ("ପନ୍ଦର", "15"),
            ("ଷୋହଳ", "16"),
            ("ଷୋଳ", "16"),
            ("ସତର", "17"),
            ("ଅଠର", "18"),
            ("ଅଣେଇଶ", "19"),
            ("ଉଣେଇଶ", "19"),
            ("କୋଡ଼ିଏ", "20"),
            ("କୋଡିଏ", "20"),
            ("ଏକୋଇଶ", "21"),
            ("ଏକେଇଶ", "21"),
            ("ବାଇଶ", "22"),
            ("ତେଇଶ", "23"),
            ("ଚବିଶ", "24"),
            ("ପଚିଶ", "25"),
            ("ଛବିଶ", "26"),
            ("ସତାଇଶ", "27"),
            ("ଅଠାଇଶ", "28"),
            ("ଅଣତିରିଶ", "29"),
            ("ତିରିଶ", "30"),
            ("ତିରିଶି", "30"),
            ("ଏକତିରିଶ", "31"),
            ("ବତିଶ", "32"),
            ("ତେତିଶ", "33"),
            ("ଚଉତିରିଶ", "34"),
            ("ପଞ୍ଚତିରିଶ", "35"),
            ("ଛତିଶ", "36"),
            ("ସଇଁତିରିଶ", "37"),
            ("ଅଠତିରିଶ", "38"),
            ("ଅଣଚାଳିଶ", "39"),
            ("ଚାଳିଶ", "40"),
            ("ଚାଳିଶି", "40"),
            ("ପଚାଶ", "50"),
            ("ଛପନ", "56"),
            ("ଷାଠିଏ", "60"),
            ("ସତୁରି", "70"),
            ("ଅଶୀ", "80"),
            ("ନବେ", "90"),
            ("ନବ୍ବେ", "90"),
            ("ଅନେଶତ", "99"),
        ],
    )
    def test_single_and_compound_cardinals(
        self, input_text: str, expected: str
    ) -> None:
        """Verify conversion of single and compound cardinal number words."""
        assert normalize_text(input_text, language="or") == expected

    def test_cardinal_numbers_in_sentences(self) -> None:
        """Verify cardinal numbers normalized correctly within surrounding sentence context."""
        itn = OdiaITN()
        assert itn.normalize("ମୋ ପାଖରେ କୋଡ଼ିଏ ବହି ଅଛି") == "ମୋ ପାଖରେ 20 ବହି ଅଛି"
        assert itn.normalize("ସେଠାରେ ପଚିଶ ଜଣ ଥିଲେ") == "ସେଠାରେ 25 ଜଣ ଥିଲେ"
        assert itn.normalize("ଏହି ପୁସ୍ତକରେ ଛପନ ପୃଷ୍ଠା ଅଛି") == "ଏହି ପୁସ୍ତକରେ 56 ପୃଷ୍ଠା ଅଛି"

    def test_unrelated_numbers_not_merged(self) -> None:
        """Verify separate number words in a sentence are not merged into a single number."""
        itn = OdiaITN()
        res = itn.normalize("ମୋ ପାଖରେ ଏକ ଫୋନ ଏବଂ ପାଞ୍ଚ ବହି ଅଛି")
        assert res == "ମୋ ପାଖରେ 1 ଫୋନ ଏବଂ 5 ବହି ଅଛି"


class TestOdiaLargeNumberScales:
    """Test hundreds, thousands, lakhs, crores, and multi-scale compositions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Hundreds
            ("ଶହ", "100"),
            ("ଶହେ", "100"),
            ("ଏକ ଶହ", "100"),
            ("ଏକ ଶହେ", "100"),
            ("ଦୁଇ ଶହ", "200"),
            ("ଦୁଇ ଶହେ", "200"),
            ("ଦୁଇଶହ", "200"),
            ("ତିନି ଶହ", "300"),
            ("ଚାରି ଶହ", "400"),
            ("ପାଞ୍ଚ ଶହ", "500"),
            ("ପାଞ୍ଚ ଶହେ", "500"),
            ("ଛଅ ଶହ", "600"),
            ("ସାତ ଶହ", "700"),
            ("ଆଠ ଶହ", "800"),
            ("ନଅ ଶହ", "900"),
            ("ଦୁଇ ଶହ ପଚାଶ", "250"),
            ("ପାଞ୍ଚ ଶହ ଷାଠିଏ", "560"),
            ("ଏକ ଶହ କୋଡ଼ିଏ", "120"),
            # Thousands
            ("ହଜାର", "1000"),
            ("ହଜାରେ", "1000"),
            ("ଏକ ହଜାର", "1000"),
            ("ଦୁଇ ହଜାର", "2000"),
            ("ଦୁଇ ହଜାର ପାଞ୍ଚ ଶହ", "2500"),
            ("ତିନି ହଜାର ଚାରି ଶହ ପଚିଶ", "3425"),
            ("ଦଶ ହଜାର", "10000"),
            ("ପଚାଶ ହଜାର", "50000"),
            ("ଅନେଶତ ହଜାର", "99000"),
            # Lakhs
            ("ଲକ୍ଷ", "100000"),
            ("ଲକ୍ଷେ", "100000"),
            ("ଏକ ଲକ୍ଷ", "100000"),
            ("ପାଞ୍ଚ ଲକ୍ଷ", "500000"),
            ("ପଚାଶ ଲକ୍ଷ", "5000000"),
            # Crores
            ("କୋଟି", "10000000"),
            ("କୋଟିଏ", "10000000"),
            ("ଏକ କୋଟି", "10000000"),
            ("ଦୁଇ କୋଟି", "20000000"),
            ("ଦୁଇ କୋଟି ପାଞ୍ଚ ଲକ୍ଷ ଦଶ ହଜାର", "20510000"),
            ("ଦୁଇ କୋଟି ତିନି ଲକ୍ଷ ଚାରି ହଜାର ପାଞ୍ଚ ଶହ ଛଅ", "20304506"),
        ],
    )
    def test_large_scales_and_composition(self, input_text: str, expected: str) -> None:
        """Verify large numbering scales and complex multi-tier composition."""
        assert normalize_text(input_text, language="or") == expected


class TestOdiaDigitSequences:
    """Test sequences of spoken digits, repeated digits, leading zeros, and native digits."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("ନଅ ଆଠ ସାତ ଛଅ", "9876"),
            ("ଏକ ଦୁଇ ତିନି ଚାରି", "1234"),
            ("ଦୁଇ ଦୁଇ", "22"),
            ("ଦୁଇ ଦୁଇ ତିନି ଚାରି", "2234"),
            ("ଡବଲ ଦୁଇ", "22"),
            ("ଟ୍ରିପଲ ପାଞ୍ଚ", "555"),
            ("ଡବଲ ନଅ", "99"),
            # Leading zero preservation
            ("ଶୂନ ଏକ ଦୁଇ", "012"),
            ("ଶୂନ ଶୂନ ସାତ", "007"),
            ("ଜିରୋ ଏକ", "01"),
            ("ଶୂନ ପାଞ୍ଚ", "05"),
            # Native Odia script digits
            ("୧୨୩୪", "1234"),
            ("୦", "0"),
            ("୦୫", "05"),
            ("୫୦୦", "500"),
            ("୨୦୨୬", "2026"),
        ],
    )
    def test_digit_sequences_and_preservation(
        self, input_text: str, expected: str
    ) -> None:
        """Verify digit sequences, modifiers, leading zeros, and native digits."""
        assert normalize_text(input_text, language="or") == expected


class TestOdiaDecimalsAndFractions:
    """Test spoken decimals, standalone fractions, fractions with scales, and written decimals."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Spoken decimals
            ("ତିନି ଦଶମିକ ଏକ ଚାରି", "3.14"),
            ("ନଅ ଦଶମିକ ପାଞ୍ଚ", "9.5"),
            ("ଶୂନ ଦଶମିକ ପାଞ୍ଚ", "0.5"),
            ("ଦୁଇ ପଏଣ୍ଟ ପାଞ୍ଚ", "2.5"),
            ("ଦଶ ଦଶମିକ ଶୂନ ପାଞ୍ଚ", "10.05"),
            # Standalone fractions
            ("ଦେଢ଼", "1.5"),
            ("ଦେଢ", "1.5"),
            ("ଅଢ଼େଇ", "2.5"),
            ("ଅଢେଇ", "2.5"),
            ("ସବା", "1.25"),
            ("ସାଢ଼େ ତିନି", "3.5"),
            ("ସାଢ଼େ ପାଞ୍ଚ", "5.5"),
            ("ସାଢେ ପାଞ୍ଚ", "5.5"),
            ("ସାଢ଼େ ଦଶ", "10.5"),
            ("ସବା ଦୁଇ", "2.25"),
            ("ସବା ପାଞ୍ଚ", "5.25"),
            ("ପୌଣେ ପାଞ୍ଚ", "4.75"),
            # Fractions with scales
            ("ଦେଢ଼ ଶହ", "150"),
            ("ଦେଢ ଶହ", "150"),
            ("ଅଢ଼େଇ ଶହ", "250"),
            ("ଅଢେଇ ଶହ", "250"),
            ("ସବା ଶହ", "125"),
            ("ସାଢ଼େ ପାଞ୍ଚ ଶହ", "550"),
            ("ପୌଣେ ଶହ", "75"),
            ("ପୌଣେ ପାଞ୍ଚ ଶହ", "475"),
            ("ଦେଢ଼ ହଜାର", "1500"),
            ("ଅଢ଼େଇ ହଜାର", "2500"),
            ("ସବା ହଜାର", "1250"),
            ("ପୌଣେ ହଜାର", "750"),
            ("ଦେଢ଼ ଲକ୍ଷ", "150000"),
            ("ଅଢ଼େଇ ଲକ୍ଷ", "250000"),
            ("ସବା ଲକ୍ଷ", "125000"),
            ("ଦେଢ଼ କୋଟି", "15000000"),
            ("ଅଢ଼େଇ କୋଟି", "25000000"),
            # Written decimals preserved
            ("3.14", "3.14"),
            ("9.5", "9.5"),
            ("0.05", "0.05"),
            ("୯.୫", "9.5"),
        ],
    )
    def test_decimals_and_fractions(self, input_text: str, expected: str) -> None:
        """Verify spoken decimals, fraction modifiers, and written decimal preservation."""
        assert normalize_text(input_text, language="or") == expected


class TestOdiaOrdinals:
    """Test Odia ordinals in context, suffix forms, and ordinary prose protection."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Ordinals in context
            ("ଦଶମ ଶ୍ରେଣୀ", "10 ଶ୍ରେଣୀ"),
            ("ମୁଁ ଦଶମ ଶ୍ରେଣୀରେ ପଢୁଛି", "ମୁଁ 10 ଶ୍ରେଣୀରେ ପଢୁଛି"),
            ("ପ୍ରଥମ ସ୍ଥାନ", "1 ସ୍ଥାନ"),
            ("ଦ୍ୱିତୀୟ ସ୍ଥାନ", "2 ସ୍ଥାନ"),
            ("ଦ୍ଵିତୀୟ ସ୍ଥାନ", "2 ସ୍ଥାନ"),
            ("ତୃତୀୟ ଥର", "3 ଥର"),
            ("ପଞ୍ଚମ ଅଧ୍ୟାୟ", "5 ଅଧ୍ୟାୟ"),
            # Suffix ordinals
            ("୫ମ ଶ୍ରେଣୀ", "5 ଶ୍ରେଣୀ"),
            ("୨ୟ ଥର", "2 ଥର"),
            ("୨୫ତମ ବାର୍ଷିକୋତ୍ସବ", "25 ବାର୍ଷିକୋତ୍ସବ"),
            # Ordinal handler directly returns numeric string without English suffixes
            ("I came second", "I came second"),
            ("wait a second", "wait a second"),
            ("second hand", "second hand"),
        ],
    )
    def test_ordinals_and_prose_protection(
        self, input_text: str, expected: str
    ) -> None:
        """Verify Odia ordinal context normalization and ordinary prose preservation."""
        assert normalize_text(input_text, language="or") == expected

    def test_ordinal_entity_handler_no_english_suffix(self) -> None:
        """Verify OrdinalEntityHandler outputs pure numeric string for Odia, never '1st', '2nd'."""
        handler = OrdinalEntityHandler()
        lang = get_language("or")
        span = Span(start_idx=0, end_idx=5, original_text="ପ୍ରଥମ", entity_type="ordinal")
        assert handler.parse(span, lang) == "1"

        span2 = Span(
            start_idx=0, end_idx=7, original_text="ଦ୍ୱିତୀୟ", entity_type="ordinal"
        )
        assert handler.parse(span2, lang) == "2"

    def test_ordinary_words_resembling_ordinals_untouched(self) -> None:
        """Verify ordinary Odia words that resemble ordinal forms are not normalized."""
        itn = OdiaITN()
        assert itn.normalize("ମୋ ନାମ ରାମକୁମାର") == "ମୋ ନାମ ରାମକୁମାର"
        assert itn.normalize("ଆମ ଗ୍ରାମ ବହୁତ ସୁନ୍ଦର") == "ଆମ ଗ୍ରାମ ବହୁତ ସୁନ୍ଦର"
        assert itn.normalize("ସେ ପ୍ରଥମେ ଆସିଲେ") == "ସେ ପ୍ରଥମେ ଆସିଲେ"


class TestOdiaEdgeCasesAndRobustness:
    """Test boundary conditions, empty strings, punctuation, unknown tokens, and prose."""

    def test_empty_and_whitespace(self) -> None:
        """Verify empty and whitespace-only strings return empty."""
        itn = OdiaITN()
        assert itn.normalize("") == ""
        assert itn.normalize("   ") == ""

    def test_unknown_words_untouched(self) -> None:
        """Verify unknown or unmapped Odia words remain unchanged."""
        itn = OdiaITN()
        text = "କିଛି ଅଜଣା ଶବ୍ଦ ଏଠାରେ ଅଛି"
        assert itn.normalize(text) == text

    def test_punctuation_and_whitespace_preservation(self) -> None:
        """Verify surrounding punctuation and formatting are strictly preserved."""
        itn = OdiaITN()
        assert itn.normalize("ସେଠାରେ ପାଞ୍ଚ ଶହ ଲୋକ ଥିଲେ।") == "ସେଠାରେ 500 ଲୋକ ଥିଲେ।"
        assert itn.normalize("ପାଞ୍ଚ, ଛଅ, ସାତ!") == "5, 6, 7!"

    def test_ordinary_prose_untouched(self) -> None:
        """Verify ordinary non-numeric prose remains untouched."""
        prose = "ଏହା ସାଧାରଣ ବାକ୍ୟ ଯେଉଁଥିରେ କୌଣସି ସଂଖ୍ୟା ନାହିଁ।"
        assert normalize_text(prose, language="or") == prose

    def test_cross_script_english_tokens_in_odia(self) -> None:
        """Verify cross-script English numbers are parsed in Odia mode."""
        engine = IndicITNEngine(lang="or")
        assert engine.normalize("one two three") == "123"
        assert engine.normalize("five hundred") == "500"
        assert engine.normalize("double two") == "22"
