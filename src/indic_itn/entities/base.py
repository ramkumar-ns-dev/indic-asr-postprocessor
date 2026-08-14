from abc import ABC, abstractmethod

from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.span import Span
from indic_itn.languages.base import BaseLanguage


class BaseEntityHandler(ABC):
    """Abstract base class for entity detection and normalization parsing."""

    @property
    @abstractmethod
    def entity_type(self) -> str:
        """Return the string identifier of the entity type handled by this class."""
        pass

    @abstractmethod
    def parse(
        self,
        span: Span,
        lang: BaseLanguage,
        config: PipelineConfig | None = None,
    ) -> str:
        """Parse a detected Span into its canonical normalized text.

        Args:
            span: Detected Span object.
            lang: BaseLanguage plugin instance for the target language.
            config: Optional PipelineConfig options.

        Returns:
            Normalized string representation.
        """
        pass
