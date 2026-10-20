"""Language detection utilities for Indic scripts and languages."""

from dataclasses import dataclass, field
from typing import Literal, overload

from indic_itn.loader import get_supported_languages

# Script definitions mapping (script_name, iso_language_code, unicode_ranges)
# Each range is a tuple of (start_code_point, end_code_point) inclusive.
_SCRIPT_RANGES: list[tuple[str, str, list[tuple[int, int]]]] = [
    ("Devanagari", "hi", [(0x0900, 0x097F), (0xA8E0, 0xA8FF)]),
    ("Kannada", "kn", [(0x0C80, 0x0CFF)]),
    ("Telugu", "te", [(0x0C00, 0x0C7F)]),
    ("Tamil", "ta", [(0x0B80, 0x0BFF), (0x11FC0, 0x11FFF)]),
    ("Bengali", "bn", [(0x0980, 0x09FF)]),
    ("Gujarati", "gu", [(0x0A80, 0x0AFF)]),
    ("Gurmukhi", "pa", [(0x0A00, 0x0A7F)]),
    ("Malayalam", "ml", [(0x0D00, 0x0D7F)]),
    ("Odia", "or", [(0x0B00, 0x0B7F)]),
]

_LATIN_RANGES = [(0x0041, 0x005A), (0x0061, 0x007A)]


@dataclass(frozen=True)
class LanguageDetectionResult:
    """Detailed result of language detection on a text string.

    Attributes:
        language: Detected ISO 639-1 two-letter language code (e.g., 'hi', 'kn', 'te', 'ta').
        confidence: Ratio (0.0 to 1.0) of dominant script characters relative to all identified alphabet characters.
        script_name: Name of the dominant script (e.g., 'Devanagari', 'Kannada', 'Telugu', 'Tamil', 'Latin').
        script_counts: Mapping of ISO language codes (and 'latin') to their character counts in the input.
        is_supported: Whether the detected language is currently supported by Indic ITN.
        is_reliable: True if there was sufficient unambiguous script signal in the text.
    """

    language: str
    confidence: float
    script_name: str
    script_counts: dict[str, int] = field(default_factory=dict)
    is_supported: bool = True
    is_reliable: bool = True


@overload
def detect_language(
    text: str,
    default_lang: str = "hi",
    return_details: Literal[False] = False,
) -> str: ...


@overload
def detect_language(
    text: str,
    default_lang: str = "hi",
    *,
    return_details: Literal[True],
) -> LanguageDetectionResult: ...


@overload
def detect_language(
    text: str,
    default_lang: str = "hi",
    return_details: bool = False,
) -> str | LanguageDetectionResult: ...


def detect_language(
    text: str,
    default_lang: str = "hi",
    return_details: bool = False,
) -> str | LanguageDetectionResult:
    """Detect the language and script of a given text string based on Unicode script analysis.

    This function operates in O(N) time with zero external dependencies, making it extremely
    fast and deterministic for Indic scripts.

    Args:
        text: The input text to analyze.
        default_lang: Fallback ISO language code if no script characters are found
            (e.g., for numeric-only or punctuation-only strings). Defaults to "hi".
        return_details: If True, returns a `LanguageDetectionResult` dataclass with
            confidence, script counts, and reliability metadata. If False (default),
            returns the 2-letter language code string.

    Returns:
        A 2-letter language code string (e.g., 'hi', 'kn', 'te', 'ta') or a
        `LanguageDetectionResult` object if return_details=True.
    """
    if not text:
        supported = set(get_supported_languages())
        if return_details:
            return LanguageDetectionResult(
                language=default_lang,
                confidence=0.0,
                script_name="Unknown",
                script_counts={},
                is_supported=default_lang in supported,
                is_reliable=False,
            )
        return default_lang

    counts: dict[str, int] = {}
    script_names: dict[str, str] = {}
    latin_count = 0

    for char in text:
        cp = ord(char)

        # Check Latin characters
        if any(start <= cp <= end for start, end in _LATIN_RANGES):
            latin_count += 1
            continue

        # Check Indic script ranges
        for script_name, lang_code, ranges in _SCRIPT_RANGES:
            if any(start <= cp <= end for start, end in ranges):
                counts[lang_code] = counts.get(lang_code, 0) + 1
                script_names[lang_code] = script_name
                break

    supported_langs = set(get_supported_languages())

    # Build script_counts dictionary for diagnostics
    full_counts = dict(counts)
    if latin_count > 0:
        full_counts["latin"] = latin_count

    total_script_chars = sum(counts.values())
    total_alpha_chars = total_script_chars + latin_count

    # If no characters from any alphabet/script detected (e.g. "12345!@#")
    if total_alpha_chars == 0:
        if return_details:
            return LanguageDetectionResult(
                language=default_lang,
                confidence=0.0,
                script_name="Neutral",
                script_counts=full_counts,
                is_supported=default_lang in supported_langs,
                is_reliable=False,
            )
        return default_lang

    # If only Latin characters were found
    if total_script_chars == 0 and latin_count > 0:
        # If Latin dominates, detect English if requested or fallback to default_lang
        resolved_lang = "en" if default_lang in ("en", "auto") else default_lang
        is_reliable = resolved_lang == "en"
        if return_details:
            return LanguageDetectionResult(
                language=resolved_lang,
                confidence=1.0,
                script_name="Latin",
                script_counts=full_counts,
                is_supported=resolved_lang in supported_langs,
                is_reliable=is_reliable,
            )
        return resolved_lang

    # Indic script character(s) detected: find dominant Indic language
    dominant_lang = max(counts, key=lambda k: counts[k])
    dominant_count = counts[dominant_lang]
    confidence = dominant_count / total_alpha_chars
    script_name = script_names.get(dominant_lang, "Unknown")
    is_supported = dominant_lang in supported_langs
    is_reliable = (confidence >= 0.5) and (dominant_count >= 1)

    if return_details:
        return LanguageDetectionResult(
            language=dominant_lang,
            confidence=round(confidence, 4),
            script_name=script_name,
            script_counts=full_counts,
            is_supported=is_supported,
            is_reliable=is_reliable,
        )

    return dominant_lang
