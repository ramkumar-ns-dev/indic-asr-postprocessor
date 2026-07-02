"""Utility module to load packages resources."""

import json
from importlib.resources import files
from typing import Any


def load_hindi_resource(name: str) -> dict[str, Any]:
    """Load a Devanagari Hindi JSON resource dictionary.

    Args:
        name: The filename of the resource without extension (e.g., "numbers",
            "temporal", "ordinals").

    Returns:
        A dictionary containing the parsed resource content.
    """
    resource_path = files("indic_itn").joinpath("resources", "hi", f"{name}.json")
    with resource_path.open(encoding="utf-8") as f:
        data: dict[str, Any] = json.load(f)
    return data
