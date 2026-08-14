"""Test suite demonstrating dynamic registration of a 5th Indian language (Malayalam) without touching core engine."""

from indic_itn import (
    IndicITNEngine,
    get_language,
    list_registered_languages,
    register_language,
)
from indic_itn.languages.base import BaseLanguage


class MalayalamLanguage(BaseLanguage):
    """Mock/Plugin implementation for Malayalam (ml) language."""

    def __init__(self) -> None:
        """Initialize Malayalam language plugin."""
        super().__init__(lang_code="hi")  # reuses structure for demonstration
        self.lang_code = "ml"


def test_register_new_language_plugin() -> None:
    """Verify registering Malayalam ('ml') allows normalizing via core engine without code changes."""
    register_language("ml", MalayalamLanguage)

    supported = list_registered_languages()
    assert "ml" in supported

    plugin = get_language("ml")
    assert isinstance(plugin, MalayalamLanguage)
    assert plugin.lang_code == "ml"

    engine = IndicITNEngine(lang="ml")
    res = engine.normalize("என் போன் நம்பர் नौ आठ सात छह पाँच चार तीन दो एक शून्य")
    assert "9876543210" in res
