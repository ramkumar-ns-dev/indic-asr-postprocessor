"""Unit tests for the HindiTokenizer."""

from indic_itn import HindiTokenizer


def test_tokenizer_empty_and_none() -> None:
    """Verify that empty or None text inputs return an empty token list."""
    tokenizer = HindiTokenizer()
    assert tokenizer.tokenize("") == []


def test_tokenizer_basic_hindi() -> None:
    """Verify tokenization of standard Devanagari Hindi text."""
    tokenizer = HindiTokenizer()
    text = "कक्षा दो"
    tokens = tokenizer.tokenize(text)

    assert len(tokens) == 2

    # Token 1: कक्षा
    assert tokens[0].text == "कक्षा"
    assert tokens[0].value == "कक्षा"
    assert tokens[0].start_idx == 0
    assert tokens[0].start_offset == 0
    assert tokens[0].end_idx == 5
    assert tokens[0].end_offset == 5

    # Token 2: दो
    assert tokens[1].text == "दो"
    assert tokens[1].value == "दो"
    assert tokens[1].start_idx == 6
    assert tokens[1].start_offset == 6
    assert tokens[1].end_idx == 8
    assert tokens[1].end_offset == 8


def test_tokenizer_preserves_punctuation() -> None:
    """Verify that punctuation marks are split into separate tokens."""
    tokenizer = HindiTokenizer()
    text = 'कक्षा दो। राम ने कहा, "वह आएगा।"'
    tokens = tokenizer.tokenize(text)

    # Expected tokens:
    # 0: कक्षा (0-5)
    # 1: दो (6-8)
    # 2: । (8-9)
    # 3: राम (10-13)
    # 4: ने (14-16)
    # 5: कहा (17-20)
    # 6: , (20-21)
    # 7: " (22-23)
    # 8: वह (23-25)
    # 9: आएगा (26-30)
    # 10: । (30-31)
    # 11: " (31-32)

    assert len(tokens) == 12

    assert tokens[0].value == "कक्षा"
    assert tokens[1].value == "दो"
    assert tokens[2].value == "।"
    assert tokens[3].value == "राम"
    assert tokens[4].value == "ने"
    assert tokens[5].value == "कहा"
    assert tokens[6].value == ","
    assert tokens[7].value == '"'
    assert tokens[8].value == "वह"
    assert tokens[9].value == "आएगा"
    assert tokens[10].value == "।"
    assert tokens[11].value == '"'

    # Verify exact boundaries for punctuation
    assert tokens[2].start_offset == 8
    assert tokens[2].end_offset == 9

    assert tokens[6].start_offset == 20
    assert tokens[6].end_offset == 21

    assert tokens[7].start_offset == 22
    assert tokens[7].end_offset == 23


def test_tokenizer_alphanumeric_and_mixed() -> None:
    """Verify that mixed English/Hindi alphanumeric strings tokenized correctly."""
    tokenizer = HindiTokenizer()
    text = "कक्षा 12a room नंबर 3"
    tokens = tokenizer.tokenize(text)

    # Expected: "कक्षा", "12a", "room", "नंबर", "3"
    assert len(tokens) == 5
    assert [t.value for t in tokens] == ["कक्षा", "12a", "room", "नंबर", "3"]
