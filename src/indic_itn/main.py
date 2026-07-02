"""Main pipeline orchestration module for Indic ITN."""

from indic_itn.base import (
    BaseEntityDetector,
    BaseRewriter,
    BaseTokenizer,
    Entity,
    Token,
)
from indic_itn.detector import HindiEntityDetector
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
from indic_itn.tokenizer import HindiTokenizer


class DummyTokenizer(BaseTokenizer):
    """A simple fallback tokenizer that splits text by whitespace."""

    def tokenize(self, text: str) -> list[Token]:
        """Split text by whitespace and record token indices.

        Args:
            text: The input text.

        Returns:
            A list of Token objects.
        """
        tokens = []
        start = 0
        # Simple whitespace splitting logic to build valid Token structures
        for word in text.split():
            start_idx = text.find(word, start)
            end_idx = start_idx + len(word)
            tokens.append(Token(text=word, start_idx=start_idx, end_idx=end_idx))
            start = end_idx
        return tokens


class DummyEntityDetector(BaseEntityDetector):
    """A fallback entity detector that returns no entities."""

    def detect(self, tokens: list[Token]) -> list[Entity]:
        """Detect entities (placeholder - returns an empty list).

        Args:
            tokens: The tokenized input.

        Returns:
            An empty list of Entity objects.
        """
        return []


class HindiITN:
    """Orchestrator for the Hindi Inverse Text Normalization (ITN) pipeline.

    This class coordinates the workflow:
    Input Text -> Tokenizer -> Entity Detector -> Parser routing -> Rewriter -> Output.
    """

    def __init__(
        self,
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
    ) -> None:
        """Initializes the Hindi ITN pipeline with its component stages.

        Args:
            tokenizer: Custom tokenizer. Fallback is DummyTokenizer.
            detector: Custom entity detector. Fallback is DummyEntityDetector.
            parsers: Custom list of parser modules. If None, instantiates all
                default parsers (Number, Phone, OTP, Currency, Date, Time,
                Percentage, Decimal).
            rewriter: Custom rewriter. Fallback is SimpleRewriter.
        """
        self.tokenizer = tokenizer or HindiTokenizer()
        self.detector = detector or HindiEntityDetector()
        self.rewriter = rewriter or SimpleRewriter()

        # Register parsers
        if parsers is None:
            parsers = [
                NumberParser(),
                PhoneParser(),
                OtpParser(),
                CurrencyParser(),
                DateParser(),
                TimeParser(),
                PercentageParser(),
                DecimalParser(),
            ]

        self.parsers_map: dict[str, BaseParser] = {
            parser.entity_type: parser for parser in parsers
        }

    def normalize(self, text: str) -> str:
        """Normalize spoken Hindi ASR output.

        Args:
            text: The spoken input text.

        Returns:
            The normalized written text.
        """
        if not text:
            return text

        # 1. Tokenization
        tokens = self.tokenizer.tokenize(text)

        # 2. Entity Detection
        entities = self.detector.detect(tokens)

        # 3. Parsing (routing entities to their registered parser)
        entity_rewrites: dict[Entity, str] = {}
        for entity in entities:
            parser = self.parsers_map.get(entity.entity_type)
            if parser:
                normalized_val = parser.parse(entity)
            else:
                normalized_val = entity.text
            entity_rewrites[entity] = normalized_val

        # 4. Rewriting
        return self.rewriter.rewrite(text, entity_rewrites)
