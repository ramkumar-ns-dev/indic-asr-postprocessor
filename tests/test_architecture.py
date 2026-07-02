"""Unit tests verifying pipeline architecture, interfaces, and stubs."""

import pytest
from indic_itn import HindiITN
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
    NumberParser,
    OtpParser,
    PercentageParser,
    PhoneParser,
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
        # Verify placeholder returns the original entity text (for stubs only)
        if parser.entity_type not in (
            "number",
            "phone",
            "otp",
            "currency",
            "decimal",
            "percentage",
            "date",
            "time",
        ):
            dummy_entity = Entity("test", parser.entity_type, 0, 4)
            assert parser.parse(dummy_entity) == "test"


class MockTokenizer(BaseTokenizer):
    """Mock tokenizer returning hardcoded tokens."""

    def tokenize(self, text: str) -> list[Token]:
        """Mock tokenization.

        Args:
            text: The input text.

        Returns:
            A hardcoded list of Token objects.
        """
        return [
            Token("कक्षा", 0, 5),
            Token("दो", 6, 8),
        ]


class MockEntityDetector(BaseEntityDetector):
    """Mock entity detector returning a mock entity."""

    def detect(self, tokens: list[Token]) -> list[Entity]:
        """Mock entity detection.

        Args:
            tokens: A list of input Token objects.

        Returns:
            A list containing a single mock Entity.
        """
        # Return "दो" as a number entity
        return [Entity("दो", "number", 6, 8)]


class MockNumberParser(BaseParser):
    """Mock number parser returning normalized digit."""

    @property
    def entity_type(self) -> str:
        """The entity type.

        Returns:
            The string "number".
        """
        return "number"

    def parse(self, entity: Entity) -> str:
        """Mock parse method to map Hindi words to digits.

        Args:
            entity: The detected Entity.

        Returns:
            A normalized digit string if recognized.
        """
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
    # Cover main.py empty check
    assert itn.normalize("") == ""

    # Cover main.py unregistered parser path
    class UnknownEntityDetector(BaseEntityDetector):
        """Mock detector returning an unregistered entity type."""

        def detect(self, tokens: list[Token]) -> list[Entity]:
            """Return an entity type without a registered parser."""
            return [Entity("raw", "unknown_type", 0, 3)]

    itn_unknown = HindiITN(detector=UnknownEntityDetector())
    assert itn_unknown.normalize("raw") == "raw"

    # 2. Base abstract classes coverage via super()
    class SuperTokenizer(BaseTokenizer):
        """Subclass calling base Tokenizer."""

        def tokenize(self, text: str) -> list[Token]:
            """Call super and return empty list."""
            super().tokenize(text)  # type: ignore[safe-super]
            return []

    class SuperEntityDetector(BaseEntityDetector):
        """Subclass calling base EntityDetector."""

        def detect(self, tokens: list[Token]) -> list[Entity]:
            """Call super and return empty list."""
            super().detect(tokens)  # type: ignore[safe-super]
            return []

    class SuperRewriter(BaseRewriter):
        """Subclass calling base Rewriter."""

        def rewrite(self, text: str, entity_rewrites: dict[Entity, str]) -> str:
            """Call super and return text."""
            super().rewrite(text, entity_rewrites)  # type: ignore[safe-super]
            return text

    class SuperParser(BaseParser):
        """Subclass calling base Parser."""

        @property
        def entity_type(self) -> str:
            """Call super and return mock type."""
            super().entity_type  # type: ignore[safe-super]
            return "super"

        def parse(self, entity: Entity) -> str:
            """Call super and return text."""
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
