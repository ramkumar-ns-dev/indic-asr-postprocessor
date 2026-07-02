"""Unit tests for the SimpleRewriter."""

import pytest
from indic_itn.base import Entity
from indic_itn.rewriter import SimpleRewriter


def test_rewriter_single_replacement() -> None:
    """Verify a single replacement preserves surrounding text."""
    rewriter = SimpleRewriter()
    text = "कक्षा दो।"
    entity = Entity("दो", "number", 6, 8)
    rewrites = {entity: "2"}

    result = rewriter.rewrite(text, rewrites)
    assert result == "कक्षा 2।"


def test_rewriter_multiple_replacements() -> None:
    """Verify multiple replacements are processed left-to-right correctly."""
    rewriter = SimpleRewriter()
    text = "पहला स्थान दो और दूसरा स्थान तीन।"
    entity1 = Entity("पहला", "number", 0, 4)
    entity2 = Entity("दो", "number", 11, 13)
    entity3 = Entity("दूसरा", "number", 17, 22)
    entity4 = Entity("तीन", "number", 29, 32)

    rewrites = {
        entity1: "1",
        entity2: "2",
        entity3: "2",
        entity4: "3",
    }

    result = rewriter.rewrite(text, rewrites)
    assert result == "1 स्थान 2 और 2 स्थान 3।"


def test_rewriter_preserves_spaces_and_tabs() -> None:
    """Verify that multiple consecutive spaces and tabs are preserved."""
    rewriter = SimpleRewriter()
    text = "पहला\t  और   दूसरा।"
    entity1 = Entity("पहला", "number", 0, 4)
    entity2 = Entity("दूसरा", "number", 12, 17)

    rewrites = {
        entity1: "1",
        entity2: "2",
    }

    result = rewriter.rewrite(text, rewrites)
    assert result == "1\t  और   2।"


def test_rewriter_boundary_conditions() -> None:
    """Verify replacements at the extreme start and end of the string."""
    rewriter = SimpleRewriter()

    # 1. At start
    text = "दो सेब"
    entity = Entity("दो", "number", 0, 2)
    assert rewriter.rewrite(text, {entity: "2"}) == "2 सेब"

    # 2. At end
    text = "सेब दो"
    entity = Entity("दो", "number", 4, 6)
    assert rewriter.rewrite(text, {entity: "2"}) == "सेब 2"


def test_rewriter_empty_dict() -> None:
    """Verify that empty entity dictionary returns the text unmodified."""
    rewriter = SimpleRewriter()
    text = "कक्षा दो।"
    assert rewriter.rewrite(text, {}) == text


def test_rewriter_raises_value_error_on_overlap() -> None:
    """Verify that overlapping entities cause a ValueError."""
    rewriter = SimpleRewriter()
    text = "कक्षा दो।"

    # overlap case: first entity from index 3 to 8, second from 6 to 9
    entity1 = Entity("क्षा दो", "number", 3, 8)
    entity2 = Entity("दो।", "number", 6, 9)

    rewrites = {
        entity1: "1",
        entity2: "2",
    }

    with pytest.raises(ValueError, match="Overlapping entities detected"):
        rewriter.rewrite(text, rewrites)
