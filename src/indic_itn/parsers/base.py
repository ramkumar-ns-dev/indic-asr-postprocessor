"""Abstract base class for all entity parsers."""

from abc import ABC, abstractmethod

from indic_itn.base import Entity


class BaseParser(ABC):
    """Abstract base class for parsing detected entities into normalized text."""

    @property
    @abstractmethod
    def entity_type(self) -> str:
        """The entity type this parser is responsible for.

        Returns:
            The string identifier of the entity type.
        """
        pass

    @abstractmethod
    def parse(self, entity: Entity) -> str:
        """Parse a detected Entity into its normalized string format.

        Args:
            entity: The detected Entity object.

        Returns:
            The normalized string representation of the entity.
        """
        pass
