"""Kannada language plugin implementation for Indic ITN."""

from indic_itn.languages.base import BaseLanguage


class KannadaLanguage(BaseLanguage):
    """Kannada language plugin for Kannada script and spoken Kannada."""

    def __init__(self) -> None:
        """Initialize Kannada language plugin."""
        super().__init__(lang_code="kn")
