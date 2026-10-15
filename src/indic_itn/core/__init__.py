"""Core ITN framework components."""

from indic_itn.core.engine import IndicITNEngine
from indic_itn.core.entity_detector import IndicEntityDetector
from indic_itn.core.exceptions import (
    ConfigurationError,
    IndicITNError,
    ParsingError,
    UnsupportedLanguageError,
)
from indic_itn.core.language_detector import LanguageDetectionResult, detect_language
from indic_itn.core.pipeline import auto_normalize_text, normalize_text
from indic_itn.core.registry import (
    get_language,
    list_registered_languages,
    register_language,
)
from indic_itn.core.span import Entity, Span
from indic_itn.core.span_replacer import SpanReplacer
from indic_itn.core.token import Token
from indic_itn.core.tokenizer import IndicTokenizer

__all__ = [
    "ConfigurationError",
    "Entity",
    "IndicEntityDetector",
    "IndicITNEngine",
    "IndicITNError",
    "IndicTokenizer",
    "LanguageDetectionResult",
    "ParsingError",
    "Span",
    "SpanReplacer",
    "Token",
    "UnsupportedLanguageError",
    "auto_normalize_text",
    "detect_language",
    "get_language",
    "list_registered_languages",
    "normalize_text",
    "register_language",
]
