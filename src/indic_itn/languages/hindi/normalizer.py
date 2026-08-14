"""Hindi language plugin implementation for Indic ITN."""

from indic_itn.languages.base import BaseLanguage


class HindiLanguage(BaseLanguage):
    """Hindi language plugin for Devanagari script and spoken Hindi."""

    def __init__(self) -> None:
        """Initialize Hindi language plugin."""
        super().__init__(lang_code="hi")
