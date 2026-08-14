"""Cross-Script English Lexical Resolver for Indic ASR Post-Processing.

Resolves English words represented in Indian language scripts (Tamil, Hindi,
Telugu, Kannada) to canonical semantic tokens in a deterministic, lightweight,
and data-driven manner.
"""

import difflib
import json
import logging
import re
import unicodedata
from dataclasses import dataclass
from importlib.resources import files
from typing import Any, ClassVar

from indic_itn.core.canonical import (
    CanonicalCategory,
    CanonicalToken,
    get_token_category,
    get_token_numeric_value,
)

logger = logging.getLogger(__name__)

# Zero-width and formatting unicode characters to strip
ZERO_WIDTH_CHARS = re.compile(r"[\u200b\u200c\u200d\u200e\u200f\ufeff\u00ad]")


@dataclass(frozen=True)
class ResolvedLexicalToken:
    """Represents the resolution of an ASR token to a canonical semantic token."""

    raw_token: str
    normalized_text: str
    canonical_token: CanonicalToken | None
    category: CanonicalCategory | None
    numeric_value: int | None
    confidence: float
    is_cross_script: bool


class CrossScriptEnglishLexiconResolver:
    """Resolves cross-script English lexical items to canonical semantic tokens."""

    _instances: ClassVar[dict[str, "CrossScriptEnglishLexiconResolver"]] = {}

    def __init__(self, lang: str = "ta") -> None:
        """Initialize resolver for the specified language ISO code.

        Args:
            lang: Language code ('ta', 'hi', 'te', 'kn', etc.).
        """
        self.lang = lang
        self._lexicon_map: dict[str, CanonicalToken] = {}
        self._canonical_to_aliases: dict[CanonicalToken, set[str]] = {}
        self._all_alias_candidates: set[str] = set()
        self._load_resources()

    @classmethod
    def get_instance(cls, lang: str) -> "CrossScriptEnglishLexiconResolver":
        """Get or create singleton instance for specified language."""
        if lang not in cls._instances:
            cls._instances[lang] = cls(lang)
        return cls._instances[lang]

    def _normalize_unicode(self, text: str) -> str:
        """Normalize Unicode string removing zero-width characters."""
        if not text:
            return ""
        norm = unicodedata.normalize("NFKC", text)
        norm = ZERO_WIDTH_CHARS.sub("", norm)
        return norm.strip()

    def _load_json_resource(self, resource_name: str) -> dict[str, list[str]]:
        """Load cross-script English JSON resource file for current language."""
        try:
            res_path = files("indic_itn").joinpath(
                "resources", "cross_script_english", self.lang, f"{resource_name}.json"
            )
            if res_path.is_file():
                with res_path.open(encoding="utf-8") as f:
                    data: dict[str, Any] = json.load(f)
                    return {
                        k: list(v) if isinstance(v, list) else [str(v)]
                        for k, v in data.items()
                    }
        except Exception as err:
            logger.debug(
                f"Could not load cross-script resource {resource_name} for {self.lang}: {err}"
            )
        return {}

    def _load_resources(self) -> None:
        """Load all category resources for current language into fast lookup maps."""
        resource_files = [
            "numbers",
            "operators",
            "percentage",
            "currency",
            "time",
            "ordinals",
            "dates",
            "units",
        ]

        for res_name in resource_files:
            mapping = self._load_json_resource(res_name)
            for canonical_name, aliases in mapping.items():
                try:
                    tok_enum = CanonicalToken[canonical_name.upper()]
                except KeyError:
                    continue

                if tok_enum not in self._canonical_to_aliases:
                    self._canonical_to_aliases[tok_enum] = set()

                for alias in aliases:
                    clean_alias = self._normalize_unicode(alias)
                    if clean_alias:
                        self._lexicon_map[clean_alias] = tok_enum
                        self._canonical_to_aliases[tok_enum].add(clean_alias)
                        self._all_alias_candidates.add(clean_alias)

    def resolve(self, raw_token: str) -> ResolvedLexicalToken:
        """Resolve a single raw ASR token into a canonical semantic representation.

        Args:
            raw_token: Spoken ASR token string.

        Returns:
            ResolvedLexicalToken containing canonical token, numeric value, and confidence.
        """
        clean = self._normalize_unicode(raw_token)
        if not clean:
            return ResolvedLexicalToken(
                raw_token=raw_token,
                normalized_text=clean,
                canonical_token=None,
                category=None,
                numeric_value=None,
                confidence=0.0,
                is_cross_script=False,
            )

        # 1. Exact match in cross-script lexicon
        if clean in self._lexicon_map:
            tok = self._lexicon_map[clean]
            return ResolvedLexicalToken(
                raw_token=raw_token,
                normalized_text=clean,
                canonical_token=tok,
                category=get_token_category(tok),
                numeric_value=get_token_numeric_value(tok),
                confidence=1.0,
                is_cross_script=True,
            )

        # Case-insensitive lowercase check
        clean_lower = clean.lower()
        if clean_lower in self._lexicon_map:
            tok = self._lexicon_map[clean_lower]
            return ResolvedLexicalToken(
                raw_token=raw_token,
                normalized_text=clean,
                canonical_token=tok,
                category=get_token_category(tok),
                numeric_value=get_token_numeric_value(tok),
                confidence=1.0,
                is_cross_script=True,
            )

        # 2. Candidate-only constrained fuzzy matching
        # Only test tokens with plausible length (>= 3 chars) against known candidates
        if len(clean) >= 3 and self._all_alias_candidates:
            # Find closest matches among registered alias candidates
            best_match = None
            best_ratio = 0.0
            for candidate in self._all_alias_candidates:
                # Plausible candidate check: length difference <= 2 and common prefix/chars
                if abs(len(clean) - len(candidate)) <= 2:
                    ratio = difflib.SequenceMatcher(None, clean, candidate).ratio()
                    if ratio > best_ratio:
                        best_ratio = ratio
                        best_match = candidate

            # Strict threshold for fuzzy acceptance (0.85+)
            if best_match and best_ratio >= 0.85:
                tok = self._lexicon_map[best_match]
                return ResolvedLexicalToken(
                    raw_token=raw_token,
                    normalized_text=clean,
                    canonical_token=tok,
                    category=get_token_category(tok),
                    numeric_value=get_token_numeric_value(tok),
                    confidence=best_ratio,
                    is_cross_script=True,
                )

        # Unknown / non-cross-script word: preserve unchanged
        return ResolvedLexicalToken(
            raw_token=raw_token,
            normalized_text=clean,
            canonical_token=None,
            category=None,
            numeric_value=None,
            confidence=0.0,
            is_cross_script=False,
        )

    def is_cross_script_token(self, token_text: str) -> bool:
        """Check if a token text matches a cross-script English lexical candidate."""
        res = self.resolve(token_text)
        return res.is_cross_script and res.canonical_token is not None

    def get_aliases_for_token(self, canonical_token: CanonicalToken) -> set[str]:
        """Return all known aliases in target script for a canonical token."""
        return self._canonical_to_aliases.get(canonical_token, set())
