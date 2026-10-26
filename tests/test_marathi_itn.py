"""Unit and integration test suite for Marathi (mr) language ITN normalization (Stage 1)."""

import pytest
from indic_itn import (
    IndicITN,
    IndicITNEngine,
    MarathiEntityDetector,
    MarathiITN,
    MarathiTokenizer,
    PipelineConfig,
    detect_language,
    get_language,
    get_supported_languages,
    list_registered_languages,
    load_marathi_resource,
    normalize_text,
)
from indic_itn.core.span import Span
from indic_itn.entities.ordinal import OrdinalEntityHandler
from indic_itn.languages.marathi.normalizer import MarathiLanguage
from indic_itn.parsers import MarathiDecimalParser, MarathiNumberParser


class TestMarathiRegistryAndPublicAPI:
    """Test Marathi language registration, plugin instantiation, and public API interfaces."""

    def test_marathi_registered_in_registry(self) -> None:
        """Verify that 'mr' is present in registered languages and resolves to MarathiLanguage."""
        registered = list_registered_languages()
        assert "mr" in registered

        plugin = get_language("mr")
        assert isinstance(plugin, MarathiLanguage)
        assert plugin.lang_code == "mr"

    def test_marathi_in_supported_languages(self) -> None:
        """Verify that 'mr' is included in get_supported_languages."""
        supported = get_supported_languages()
        assert "mr" in supported
        assert IndicITN.get_supported_languages() == supported

    def test_load_marathi_resources(self) -> None:
        """Verify loading Marathi resources via load_marathi_resource."""
        numbers_data = load_marathi_resource("numbers")
        assert numbers_data["digits"]["शून्य"] == 0
        assert numbers_data["numbers"]["वीस"] == 20
        assert numbers_data["hundreds"]["शंभर"] == 100
        assert numbers_data["hundreds"]["दोनशे"] == 200
        assert numbers_data["multipliers"]["हजार"] == 1000

        ordinals_data = load_marathi_resource("ordinals")
        assert ordinals_data["ordinals"]["पहिला"] == 1
        assert ordinals_data["ordinals"]["दहावा"] == 10
        assert ordinals_data["ordinals"]["प्रथम"] == 1

        keywords_data = load_marathi_resource("keywords")
        assert "script_range" in keywords_data
        assert "script_digits" in keywords_data
        assert keywords_data["script_digits"]["१"] == "1"

        temporal_data = load_marathi_resource("temporal")
        assert temporal_data["weekdays"]["सोमवार"] == 1

    def test_marathi_itn_instantiation(self) -> None:
        """Verify instantiation of MarathiITN and IndicITN with lang='mr'."""
        itn1 = MarathiITN()
        assert itn1.lang == "mr"
        assert itn1.normalize("दोन") == "2"

        itn2 = IndicITN(lang="mr")
        assert itn2.lang == "mr"
        assert itn2.normalize("पाचशे") == "500"

    def test_direct_component_instantiation(self) -> None:
        """Verify direct instantiation of Marathi helper classes."""
        tokenizer = MarathiTokenizer()
        tokens = tokenizer.tokenize("पाचशे पन्नास")
        assert len(tokens) == 2
        assert tokens[0].text == "पाचशे"
        assert tokens[1].text == "पन्नास"

        detector = MarathiEntityDetector()
        entities = detector.detect(tokens)
        assert len(entities) == 1
        assert entities[0].entity_type == "number"

        num_parser = MarathiNumberParser()
        assert num_parser.entity_type == "number"

        dec_parser = MarathiDecimalParser()
        assert dec_parser.entity_type == "decimal"

    def test_detect_language_fallback_mr(self) -> None:
        """Verify detect_language when fallback/default is 'mr'."""
        details = detect_language("", default_lang="mr", return_details=True)
        assert details.language == "mr"
        assert details.is_supported is True

    def test_pipeline_config_number_normalization_control(self) -> None:
        """Verify PipelineConfig(normalize_numbers=False) leaves Marathi numbers intact."""
        cfg = PipelineConfig(normalize_numbers=False)
        itn = MarathiITN(config=cfg)
        assert itn.normalize("माझ्याकडे पाच पुस्तके आहेत") == "माझ्याकडे पाच पुस्तके आहेत"


class TestMarathiCardinalNumbers:
    """Test cardinal numbers from zero through twenty, tens, and compound two-digit numbers."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Single digits (0-9)
            ("शून्य", "0"),
            ("झीरो", "0"),
            ("झिरो", "0"),
            ("एक", "1"),
            ("दोन", "2"),
            ("तीन", "3"),
            ("चार", "4"),
            ("पाच", "5"),
            ("सहा", "6"),
            ("सात", "7"),
            ("आठ", "8"),
            ("नऊ", "9"),
            # 10 to 19
            ("दहा", "10"),
            ("अकरा", "11"),
            ("बारा", "12"),
            ("तेरा", "13"),
            ("चौदा", "14"),
            ("पंधरा", "15"),
            ("सोळा", "16"),
            ("सतरा", "17"),
            ("अठरा", "18"),
            ("एकोणीस", "19"),
            # 20 to 29
            ("वीस", "20"),
            ("एकवीस", "21"),
            ("बावीस", "22"),
            ("तेवीस", "23"),
            ("चोवीस", "24"),
            ("पंचवीस", "25"),
            ("सव्वीस", "26"),
            ("सत्तावीस", "27"),
            ("अठ्ठावीस", "28"),
            ("एकोणतीस", "29"),
            # 30 to 39
            ("तीस", "30"),
            ("एकतीस", "31"),
            ("बत्तीस", "32"),
            ("तेहतीस", "33"),
            ("तेहेतीस", "33"),
            ("चौतीस", "34"),
            ("पस्तीस", "35"),
            ("छत्तीस", "36"),
            ("सदतीस", "37"),
            ("अडतीस", "38"),
            ("एकोणचाळीस", "39"),
            # 40 to 49
            ("चाळीस", "40"),
            ("एकेचाळीस", "41"),
            ("बेचाळीस", "42"),
            ("त्रेचाळीस", "43"),
            ("चव्वेचाळीस", "44"),
            ("पंचेचाळीस", "45"),
            ("शेचाळीस", "46"),
            ("सत्तेचाळीस", "47"),
            ("अठ्ठेचाळीस", "48"),
            ("एकोणपन्नास", "49"),
            # 50 to 59
            ("पन्नास", "50"),
            ("एकावन्न", "51"),
            ("बावन्न", "52"),
            ("त्रेपन्न", "53"),
            ("चौपन्न", "54"),
            ("पंचावन्न", "55"),
            ("छप्पन्न", "56"),
            ("सत्तावन्न", "57"),
            ("अठ्ठावन्न", "58"),
            ("एकोणसाठ", "59"),
            # 60 to 69
            ("साठ", "60"),
            ("एकसष्ठ", "61"),
            ("एकसष्ट", "61"),
            ("बासष्ठ", "62"),
            ("बासष्ट", "62"),
            ("त्रेसष्ठ", "63"),
            ("त्रेसष्ट", "63"),
            ("चौसष्ठ", "64"),
            ("चौसष्ट", "64"),
            ("पासष्ठ", "65"),
            ("पासष्ट", "65"),
            ("सहासष्ठ", "66"),
            ("सदसष्ठ", "67"),
            ("सदसष्ट", "67"),
            ("अडसष्ठ", "68"),
            ("अडसष्ट", "68"),
            ("एकोणसत्तर", "69"),
            # 70 to 79
            ("सत्तर", "70"),
            ("एकाहत्तर", "71"),
            ("बहात्तर", "72"),
            ("त्र्याहत्तर", "73"),
            ("चौऱ्याहत्तर", "74"),
            ("पंचाहत्तर", "75"),
            ("शहात्तर", "76"),
            ("सत्याहत्तर", "77"),
            ("अठ्ठ्याहत्तर", "78"),
            ("एकोणऐंशी", "79"),
            # 80 to 89
            ("ऐंशी", "80"),
            ("एक्याऐंशी", "81"),
            ("एक्यांशी", "81"),
            ("ब्याऐंशी", "82"),
            ("ब्यांशी", "82"),
            ("त्र्याऐंशी", "83"),
            ("त्र्यांशी", "83"),
            ("चौऱ्याऐंशी", "84"),
            ("पंच्याऐंशी", "85"),
            ("पंच्यांशी", "85"),
            ("शहाऐंशी", "86"),
            ("सत्याऐंशी", "87"),
            ("अठ्ठ्याऐंशी", "88"),
            ("एकोणनव्वद", "89"),
            # 90 to 99
            ("नव्वद", "90"),
            ("एक्याण्णव", "91"),
            ("ब्याण्णव", "92"),
            ("त्र्याण्णव", "93"),
            ("चौऱ्याण्णव", "94"),
            ("पंच्याण्णव", "95"),
            ("शहाण्णव", "96"),
            ("सत्याण्णव", "97"),
            ("अठ्ठ्याण्णव", "98"),
            ("नव्व्याण्णव", "99"),
        ],
    )
    def test_single_and_compound_cardinals(
        self, input_text: str, expected: str
    ) -> None:
        """Verify conversion of single and compound Marathi cardinal number words."""
        assert normalize_text(input_text, language="mr") == expected

    def test_cardinal_numbers_in_sentences(self) -> None:
        """Verify cardinal numbers normalized correctly within surrounding sentence context."""
        itn = MarathiITN()
        assert itn.normalize("माझ्याकडे वीस पुस्तके आहेत") == "माझ्याकडे 20 पुस्तके आहेत"
        assert itn.normalize("तिथे पंचवीस लोक होते") == "तिथे 25 लोक होते"
        assert itn.normalize("या पुस्तकात छप्पन्न पाने आहेत") == "या पुस्तकात 56 पाने आहेत"

    def test_unrelated_numbers_not_merged(self) -> None:
        """Verify separate number words in a sentence are not merged into a single number."""
        itn = MarathiITN()
        res = itn.normalize("माझ्याकडे एक फोन आणि पाच पुस्तके आहेत")
        assert res == "माझ्याकडे 1 फोन आणि 5 पुस्तके आहेत"


class TestMarathiLargeNumberScales:
    """Test hundreds, thousands, lakhs, crores, and multi-scale compositions."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Hundreds
            ("शंभर", "100"),
            ("शे", "100"),
            ("एकशे", "100"),
            ("एक शे", "100"),
            ("दोनशे", "200"),
            ("दोन शे", "200"),
            ("तीनशे", "300"),
            ("तीन शे", "300"),
            ("चारशे", "400"),
            ("चार शे", "400"),
            ("पाचशे", "500"),
            ("पाच शे", "500"),
            ("सहाशे", "600"),
            ("सातशे", "700"),
            ("आठशे", "800"),
            ("नऊशे", "900"),
            ("दोनशे पन्नास", "250"),
            ("पाचशे साठ", "560"),
            ("एकशे वीस", "120"),
            ("तीनशे चव्वेचाळीस", "344"),
            # Thousands
            ("हजार", "1000"),
            ("एक हजार", "1000"),
            ("दोन हजार", "2000"),
            ("दोन हजार पाचशे", "2500"),
            ("तीन हजार चारशे पंचवीस", "3425"),
            ("दहा हजार", "10000"),
            ("पन्नास हजार", "50000"),
            ("नव्व्याण्णव हजार", "99000"),
            # Lakhs
            ("लाख", "100000"),
            ("लक्ष", "100000"),
            ("एक लाख", "100000"),
            ("पाच लाख", "500000"),
            ("पन्नास लाख", "5000000"),
            # Crores and Billions
            ("कोटी", "10000000"),
            ("करोड", "10000000"),
            ("एक कोटी", "10000000"),
            ("दोन कोटी", "20000000"),
            ("दोन कोटी पाच लाख दहा हजार", "20510000"),
            ("दोन कोटी तीन लाख चार हजार पाचशे सहा", "20304506"),
            ("अब्ज", "1000000000"),
            ("एक अब्ज", "1000000000"),
        ],
    )
    def test_large_scales_and_composition(self, input_text: str, expected: str) -> None:
        """Verify large numbering scales and complex multi-tier composition."""
        assert normalize_text(input_text, language="mr") == expected


class TestMarathiDigitSequences:
    """Test sequences of spoken digits, repeated digits, leading zeros, and native digits."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            ("नऊ आठ सात सहा", "9876"),
            ("एक दोन तीन चार", "1234"),
            ("दोन दोन", "22"),
            ("दोन दोन तीन चार", "2234"),
            ("डबल दोन", "22"),
            ("ट्रिपल पाच", "555"),
            ("डबल नऊ", "99"),
            # Leading zero preservation
            ("शून्य एक दोन", "012"),
            ("शून्य शून्य सात", "007"),
            ("झीरो एक", "01"),
            ("शून्य पाच", "05"),
            # Native Devanagari script digits
            ("१२३४", "1234"),
            ("०", "0"),
            ("०५", "05"),
            ("५००", "500"),
            ("२०२६", "2026"),
        ],
    )
    def test_digit_sequences_and_preservation(
        self, input_text: str, expected: str
    ) -> None:
        """Verify digit sequences, modifiers, leading zeros, and native digits."""
        assert normalize_text(input_text, language="mr") == expected


class TestMarathiDecimalsAndFractions:
    """Test spoken decimals, standalone fractions, fractions with scales, and written decimals."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Spoken decimals
            ("तीन दशांश एक चार", "3.14"),
            ("नऊ दशांश पाच", "9.5"),
            ("शून्य दशांश पाच", "0.5"),
            ("दोन पॉईंट पाच", "2.5"),
            ("दहा दशांश शून्य पाच", "10.05"),
            # Standalone fractions
            ("दीड", "1.5"),
            ("अडीच", "2.5"),
            ("सव्वा", "1.25"),
            ("पाव", "0.25"),
            ("अर्धा", "0.5"),
            ("अर्धी", "0.5"),
            ("अर्धे", "0.5"),
            ("पाऊण", "0.75"),
            ("साडे तीन", "3.5"),
            ("साडे पाच", "5.5"),
            ("साडे दहा", "10.5"),
            ("सव्वा दोन", "2.25"),
            ("सव्वा पाच", "5.25"),
            ("पावणे पाच", "4.75"),
            # Fractions with scales
            ("दीडशे", "150"),
            ("दीड शे", "150"),
            ("अडीचशे", "250"),
            ("अडीच शे", "250"),
            ("सव्वा शे", "125"),
            ("साडे पाचशे", "550"),
            ("साडे पाच शे", "550"),
            ("पावणे शंभर", "75"),
            ("पावणे शे", "75"),
            ("पावणे पाचशे", "475"),
            ("पावणे पाच शे", "475"),
            ("दीड हजार", "1500"),
            ("अडीच हजार", "2500"),
            ("सव्वा हजार", "1250"),
            ("पावणे हजार", "750"),
            ("दीड लाख", "150000"),
            ("अडीच लाख", "250000"),
            ("सव्वा लाख", "125000"),
            ("दीड कोटी", "15000000"),
            ("अडीच कोटी", "25000000"),
            # Written decimals preserved
            ("3.14", "3.14"),
            ("9.5", "9.5"),
            ("0.05", "0.05"),
            ("९.५", "9.5"),
        ],
    )
    def test_decimals_and_fractions(self, input_text: str, expected: str) -> None:
        """Verify spoken decimals, fraction modifiers, and written decimal preservation."""
        assert normalize_text(input_text, language="mr") == expected


class TestMarathiOrdinals:
    """Test Marathi ordinals in context, suffix forms, and ordinary prose protection."""

    @pytest.mark.parametrize(
        ("input_text", "expected"),
        [
            # Ordinals in context
            ("दहावी इयत्ता", "10 इयत्ता"),
            ("मी दहावी इयत्ता शिकत आहे", "मी 10 इयत्ता शिकत आहे"),
            ("पहिला क्रमांक", "1 क्रमांक"),
            ("दुसरा क्रमांक", "2 क्रमांक"),
            ("तिसरा मजला", "3 मजला"),
            ("पाचवा अध्याय", "5 अध्याय"),
            ("पाचवे स्थान", "5 स्थान"),
            ("पहिल्या दिवशी", "1 दिवशी"),
            ("तिसऱ्या दिवशी", "3 दिवशी"),
            # Suffix ordinals
            ("५वा वर्ग", "5 वर्ग"),
            ("१०वी परीक्षा", "10 परीक्षा"),
            ("२५वा वर्धापनदिन", "25 वर्धापनदिन"),
            # Ordinary English prose preserved without English ordinal suffix insertion
            ("I came second", "I came second"),
            ("wait a second", "wait a second"),
            ("second hand", "second hand"),
        ],
    )
    def test_ordinals_and_prose_protection(
        self, input_text: str, expected: str
    ) -> None:
        """Verify Marathi ordinal context normalization and ordinary prose preservation."""
        assert normalize_text(input_text, language="mr") == expected

    def test_ordinal_entity_handler_no_english_suffix(self) -> None:
        """Verify OrdinalEntityHandler outputs pure numeric string for Marathi, never '1st', '2nd'."""
        handler = OrdinalEntityHandler()
        lang = get_language("mr")
        span = Span(
            start_idx=0, end_idx=5, original_text="पहिला", entity_type="ordinal"
        )
        assert handler.parse(span, lang) == "1"

        span2 = Span(
            start_idx=0, end_idx=5, original_text="दुसरा", entity_type="ordinal"
        )
        assert handler.parse(span2, lang) == "2"

    def test_ordinary_words_untouched(self) -> None:
        """Verify ordinary Marathi words are not incorrectly modified."""
        itn = MarathiITN()
        assert itn.normalize("माझे नाव रामकुमार आहे") == "माझे नाव रामकुमार आहे"
        assert itn.normalize("आमचे गाव खूप सुंदर आहे") == "आमचे गाव खूप सुंदर आहे"


class TestMarathiEdgeCasesAndRobustness:
    """Test boundary conditions, empty strings, punctuation, unknown tokens, and prose."""

    def test_empty_and_whitespace(self) -> None:
        """Verify empty and whitespace-only strings return empty."""
        itn = MarathiITN()
        assert itn.normalize("") == ""
        assert itn.normalize("   ") == ""

    def test_unknown_words_untouched(self) -> None:
        """Verify unknown or unmapped Marathi words remain unchanged."""
        itn = MarathiITN()
        text = "काही अनोळखी शब्द इथे आहेत"
        assert itn.normalize(text) == text

    def test_punctuation_and_whitespace_preservation(self) -> None:
        """Verify surrounding punctuation and formatting are strictly preserved."""
        itn = MarathiITN()
        assert itn.normalize("तिथे पाचशे लोक होते.") == "तिथे 500 लोक होते."
        assert itn.normalize("पाच, सहा, सात!") == "5, 6, 7!"

    def test_ordinary_prose_untouched(self) -> None:
        """Verify ordinary non-numeric prose remains untouched."""
        prose = "हे साधे वाक्य आहे ज्यामध्ये कोणतीही संख्या नाही."
        assert normalize_text(prose, language="mr") == prose

    def test_cross_script_english_tokens_in_marathi(self) -> None:
        """Verify cross-script English numbers are parsed in Marathi mode."""
        engine = IndicITNEngine(lang="mr")
        assert engine.normalize("one two three") == "123"
        assert engine.normalize("five hundred") == "500"
        assert engine.normalize("double two") == "22"

    def test_mixed_language_sentence(self) -> None:
        """Verify Marathi-English mixed sentences normalize correctly without corrupting English words."""
        itn = MarathiITN()
        assert (
            itn.normalize("माझ्याकडे 2 laptops आणि पाच पुस्तके आहेत")
            == "माझ्याकडे 2 laptops आणि 5 पुस्तके आहेत"
        )
        assert itn.normalize("मी दोन emails पाठवले") == "मी 2 emails पाठवले"
