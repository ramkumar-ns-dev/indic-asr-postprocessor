"""Pipeline wrapper and helper utilities for core ITN execution."""

from typing import Any, Literal, overload

from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.engine import IndicITNEngine
from indic_itn.core.language_detector import detect_language


@overload
def normalize_text(
    text: str,
    language: str = "hi",
    config: PipelineConfig | None = None,
    return_entities: Literal[False] = False,
    debug: Literal[False] = False,
) -> str: ...


@overload
def normalize_text(
    text: str,
    language: str = "hi",
    config: PipelineConfig | None = None,
    *,
    return_entities: Literal[True],
    debug: bool = False,
) -> dict[str, Any]: ...


@overload
def normalize_text(
    text: str,
    language: str = "hi",
    config: PipelineConfig | None = None,
    return_entities: bool = False,
    *,
    debug: Literal[True],
) -> dict[str, Any]: ...


@overload
def normalize_text(
    text: str,
    language: str,
    config: PipelineConfig | None,
    return_entities: Literal[True],
    debug: bool = False,
) -> dict[str, Any]: ...


@overload
def normalize_text(
    text: str,
    language: str = "hi",
    config: PipelineConfig | None = None,
    *,
    return_entities: bool,
    debug: bool = False,
) -> str | dict[str, Any]: ...


@overload
def normalize_text(
    text: str,
    language: str,
    config: PipelineConfig | None,
    return_entities: bool,
    debug: bool = False,
) -> str | dict[str, Any]: ...


def normalize_text(
    text: str,
    language: str = "hi",
    config: PipelineConfig | None = None,
    return_entities: bool = False,
    debug: bool = False,
) -> str | dict[str, Any]:
    """Convenience functional API for normalizing text.

    Args:
        text: Input spoken transcript.
        language: Language ISO code ('hi', 'ta', 'te', 'kn', etc.) or 'auto'
            to automatically detect the script/language from text.
        config: Optional PipelineConfig.
        return_entities: Whether to return debug dictionary.
        debug: Whether to return detailed diagnostics dictionary.

    Returns:
        Normalized string (or dict if return_entities=True or debug=True).
    """
    if language == "auto":
        det = detect_language(text, return_details=True)
        resolved_lang = "en" if det.script_name == "Latin" else det.language
    else:
        resolved_lang = language
    engine = IndicITNEngine(lang=resolved_lang, config=config)
    return engine.normalize(text, return_entities=return_entities, debug=debug)


@overload
def auto_normalize_text(
    text: str,
    default_lang: str = "hi",
    config: PipelineConfig | None = None,
    return_entities: Literal[False] = False,
    debug: Literal[False] = False,
) -> str: ...


@overload
def auto_normalize_text(
    text: str,
    default_lang: str = "hi",
    config: PipelineConfig | None = None,
    *,
    return_entities: Literal[True],
    debug: bool = False,
) -> dict[str, Any]: ...


@overload
def auto_normalize_text(
    text: str,
    default_lang: str = "hi",
    config: PipelineConfig | None = None,
    return_entities: bool = False,
    *,
    debug: Literal[True],
) -> dict[str, Any]: ...


@overload
def auto_normalize_text(
    text: str,
    default_lang: str = "hi",
    config: PipelineConfig | None = None,
    *,
    return_entities: bool,
    debug: bool = False,
) -> str | dict[str, Any]: ...


def auto_normalize_text(
    text: str,
    default_lang: str = "hi",
    config: PipelineConfig | None = None,
    return_entities: bool = False,
    debug: bool = False,
) -> str | dict[str, Any]:
    """Auto-detect language from input text and perform inverse text normalization.

    Args:
        text: Input spoken transcript.
        default_lang: Fallback ISO code if no script is detected. Defaults to "hi".
        config: Optional PipelineConfig.
        return_entities: Whether to return debug dictionary.
        debug: Whether to return detailed diagnostics dictionary.

    Returns:
        Normalized string (or dict if return_entities=True or debug=True).
    """
    if default_lang == "hi":
        det = detect_language(text, return_details=True)
        detected = "en" if det.script_name == "Latin" else det.language
    else:
        detected = detect_language(text, default_lang=default_lang)
    engine = IndicITNEngine(lang=detected, config=config)
    return engine.normalize(text, return_entities=return_entities, debug=debug)
