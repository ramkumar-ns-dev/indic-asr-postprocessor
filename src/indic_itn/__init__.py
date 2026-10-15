"""Inverse Text Normalization (ITN) for Indic languages."""

from indic_itn.base import (
    BaseEntityDetector,
    BaseRewriter,
    BaseTokenizer,
    Entity,
    Token,
)
from indic_itn.config import PipelineConfig
from indic_itn.core import (
    ConfigurationError,
    IndicEntityDetector,
    IndicITNEngine,
    IndicITNError,
    IndicTokenizer,
    LanguageDetectionResult,
    ParsingError,
    Span,
    SpanReplacer,
    UnsupportedLanguageError,
    auto_normalize_text,
    detect_language,
    get_language,
    list_registered_languages,
    normalize_text,
    register_language,
)
from indic_itn.detector import (
    HindiEntityDetector,
    KannadaEntityDetector,
    TamilEntityDetector,
    TeluguEntityDetector,
)
from indic_itn.loader import (
    get_supported_languages,
    load_hindi_resource,
    load_kannada_resource,
    load_resource,
    load_tamil_resource,
    load_telugu_resource,
)
from indic_itn.main import HindiITN, IndicITN, KannadaITN, TamilITN, TeluguITN
from indic_itn.parsers import BaseParser
from indic_itn.tokenizer import (
    HindiTokenizer,
    KannadaTokenizer,
    TamilTokenizer,
    TeluguTokenizer,
)

__version__ = "0.2.10"
__all__ = [
    "BaseEntityDetector",
    "BaseParser",
    "BaseRewriter",
    "BaseTokenizer",
    "ConfigurationError",
    "Entity",
    "HindiEntityDetector",
    "HindiITN",
    "HindiTokenizer",
    "IndicEntityDetector",
    "IndicITN",
    "IndicITNEngine",
    "IndicITNError",
    "IndicTokenizer",
    "KannadaEntityDetector",
    "KannadaITN",
    "KannadaTokenizer",
    "LanguageDetectionResult",
    "ParsingError",
    "PipelineConfig",
    "Span",
    "SpanReplacer",
    "TamilEntityDetector",
    "TamilITN",
    "TamilTokenizer",
    "TeluguEntityDetector",
    "TeluguITN",
    "TeluguTokenizer",
    "Token",
    "UnsupportedLanguageError",
    "auto_normalize_text",
    "detect_language",
    "get_language",
    "get_supported_languages",
    "list_registered_languages",
    "load_hindi_resource",
    "load_kannada_resource",
    "load_resource",
    "load_tamil_resource",
    "load_telugu_resource",
    "normalize_text",
    "register_language",
]
