"""Utility module to load packages resources."""

import json
from importlib.resources import files
from typing import Any


def load_resource(lang: str, name: str) -> dict[str, Any]:
    """Load a JSON resource dictionary for a specified language.

    Args:
        lang: Language identifier (e.g., "hi", "te").
        name: The filename of the resource without extension (e.g., "numbers",
            "temporal", "ordinals").

    Returns:
        A dictionary containing the parsed resource content.
    """
    resource_path = files("indic_itn").joinpath("resources", lang, f"{name}.json")
    with resource_path.open(encoding="utf-8") as f:
        data: dict[str, Any] = json.load(f)
    return data


def get_supported_languages() -> list[str]:
    """Get a list of supported language codes based on available resources.

    Returns:
        A sorted list of supported 2-letter ISO language codes
        (e.g., ["hi", "kn", "ta", "te"]).
    """
    resource_dir = files("indic_itn").joinpath("resources")
    supported = []
    if resource_dir.is_dir():
        for item in resource_dir.iterdir():
            if (
                item.is_dir()
                and not item.name.startswith(("_", "."))
                and item.name != "cross_script_english"
            ):
                supported.append(item.name)
    return sorted(supported)


def load_english_resource(name: str) -> dict[str, Any]:
    """Load an English JSON resource dictionary.

    Args:
        name: The filename of the resource without extension (e.g., "numbers",
            "temporal", "ordinals", "keywords").

    Returns:
        A dictionary containing the parsed resource content.
    """
    return load_resource("en", name)


def load_hindi_resource(name: str) -> dict[str, Any]:
    """Load a Devanagari Hindi JSON resource dictionary.

    Args:
        name: The filename of the resource without extension (e.g., "numbers",
            "temporal", "ordinals").

    Returns:
        A dictionary containing the parsed resource content.
    """
    return load_resource("hi", name)


def load_telugu_resource(name: str) -> dict[str, Any]:
    """Load a Telugu JSON resource dictionary.

    Args:
        name: The filename of the resource without extension (e.g., "numbers",
            "temporal", "ordinals").

    Returns:
        A dictionary containing the parsed resource content.
    """
    return load_resource("te", name)


def load_kannada_resource(name: str) -> dict[str, Any]:
    """Load a Kannada JSON resource dictionary.

    Args:
        name: The filename of the resource without extension (e.g., "numbers",
            "temporal", "ordinals").

    Returns:
        A dictionary containing the parsed resource content.
    """
    return load_resource("kn", name)


def load_tamil_resource(name: str) -> dict[str, Any]:
    """Load a Tamil JSON resource dictionary.

    Args:
        name: The filename of the resource without extension (e.g., "numbers",
            "temporal", "ordinals").

    Returns:
        A dictionary containing the parsed resource content.
    """
    return load_resource("ta", name)


def load_odia_resource(name: str) -> dict[str, Any]:
    """Load an Odia JSON resource dictionary.

    Args:
        name: The filename of the resource without extension (e.g., "numbers",
            "temporal", "ordinals").

    Returns:
        A dictionary containing the parsed resource content.
    """
    return load_resource("or", name)


def load_marathi_resource(name: str) -> dict[str, Any]:
    """Load a Marathi JSON resource dictionary.

    Args:
        name: The filename of the resource without extension (e.g., "numbers",
            "temporal", "ordinals", "keywords").

    Returns:
        A dictionary containing the parsed resource content.
    """
    return load_resource("mr", name)


def load_punjabi_resource(name: str) -> dict[str, Any]:
    """Load a Punjabi JSON resource dictionary.

    Args:
        name: The filename of the resource without extension (e.g., "numbers",
            "temporal", "ordinals", "keywords").

    Returns:
        A dictionary containing the parsed resource content.
    """
    return load_resource("pa", name)
