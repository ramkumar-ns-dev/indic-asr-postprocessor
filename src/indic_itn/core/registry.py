"""Language and Entity Plugin Registry for dynamic plugin management."""

import threading

from indic_itn.core.exceptions import UnsupportedLanguageError
from indic_itn.languages.base import BaseLanguage
from indic_itn.loader import get_supported_languages

_LANGUAGES_LOCK = threading.Lock()
_LANGUAGE_REGISTRY: dict[str, type[BaseLanguage]] = {}
_LANGUAGE_INSTANCES: dict[str, BaseLanguage] = {}


def register_language(lang_code: str, language_cls: type[BaseLanguage]) -> None:
    """Register a new language plugin class under an ISO language code.

    Args:
        lang_code: The 2-letter ISO language code (e.g., 'hi', 'ta', 'te', 'kn', 'ml').
        language_cls: Subclass of BaseLanguage implementing language resources and rules.
    """
    code = lang_code.lower().strip()
    with _LANGUAGES_LOCK:
        _LANGUAGE_REGISTRY[code] = language_cls
        # Invalidate cached instance if re-registered
        _LANGUAGE_INSTANCES.pop(code, None)


def get_language(lang_code: str) -> BaseLanguage:
    """Retrieve or instantiate a language plugin instance by code.

    Args:
        lang_code: The 2-letter ISO language code.

    Returns:
        The singleton instance of BaseLanguage for the requested language.

    Raises:
        UnsupportedLanguageError: If the requested language code is not registered.
    """
    code = lang_code.lower().strip()

    with _LANGUAGES_LOCK:
        if code in _LANGUAGE_INSTANCES:
            return _LANGUAGE_INSTANCES[code]

        if code in _LANGUAGE_REGISTRY:
            instance = _LANGUAGE_REGISTRY[code]()
            _LANGUAGE_INSTANCES[code] = instance
            return instance

    # Auto-register default built-in language if available
    _auto_register_defaults()

    with _LANGUAGES_LOCK:
        if code in _LANGUAGE_INSTANCES:
            return _LANGUAGE_INSTANCES[code]

        if code in _LANGUAGE_REGISTRY:
            instance = _LANGUAGE_REGISTRY[code]()
            _LANGUAGE_INSTANCES[code] = instance
            return instance

    supported = get_supported_languages()
    raise UnsupportedLanguageError(code, supported)


def list_registered_languages() -> list[str]:
    """Return a sorted list of registered 2-letter ISO language codes."""
    _auto_register_defaults()
    with _LANGUAGES_LOCK:
        keys = set(_LANGUAGE_REGISTRY.keys()) | set(get_supported_languages())
        return sorted(list(keys))


def _auto_register_defaults() -> None:
    """Auto-register default Indic language plugins if not already registered."""
    from indic_itn.languages.english import EnglishLanguage
    from indic_itn.languages.hindi import HindiLanguage
    from indic_itn.languages.kannada import KannadaLanguage
    from indic_itn.languages.marathi import MarathiLanguage
    from indic_itn.languages.odia import OdiaLanguage
    from indic_itn.languages.punjabi import PunjabiLanguage
    from indic_itn.languages.tamil import TamilLanguage
    from indic_itn.languages.telugu import TeluguLanguage

    defaults: dict[str, type[BaseLanguage]] = {
        "hi": HindiLanguage,
        "ta": TamilLanguage,
        "te": TeluguLanguage,
        "kn": KannadaLanguage,
        "en": EnglishLanguage,
        "or": OdiaLanguage,
        "mr": MarathiLanguage,
        "pa": PunjabiLanguage,
    }

    with _LANGUAGES_LOCK:
        for code, cls in defaults.items():
            if code not in _LANGUAGE_REGISTRY:
                _LANGUAGE_REGISTRY[code] = cls
