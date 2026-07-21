"""Unit tests for the HindiTokenizer, TeluguTokenizer, and IndicTokenizer."""

from indic_itn import HindiTokenizer, IndicTokenizer, TeluguTokenizer


def test_tokenizer_empty_and_none() -> None:
    """Verify that empty or None text inputs return an empty token list."""
    tokenizer = HindiTokenizer()
    assert tokenizer.tokenize("") == []
    te_tokenizer = TeluguTokenizer()
    assert te_tokenizer.tokenize("") == []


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


def test_tokenizer_basic_telugu() -> None:
    """Verify tokenization of standard Telugu script text."""
    tokenizer = TeluguTokenizer()
    text = "తరగతి రెండు"
    tokens = tokenizer.tokenize(text)

    assert len(tokens) == 2
    assert tokens[0].text == "తరగతి"
    assert tokens[1].text == "రెండు"


def test_indic_tokenizer_dispatch() -> None:
    """Verify IndicTokenizer dispatching based on language code."""
    hi_tok = IndicTokenizer(lang="hi")
    tokens_hi = hi_tok.tokenize("कक्षा दो")
    assert len(tokens_hi) == 2

    te_tok = IndicTokenizer(lang="te")
    tokens_te = te_tok.tokenize("తరగతి రెండు")
    assert len(tokens_te) == 2


def test_tokenizer_preserves_punctuation() -> None:
    """Verify that punctuation marks are split into separate tokens."""
    tokenizer = HindiTokenizer()
    text = 'कक्षा दो। राम ने कहा, "वह आएगा।"'
    tokens = tokenizer.tokenize(text)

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

    assert len(tokens) == 5
    assert [t.value for t in tokens] == ["कक्षा", "12a", "room", "नंबर", "3"]
