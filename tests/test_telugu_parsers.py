"""Unit tests for individual Telugu parsers."""

from indic_itn.base import Entity
from indic_itn.parsers import (
    TeluguCurrencyParser,
    TeluguDateParser,
    TeluguDecimalParser,
    TeluguNumberParser,
    TeluguOtpParser,
    TeluguPercentageParser,
    TeluguPhoneParser,
    TeluguTimeParser,
)


def test_telugu_number_parser() -> None:
    """Test TeluguNumberParser conversion from words to digits."""
    parser = TeluguNumberParser()

    assert parser.parse(Entity("రెండు", "number", 0, 5)) == "2"
    assert parser.parse(Entity("పది", "number", 0, 4)) == "10"
    assert parser.parse(Entity("యాభై ఆరు", "number", 0, 8)) == "56"
    assert (
        parser.parse(Entity("రెండు కోట్లు ఐదు లక్షల పది వేలు", "number", 0, 30)) == "20510000"
    )
    assert parser.parse(Entity("తొమ్మిది వందల ఇరవై మూడు", "number", 0, 24)) == "923"
    assert parser.parse(Entity("ఒక వంద", "number", 0, 6)) == "100"
    assert parser.parse(Entity("", "number", 0, 0)) == "0"


def test_telugu_currency_parser() -> None:
    """Test TeluguCurrencyParser formatting."""
    parser = TeluguCurrencyParser()

    assert parser.parse(Entity("రెండు వందల రూపాయలు", "currency", 0, 18)) == "₹200"
    assert parser.parse(Entity("యాభై రూపాయలు ఇరవై పైసలు", "currency", 0, 24)) == "₹50.20"
    assert parser.parse(Entity("పది పైసలు", "currency", 0, 9)) == "₹0.10"
    assert parser.parse(Entity("రూపాయలు", "currency", 0, 7)) == "₹0"


def test_telugu_date_parser() -> None:
    """Test TeluguDateParser formatting."""
    parser = TeluguDateParser()

    assert (
        parser.parse(Entity("ఇరవై ఐదు డిసెంబర్ రెండు వేల ఇరవై ఐదు", "date", 0, 38))
        == "25 డిసెంబర్ 2025"
    )
    assert parser.parse(Entity("డిసెంబర్ ఇరవై ఐదు", "date", 0, 17)) == "డిసెంబర్ 25"
    assert parser.parse(Entity("డిసెంబర్", "date", 0, 8)) == "డిసెంబర్"
    assert parser.parse(Entity("సోమవారం", "date", 0, 7)) == "సోమవారం"


def test_telugu_decimal_parser() -> None:
    """Test TeluguDecimalParser formatting."""
    parser = TeluguDecimalParser()

    assert parser.parse(Entity("తొమ్మిది దశాంశం ఐదు", "decimal", 0, 19)) == "9.5"
    assert parser.parse(Entity("మూడు పాయింట్ ఒకటి నాలుగు", "decimal", 0, 23)) == "3.14"
    assert parser.parse(Entity("రెండు", "decimal", 0, 5)) == "2"


def test_telugu_otp_parser() -> None:
    """Test TeluguOtpParser formatting."""
    parser = TeluguOtpParser()

    assert parser.parse(Entity("ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి", "otp", 0, 30)) == "654321"
    assert parser.parse(Entity("౬౫౪౩౨౧", "otp", 0, 6)) == "654321"


def test_telugu_percentage_parser() -> None:
    """Test TeluguPercentageParser formatting."""
    parser = TeluguPercentageParser()

    assert parser.parse(Entity("ఇరవై ఐదు శాతం", "percentage", 0, 13)) == "25%"
    assert parser.parse(Entity("వంద శాతం", "percentage", 0, 8)) == "100%"
    assert parser.parse(Entity("శాతం", "percentage", 0, 4)) == "0%"


def test_telugu_phone_parser() -> None:
    """Test TeluguPhoneParser formatting."""
    parser = TeluguPhoneParser()

    assert (
        parser.parse(
            Entity(
                "తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా",
                "phone",
                0,
                57,
            )
        )
        == "9876543210"
    )
    assert parser.parse(Entity("ప్లస్ తొమ్మిది ఒకటి", "phone", 0, 18)) == "+91"
    assert parser.parse(Entity("డబుల్ తొమ్మిది", "phone", 0, 14)) == "99"
    assert parser.parse(Entity("ట్రిపుల్ ఎనిమిది", "phone", 0, 16)) == "888"


def test_telugu_time_parser() -> None:
    """Test TeluguTimeParser formatting."""
    parser = TeluguTimeParser()

    assert parser.parse(Entity("ఐదు గంటల ముప్పై నిమిషాలు", "time", 0, 24)) == "5:30"
    assert parser.parse(Entity("ఏడు గంటలకు", "time", 0, 10)) == "7:00"
    assert parser.parse(Entity("సాడే ఐదు", "time", 0, 8)) == "5:30"
    assert parser.parse(Entity("సాడె ఐదు", "time", 0, 8)) == "5:30"
    assert parser.parse(Entity("పావు తక్కువ ఆరు", "time", 0, 15)) == "5:45"
    assert parser.parse(Entity("ఉదయం పావు తక్కువ ఆరు", "time", 0, 21)) == "am 5:45"
    assert parser.parse(Entity("పావు తక్కువ ఆరు pm", "time", 0, 18)) == "5:45 pm"
    assert parser.parse(Entity("డేఢ్ గంటలు", "time", 0, 10)) == "1:30"
    assert parser.parse(Entity("ఢాయ్ గంటలు", "time", 0, 10)) == "2:30"
    assert parser.parse(Entity("ఒకటి నర", "time", 0, 7)) == "1:30"
    assert parser.parse(Entity("ఐదు పావు", "time", 0, 8)) == "5:15"
    assert parser.parse(Entity("పావు ఐదు", "time", 0, 8)) == "5:15"
    assert parser.parse(Entity("ఉదయం ఐదు గంటలు", "time", 0, 14)) == "am 5:00"
    assert parser.parse(Entity("సాయంత్రం ఏడు గంటలు", "time", 0, 18)) == "pm 7:00"
    assert parser.parse(Entity("ఐదు నిమిషాలు", "time", 0, 12)) == "5 నిమిషాలు"
    assert parser.parse(Entity("ఏదో భాష", "time", 0, 7)) == "ఏదో భాష"
