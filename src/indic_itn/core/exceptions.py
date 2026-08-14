"""Custom exception hierarchy for the Indic ITN framework."""


class IndicITNError(Exception):
    """Base class for all Indic ITN exceptions."""

    pass


class UnsupportedLanguageError(IndicITNError):
    """Raised when an invalid or unsupported language code is specified."""

    def __init__(self, lang: str, supported: list[str]) -> None:
        """Initialize exception with requested language and supported list."""
        super().__init__(
            f"Unsupported language code '{lang}'. Supported languages are: {supported}"
        )
        self.lang = lang
        self.supported = supported


class ParsingError(IndicITNError):
    """Raised when parsing fails catastrophically (handled gracefully by engine)."""

    pass


class ConfigurationError(IndicITNError):
    """Raised when pipeline or entity configuration is invalid."""

    pass
