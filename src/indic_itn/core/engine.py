"""Core Normalization Engine orchestrating the language-independent ITN pipeline."""

import logging
from typing import Any, Literal, overload

from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.entity_detector import IndicEntityDetector
from indic_itn.core.registry import get_language
from indic_itn.core.span import Span
from indic_itn.core.span_replacer import SpanReplacer
from indic_itn.core.tokenizer import IndicTokenizer
from indic_itn.entities.currency import CurrencyEntityHandler
from indic_itn.entities.date import DateEntityHandler
from indic_itn.entities.decimal import DecimalEntityHandler
from indic_itn.entities.duration import DurationEntityHandler
from indic_itn.entities.number import NumberEntityHandler
from indic_itn.entities.ordinal import OrdinalEntityHandler
from indic_itn.entities.otp import OtpEntityHandler
from indic_itn.entities.percentage import PercentageEntityHandler
from indic_itn.entities.phone import PhoneEntityHandler
from indic_itn.entities.time import TimeEntityHandler
from indic_itn.normalization.postprocess import postprocess_text

logger = logging.getLogger(__name__)


class IndicITNEngine:
    """Core language-independent Inverse Text Normalization engine."""

    def __init__(
        self,
        lang: str = "hi",
        config: PipelineConfig | None = None,
    ) -> None:
        """Initialize ITN Engine for specified language and pipeline options.

        Args:
            lang: 2-letter ISO language code ('hi', 'ta', 'te', 'kn', etc.).
            config: Optional PipelineConfig options.
        """
        self.lang_code = lang
        self.config = config or PipelineConfig()
        self.language = get_language(lang)

        self.tokenizer = IndicTokenizer(lang=lang)
        self.detector = IndicEntityDetector(lang=lang, config=self.config)
        self.span_replacer = SpanReplacer()

        self.entity_handlers = {
            "phone": PhoneEntityHandler(),
            "number": NumberEntityHandler(),
            "date": DateEntityHandler(),
            "time": TimeEntityHandler(),
            "duration": DurationEntityHandler(),
            "currency": CurrencyEntityHandler(),
            "decimal": DecimalEntityHandler(),
            "percentage": PercentageEntityHandler(),
            "ordinal": OrdinalEntityHandler(),
            "otp": OtpEntityHandler(),
        }

    @overload
    def normalize(
        self,
        text: str,
        return_entities: Literal[False] = False,
        debug: Literal[False] = False,
    ) -> str: ...

    @overload
    def normalize(
        self,
        text: str,
        return_entities: Literal[True],
        debug: bool = False,
    ) -> dict[str, Any]: ...

    @overload
    def normalize(
        self,
        text: str,
        return_entities: bool,
        debug: Literal[True],
    ) -> dict[str, Any]: ...

    @overload
    def normalize(
        self,
        text: str,
        return_entities: bool = False,
        debug: bool = False,
    ) -> str | dict[str, Any]: ...

    def normalize(
        self,
        text: str,
        return_entities: bool = False,
        debug: bool = False,
    ) -> str | dict[str, Any]:
        """Normalize spoken ASR output text preserving all surrounding context.

        Args:
            text: Raw input text transcript.
            return_entities: If True, returns detailed debug dictionary.
            debug: If True, returns rich diagnostic information.

        Returns:
            Normalized string (or diagnostic dict if return_entities=True or debug=True).
        """
        wants_diagnostics = return_entities or debug

        if not text:
            if wants_diagnostics:
                return {
                    "original_text": "",
                    "original": "",
                    "tokens": [],
                    "detected_entities": [],
                    "entities": [],
                    "protected_spans": [],
                    "normalized_spans": [],
                    "detected_spans": [],
                    "final_text": "",
                    "normalized_text": "",
                }
            return ""

        try:
            if hasattr(self.language, "preprocess"):
                text = self.language.preprocess(text)
            tokens = self.tokenizer.tokenize(text)
            detected_spans = self.detector.detect(tokens)

            normalized_spans: list[Span] = []
            for span in detected_spans:
                if span.is_protected:
                    # Protected span: preserve original written text or canonicalized normalized text
                    norm_val = (
                        span.normalized_text
                        if span.normalized_text is not None
                        else span.original_text
                    )
                else:
                    handler = self.entity_handlers.get(span.entity_type)
                    if handler:
                        if (
                            span.entity_type == "number"
                            and not self.config.normalize_numbers
                        ):
                            norm_val = span.original_text
                        else:
                            norm_val = handler.parse(
                                span, self.language, config=self.config
                            )
                    else:
                        norm_val = span.original_text

                normalized_spans.append(
                    Span(
                        start_idx=span.start_idx,
                        end_idx=span.end_idx,
                        original_text=span.original_text,
                        entity_type=span.entity_type,
                        normalized_text=norm_val,
                        is_protected=span.is_protected,
                        language=span.language,
                        confidence=span.confidence,
                        metadata=span.metadata,
                    )
                )

            rewritten_text = self.span_replacer.replace_spans(text, normalized_spans)
            final_text = postprocess_text(rewritten_text)
            if hasattr(self.language, "postprocess"):
                final_text = self.language.postprocess(final_text)

            if self.config.format_currency:
                from indic_itn.postprocessing.currency_formatter import (
                    format_currency_amounts,
                )

                final_text = format_currency_amounts(
                    final_text, grouping=self.config.currency_grouping
                )

            if wants_diagnostics:
                cross_script_res_list = []
                resolver = getattr(self.language, "cross_script_resolver", None)
                if resolver:
                    for t in tokens:
                        r = resolver.resolve(t.text)
                        if r.is_cross_script and r.canonical_token is not None:
                            cross_script_res_list.append(
                                {
                                    "raw_token": r.raw_token,
                                    "canonical_token": r.canonical_token.value,
                                    "category": (
                                        r.category.value if r.category else None
                                    ),
                                    "confidence": r.confidence,
                                }
                            )

                protected_spans_data = [
                    {
                        "start": s.start_idx,
                        "end": s.end_idx,
                        "text": s.original_text,
                        "original": s.original_text,
                        "normalized": s.normalized_text,
                        "entity_type": s.entity_type,
                        "type": s.entity_type,
                        "protected": True,
                        "confidence": s.confidence,
                    }
                    for s in normalized_spans
                    if s.is_protected
                ]
                normalized_spans_data = [
                    {
                        "start": s.start_idx,
                        "end": s.end_idx,
                        "source_start": s.start_idx,
                        "source_end": s.end_idx,
                        "text": s.original_text,
                        "original": s.original_text,
                        "source_text": s.original_text,
                        "core_start": (
                            s.core_start if s.core_start is not None else s.start_idx
                        ),
                        "core_end": s.core_end if s.core_end is not None else s.end_idx,
                        "core_text": s.core_text or s.original_text,
                        "prefix_context": s.prefix_context or "",
                        "suffix_context": s.suffix_context or "",
                        "normalized": s.normalized_text,
                        "normalized_text": s.normalized_text,
                        "entity_type": s.entity_type,
                        "type": s.entity_type,
                        "protected": s.is_protected,
                        "confidence": s.confidence,
                    }
                    for s in normalized_spans
                ]
                replacements_data = [
                    {
                        "original": s.original_text,
                        "replacement": s.normalized_text or s.original_text,
                        "entity_type": s.entity_type,
                    }
                    for s in normalized_spans
                    if not s.is_protected
                ]
                return {
                    "original_text": text,
                    "original": text,
                    "tokens": [t.text for t in tokens],
                    "cross_script_resolutions": cross_script_res_list,
                    "detected_entities": normalized_spans_data,
                    "entities": normalized_spans_data,
                    "protected_spans": protected_spans_data,
                    "normalized_spans": normalized_spans_data,
                    "detected_spans": normalized_spans_data,
                    "replacements": replacements_data,
                    "final_text": final_text,
                    "normalized_text": final_text,
                }

            return final_text

        except Exception as err:
            logger.error(f"Error normalizing text '{text}': {err}", exc_info=True)
            # Safe fallback requirement: never crash ASR pipeline on unexpected error
            if wants_diagnostics:
                return {
                    "original_text": text,
                    "original": text,
                    "tokens": [],
                    "detected_entities": [],
                    "entities": [],
                    "protected_spans": [],
                    "normalized_spans": [],
                    "detected_spans": [],
                    "final_text": text,
                    "normalized_text": text,
                    "error": str(err),
                }
            return text
