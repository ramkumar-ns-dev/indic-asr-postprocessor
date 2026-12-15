"""Unit tests verifying pipeline architecture, interfaces, and stubs."""

import pytest
from indic_itn import HindiITN, IndicITN, TeluguITN
from indic_itn.base import (
    BaseEntityDetector,
    BaseRewriter,
    BaseTokenizer,
    Entity,
    Token,
)
from indic_itn.parsers import (
    BaseParser,
    CurrencyParser,
    DateParser,
    DecimalParser,
    HindiCurrencyParser,
    HindiDateParser,
    HindiDecimalParser,
    HindiNumberParser,
    HindiOtpParser,
    HindiPercentageParser,
    HindiPhoneParser,
    HindiTimeParser,
    MarathiCurrencyParser,
    MarathiDateParser,
    MarathiDecimalParser,
    MarathiNumberParser,
    MarathiOtpParser,
    MarathiPercentageParser,
    MarathiPhoneParser,
    MarathiTimeParser,
    NumberParser,
    OdiaCurrencyParser,
    OdiaDateParser,
    OdiaDecimalParser,
    OdiaNumberParser,
    OdiaOtpParser,
    OdiaPercentageParser,
    OdiaPhoneParser,
    OdiaTimeParser,
    OtpParser,
    PercentageParser,
    PhoneParser,
    PunjabiCurrencyParser,
    PunjabiDateParser,
    PunjabiDecimalParser,
    PunjabiNumberParser,
    PunjabiOtpParser,
    PunjabiPercentageParser,
    PunjabiPhoneParser,
    PunjabiTimeParser,
    TeluguCurrencyParser,
    TeluguDateParser,
    TeluguDecimalParser,
    TeluguNumberParser,
    TeluguOtpParser,
    TeluguPercentageParser,
    TeluguPhoneParser,
    TeluguTimeParser,
    TimeParser,
)
from indic_itn.rewriter import SimpleRewriter


def test_parsers_inheritance_and_types() -> None:
    """Verify that all parsers inherit from BaseParser and declare correct types."""
    parsers: list[BaseParser] = [
        NumberParser(),
        PhoneParser(),
        OtpParser(),
        CurrencyParser(),
        DateParser(),
        TimeParser(),
        PercentageParser(),
        DecimalParser(),
        TeluguNumberParser(),
        TeluguPhoneParser(),
        TeluguOtpParser(),
        TeluguCurrencyParser(),
        TeluguDateParser(),
        TeluguTimeParser(),
        TeluguPercentageParser(),
        TeluguDecimalParser(),
        HindiNumberParser(),
        HindiPhoneParser(),
        HindiOtpParser(),
        HindiCurrencyParser(),
        HindiDateParser(),
        HindiTimeParser(),
        HindiPercentageParser(),
        HindiDecimalParser(),
        OdiaNumberParser(),
        OdiaPhoneParser(),
        OdiaOtpParser(),
        OdiaCurrencyParser(),
        OdiaDateParser(),
        OdiaTimeParser(),
        OdiaPercentageParser(),
        OdiaDecimalParser(),
        MarathiNumberParser(),
        MarathiPhoneParser(),
        MarathiOtpParser(),
        MarathiCurrencyParser(),
        MarathiDateParser(),
        MarathiTimeParser(),
        MarathiPercentageParser(),
        MarathiDecimalParser(),
        PunjabiNumberParser(),
        PunjabiPhoneParser(),
        PunjabiOtpParser(),
        PunjabiCurrencyParser(),
        PunjabiDateParser(),
        PunjabiTimeParser(),
        PunjabiPercentageParser(),
        PunjabiDecimalParser(),
    ]

    expected_types = {
        "number",
        "phone",
        "otp",
        "currency",
        "date",
        "time",
        "percentage",
        "decimal",
    }

    for parser in parsers:
        assert isinstance(parser, BaseParser)
        assert parser.entity_type in expected_types


class MockTokenizer(BaseTokenizer):
    """Mock tokenizer returning hardcoded tokens."""

    def tokenize(self, text: str) -> list[Token]:
        """Mock tokenization."""
        return [
            Token("कक्षा", 0, 5),
            Token("दो", 6, 8),
        ]


class MockEntityDetector(BaseEntityDetector):
    """Mock entity detector returning a mock entity."""

    def detect(self, tokens: list[Token]) -> list[Entity]:
        """Mock entity detection."""
        return [Entity("दो", "number", 6, 8)]


class MockNumberParser(BaseParser):
    """Mock number parser returning normalized digit."""

    @property
    def entity_type(self) -> str:
        """The entity type."""
        return "number"

    def parse(self, entity: Entity) -> str:
        """Mock parse method."""
        if entity.text == "दो":
            return "2"
        return entity.text


def test_pipeline_routing_and_orchestration() -> None:
    """Test full pipeline execution with injected mock components."""
    itn = HindiITN(
        tokenizer=MockTokenizer(),
        detector=MockEntityDetector(),
        parsers=[MockNumberParser()],
    )

    result = itn.normalize("कक्षा दो")
    assert result == "कक्षा 2"

    telugu_itn = TeluguITN(
        tokenizer=MockTokenizer(),
        detector=MockEntityDetector(),
        parsers=[MockNumberParser()],
    )

    assert telugu_itn.normalize("कक्षा दो") == "कक्षा 2"


def test_indic_itn_routing() -> None:
    """Test IndicITN factory routing for Hindi and Telugu."""
    hi_itn = IndicITN(lang="hi")
    assert hi_itn.normalize("कक्षा दो") == "कक्षा 2"

    te_itn = IndicITN(lang="te")
    assert te_itn.normalize("తరగతి రెండు") == "తరగతి 2"


def test_indic_itn_zero_code_tamil_addition() -> None:
    """Test zero-code addition of Tamil language using resource JSONs only."""
    ta_itn = IndicITN(lang="ta")
    assert ta_itn.normalize("இரண்டு ரூபாய்") == "₹2"
    assert ta_itn.normalize("ஐந்து சதவீதம்") == "5%"
    assert ta_itn.normalize("மூன்று புள்ளி ஒன்று நான்கு") == "3.14"


def test_rewriter_handles_no_entities() -> None:
    """Test rewriter returns input unchanged if no entities are passed."""
    rewriter = SimpleRewriter()
    assert rewriter.rewrite("test text", {}) == "test text"


def test_rewriter_raises_on_overlap() -> None:
    """Test rewriter raises ValueError if entity ranges overlap."""
    rewriter = SimpleRewriter()
    entity1 = Entity("first", "number", 0, 10)
    entity2 = Entity("second", "number", 5, 12)
    entity_rewrites = {
        entity1: "1",
        entity2: "2",
    }

    with pytest.raises(ValueError, match="Overlapping entities detected"):
        rewriter.rewrite("some long text", entity_rewrites)


def test_coverage_for_abstract_bases_and_edges() -> None:
    """Test the fallback branches and abstract base methods for coverage."""
    # 1. Pipeline edge cases
    itn = HindiITN()
    assert itn.normalize("") == ""

    telugu_itn = TeluguITN()
    assert telugu_itn.normalize("") == ""

    # Cover main.py unregistered parser path
    class UnknownEntityDetector(BaseEntityDetector):
        def detect(self, tokens: list[Token]) -> list[Entity]:
            return [Entity("raw", "unknown_type", 0, 3)]

    itn_unknown = HindiITN(detector=UnknownEntityDetector())
    assert itn_unknown.normalize("raw") == "raw"

    te_unknown = TeluguITN(detector=UnknownEntityDetector())
    assert te_unknown.normalize("raw") == "raw"

    # 2. Base abstract classes coverage via super()
    class SuperTokenizer(BaseTokenizer):
        def tokenize(self, text: str) -> list[Token]:
            super().tokenize(text)  # type: ignore[safe-super]
            return []

    class SuperEntityDetector(BaseEntityDetector):
        def detect(self, tokens: list[Token]) -> list[Entity]:
            super().detect(tokens)  # type: ignore[safe-super]
            return []

    class SuperRewriter(BaseRewriter):
        def rewrite(self, text: str, entity_rewrites: dict[Entity, str]) -> str:
            super().rewrite(text, entity_rewrites)  # type: ignore[safe-super]
            return text

    class SuperParser(BaseParser):
        @property
        def entity_type(self) -> str:
            super().entity_type  # type: ignore[safe-super]
            return "super"

        def parse(self, entity: Entity) -> str:
            super().parse(entity)  # type: ignore[safe-super]
            return entity.text

    SuperTokenizer().tokenize("test")
    SuperEntityDetector().detect([])
    SuperRewriter().rewrite("test", {})
    sp = SuperParser()
    assert sp.entity_type == "super"
    sp.parse(Entity("test", "super", 0, 4))

    # Cover DummyTokenizer and DummyEntityDetector
    from indic_itn.main import DummyEntityDetector, DummyTokenizer

    dummy_itn = HindiITN(tokenizer=DummyTokenizer(), detector=DummyEntityDetector())
    assert dummy_itn.normalize("कक्षा दो") == "कक्षा दो"
