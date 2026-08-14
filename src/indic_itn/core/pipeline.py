"""Pipeline wrapper and helper utilities for core ITN execution."""

from typing import Any, Literal, overload

from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.engine import IndicITNEngine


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
        language: Language ISO code ('hi', 'ta', 'te', 'kn', etc.).
        config: Optional PipelineConfig.
        return_entities: Whether to return debug dictionary.
        debug: Whether to return detailed diagnostics dictionary.

    Returns:
        Normalized string (or dict if return_entities=True or debug=True).
    """
    engine = IndicITNEngine(lang=language, config=config)
    return engine.normalize(text, return_entities=return_entities, debug=debug)
