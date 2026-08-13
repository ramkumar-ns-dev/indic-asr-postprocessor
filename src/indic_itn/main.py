"""Main pipeline orchestration module for Indic ITN."""

from indic_itn.base import (
    BaseEntityDetector,
    BaseRewriter,
    BaseTokenizer,
    Entity,
    Token,
)
from indic_itn.detector import IndicEntityDetector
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
from indic_itn.tokenizer import IndicTokenizer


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


class IndicITN:
    """Unified data-driven pipeline orchestrator supporting Indic languages."""

    def __init__(
        self,
        lang: str = "hi",
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
    ) -> None:
        """Initializes IndicITN orchestrator for specified language code.

        Args:
            lang: Language code ("hi", "te", "ta", etc.). Defaults to "hi".
            tokenizer: Optional custom tokenizer. Default is IndicTokenizer.
            detector: Optional custom entity detector. Default is detector for lang.
            parsers: Optional custom list of parsers. Default is parsers for lang.
            rewriter: Optional custom rewriter. Default is SimpleRewriter.
        """
        self.lang = lang
        self.tokenizer = tokenizer or IndicTokenizer(lang=lang)
        self.detector = detector or IndicEntityDetector(lang=lang)
        self.rewriter = rewriter or SimpleRewriter()

        if parsers is None:
            parsers = [
                NumberParser(lang=lang),
                PhoneParser(lang=lang),
                OtpParser(lang=lang),
                CurrencyParser(lang=lang),
                DateParser(lang=lang),
                TimeParser(lang=lang),
                PercentageParser(lang=lang),
                DecimalParser(lang=lang),
            ]

        self.parsers_map: dict[str, BaseParser] = {
            parser.entity_type: parser for parser in parsers
        }

    @classmethod
    def get_supported_languages(cls) -> list[str]:
        """Return a list of supported 2-letter language codes.

        Returns:
            List of supported language codes (e.g. ["hi", "kn", "ta", "te"]).
        """
        from indic_itn.loader import get_supported_languages

        return get_supported_languages()

    def normalize(self, text: str) -> str:
        """Normalize spoken ASR output for the configured language.

        Args:
            text: The spoken input text.

        Returns:
            The normalized written text.
        """
        if not text:
            return text

        tokens = self.tokenizer.tokenize(text)
        entities = self.detector.detect(tokens)

        entity_rewrites: dict[Entity, str] = {}
        for entity in entities:
            parser = self.parsers_map.get(entity.entity_type)
            if parser:
                normalized_val = parser.parse(entity)
            else:
                normalized_val = entity.text
            entity_rewrites[entity] = normalized_val

        return self.rewriter.rewrite(text, entity_rewrites)


class HindiITN(IndicITN):
    """Orchestrator for the Hindi Inverse Text Normalization (ITN) pipeline."""

    def __init__(
        self,
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
    ) -> None:
        """Initializes HindiITN."""
        super().__init__(
            lang="hi",
            tokenizer=tokenizer,
            detector=detector,
            parsers=parsers,
            rewriter=rewriter,
        )


class TeluguITN(IndicITN):
    """Orchestrator for the Telugu Inverse Text Normalization (ITN) pipeline."""

    def __init__(
        self,
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
    ) -> None:
        """Initializes TeluguITN."""
        super().__init__(
            lang="te",
            tokenizer=tokenizer,
            detector=detector,
            parsers=parsers,
            rewriter=rewriter,
        )


class KannadaITN(IndicITN):
    """Orchestrator for the Kannada Inverse Text Normalization (ITN) pipeline."""

    def __init__(
        self,
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
    ) -> None:
        """Initializes KannadaITN."""
        super().__init__(
            lang="kn",
            tokenizer=tokenizer,
            detector=detector,
            parsers=parsers,
            rewriter=rewriter,
        )
