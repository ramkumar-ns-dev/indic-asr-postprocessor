"""Tamil language plugin implementation for Indic ITN."""

from indic_itn.languages.base import BaseLanguage


class TamilLanguage(BaseLanguage):
    """Tamil language plugin for Tamil script and spoken Tamil."""

    def __init__(self) -> None:
        """Initialize Tamil language plugin."""
        super().__init__(lang_code="ta")
