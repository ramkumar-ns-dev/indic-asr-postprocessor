"""Main pipeline orchestration module for Indic ITN (backward compatible API)."""

from typing import Any, Literal, overload

from indic_itn.base import (
    BaseEntityDetector,
    BaseRewriter,
    BaseTokenizer,
    Entity,
    Token,
)
from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.engine import IndicITNEngine
from indic_itn.core.language_detector import LanguageDetectionResult, detect_language
from indic_itn.loader import get_supported_languages
from indic_itn.parsers.base import BaseParser


class DummyTokenizer(BaseTokenizer):
    """Fallback tokenizer splitting text by whitespace."""

    def tokenize(self, text: str) -> list[Token]:
        """Split text by whitespace."""
        tokens = []
        start = 0
        for word in text.split():
            start_idx = text.find(word, start)
            end_idx = start_idx + len(word)
            tokens.append(Token(text=word, start_idx=start_idx, end_idx=end_idx))
            start = end_idx
        return tokens


class DummyEntityDetector(BaseEntityDetector):
    """Fallback entity detector returning empty list."""

    def detect(self, tokens: list[Token]) -> list[Entity]:
        """Detect entities."""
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
        config: PipelineConfig | None = None,
    ) -> None:
        """Initializes IndicITN orchestrator for specified language code or 'auto'."""
        self.lang = lang
        self.config = config or PipelineConfig()
        self._is_auto = lang == "auto"

        self._custom_mode = (
            tokenizer is not None
            or detector is not None
            or parsers is not None
            or rewriter is not None
        )

        if self._custom_mode:
            from indic_itn.detector import IndicEntityDetector
            from indic_itn.parsers import (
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

            self.tokenizer = tokenizer or IndicTokenizer(
                lang=lang if not self._is_auto else "hi"
            )
            self.detector = detector or IndicEntityDetector(
                lang=lang if not self._is_auto else "hi"
            )
            self.rewriter = rewriter or SimpleRewriter()
            if parsers is None:
                parsers = [
                    NumberParser(lang=lang if not self._is_auto else "hi"),
                    PhoneParser(lang=lang if not self._is_auto else "hi"),
                    OtpParser(lang=lang if not self._is_auto else "hi"),
                    CurrencyParser(lang=lang if not self._is_auto else "hi"),
                    DateParser(lang=lang if not self._is_auto else "hi"),
                    TimeParser(lang=lang if not self._is_auto else "hi"),
                    PercentageParser(lang=lang if not self._is_auto else "hi"),
                    DecimalParser(lang=lang if not self._is_auto else "hi"),
                ]
            self.parsers_map: dict[str, BaseParser] = {
                p.entity_type: p for p in parsers
            }
        elif not self._is_auto:
            self._engine = IndicITNEngine(lang=lang, config=self.config)

    @classmethod
    def get_supported_languages(cls) -> list[str]:
        """Return a list of supported 2-letter language codes."""
        return get_supported_languages()

    @classmethod
    @overload
    def detect_language(
        cls,
        text: str,
        default_lang: str = "hi",
        return_details: Literal[False] = False,
    ) -> str: ...

    @classmethod
    @overload
    def detect_language(
        cls,
        text: str,
        default_lang: str = "hi",
        *,
        return_details: Literal[True],
    ) -> LanguageDetectionResult: ...

    @classmethod
    @overload
    def detect_language(
        cls,
        text: str,
        default_lang: str = "hi",
        return_details: bool = False,
    ) -> str | LanguageDetectionResult: ...

    @classmethod
    def detect_language(
        cls,
        text: str,
        default_lang: str = "hi",
        return_details: bool = False,
    ) -> str | LanguageDetectionResult:
        """Detect language of given text string."""
        return detect_language(
            text, default_lang=default_lang, return_details=return_details
        )

    @classmethod
    def auto_normalize(
        cls,
        text: str,
        default_lang: str = "hi",
        config: PipelineConfig | None = None,
        return_entities: bool = False,
        debug: bool = False,
    ) -> str | dict[str, Any]:
        """Auto-detect language and normalize text."""
        if default_lang == "hi":
            det = detect_language(text, return_details=True)
            detected = "en" if det.script_name == "Latin" else det.language
        else:
            detected = detect_language(text, default_lang=default_lang)
        engine = IndicITNEngine(lang=detected, config=config or PipelineConfig())
        return engine.normalize(text, return_entities=return_entities, debug=debug)

    @overload
    def normalize(
        self,
        text: str,
        return_entities: Literal[False] = False,
        debug: Literal[False] = False,
    ) -> str: ...

    @overload
    def normalize(
        self, text: str, return_entities: Literal[True], debug: bool = False
    ) -> dict[str, Any]: ...

    @overload
    def normalize(
        self, text: str, return_entities: bool = False, *, debug: Literal[True]
    ) -> dict[str, Any]: ...

    @overload
    def normalize(
        self, text: str, return_entities: bool, debug: bool = False
    ) -> str | dict[str, Any]: ...

    def normalize(
        self,
        text: str,
        return_entities: bool = False,
        debug: bool = False,
    ) -> str | dict[str, Any]:
        """Normalize spoken ASR output for the configured language.

        Args:
            text: Input text.
            return_entities: Whether to return entity debug dictionary.
            debug: Whether to return diagnostic information.

        Returns:
            Normalized text string (or dictionary if return_entities=True or debug=True).
        """
        wants_diagnostics = return_entities or debug
        if not text:
            return (
                {"normalized_text": "", "detected_spans": []}
                if wants_diagnostics
                else ""
            )

        if self._is_auto:
            det = detect_language(text, return_details=True)
            detected = "en" if det.script_name == "Latin" else det.language
            engine = IndicITNEngine(lang=detected, config=self.config)
            return engine.normalize(text, return_entities=return_entities, debug=debug)

        if not self._custom_mode:
            return self._engine.normalize(
                text, return_entities=return_entities, debug=debug
            )

        # Legacy custom pipeline execution path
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

        rewritten = self.rewriter.rewrite(text, entity_rewrites)
        if self.config.format_currency:
            from indic_itn.postprocessing.currency_formatter import (
                format_currency_amounts,
            )

            rewritten = format_currency_amounts(
                rewritten, grouping=self.config.currency_grouping
            )
        return rewritten


class HindiITN(IndicITN):
    """Orchestrator for the Hindi Inverse Text Normalization (ITN) pipeline."""

    def __init__(
        self,
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
        config: PipelineConfig | None = None,
    ) -> None:
        """Initializes HindiITN."""
        super().__init__(
            lang="hi",
            tokenizer=tokenizer,
            detector=detector,
            parsers=parsers,
            rewriter=rewriter,
            config=config,
        )


class TeluguITN(IndicITN):
    """Orchestrator for the Telugu Inverse Text Normalization (ITN) pipeline."""

    def __init__(
        self,
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
        config: PipelineConfig | None = None,
    ) -> None:
        """Initializes TeluguITN."""
        super().__init__(
            lang="te",
            tokenizer=tokenizer,
            detector=detector,
            parsers=parsers,
            rewriter=rewriter,
            config=config,
        )


class KannadaITN(IndicITN):
    """Orchestrator for the Kannada Inverse Text Normalization (ITN) pipeline."""

    def __init__(
        self,
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
        config: PipelineConfig | None = None,
    ) -> None:
        """Initializes KannadaITN."""
        super().__init__(
            lang="kn",
            tokenizer=tokenizer,
            detector=detector,
            parsers=parsers,
            rewriter=rewriter,
            config=config,
        )


class TamilITN(IndicITN):
    """Orchestrator for the Tamil Inverse Text Normalization (ITN) pipeline."""

    def __init__(
        self,
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
        config: PipelineConfig | None = None,
    ) -> None:
        """Initializes TamilITN."""
        super().__init__(
            lang="ta",
            tokenizer=tokenizer,
            detector=detector,
            parsers=parsers,
            rewriter=rewriter,
            config=config,
        )


class EnglishITN(IndicITN):
    """Orchestrator for the English Inverse Text Normalization (ITN) pipeline."""

    def __init__(
        self,
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
        config: PipelineConfig | None = None,
    ) -> None:
        """Initializes EnglishITN."""
        super().__init__(
            lang="en",
            tokenizer=tokenizer,
            detector=detector,
            parsers=parsers,
            rewriter=rewriter,
            config=config,
        )


class OdiaITN(IndicITN):
    """Orchestrator for the Odia Inverse Text Normalization (ITN) pipeline."""

    def __init__(
        self,
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
        config: PipelineConfig | None = None,
    ) -> None:
        """Initializes OdiaITN."""
        super().__init__(
            lang="or",
            tokenizer=tokenizer,
            detector=detector,
            parsers=parsers,
            rewriter=rewriter,
            config=config,
        )


class MarathiITN(IndicITN):
    """Orchestrator for the Marathi Inverse Text Normalization (ITN) pipeline."""

    def __init__(
        self,
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
        config: PipelineConfig | None = None,
    ) -> None:
        """Initializes MarathiITN."""
        super().__init__(
            lang="mr",
            tokenizer=tokenizer,
            detector=detector,
            parsers=parsers,
            rewriter=rewriter,
            config=config,
        )


class PunjabiITN(IndicITN):
    """Orchestrator for the Punjabi Inverse Text Normalization (ITN) pipeline."""

    def __init__(
        self,
        tokenizer: BaseTokenizer | None = None,
        detector: BaseEntityDetector | None = None,
        parsers: list[BaseParser] | None = None,
        rewriter: BaseRewriter | None = None,
        config: PipelineConfig | None = None,
    ) -> None:
        """Initializes PunjabiITN."""
        super().__init__(
            lang="pa",
            tokenizer=tokenizer,
            detector=detector,
            parsers=parsers,
            rewriter=rewriter,
            config=config,
        )
