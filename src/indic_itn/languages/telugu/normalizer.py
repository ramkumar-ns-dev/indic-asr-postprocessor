"""Telugu language plugin implementation for Indic ITN."""

from indic_itn.languages.base import BaseLanguage


class TeluguLanguage(BaseLanguage):
    """Telugu language plugin for Telugu script and spoken Telugu."""

    def __init__(self) -> None:
        """Initialize Telugu language plugin."""
        super().__init__(lang_code="te")
