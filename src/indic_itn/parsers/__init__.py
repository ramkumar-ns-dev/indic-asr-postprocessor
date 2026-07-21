"""Available entity parsers for the ITN pipeline."""

from indic_itn.parsers.base import BaseParser
from indic_itn.parsers.currency import (
    CurrencyParser,
    HindiCurrencyParser,
    TeluguCurrencyParser,
)
from indic_itn.parsers.date import DateParser, HindiDateParser, TeluguDateParser
from indic_itn.parsers.decimal import (
    DecimalParser,
    HindiDecimalParser,
    TeluguDecimalParser,
)
from indic_itn.parsers.number import (
    HindiNumberParser,
    NumberParser,
    TeluguNumberParser,
)
from indic_itn.parsers.otp import HindiOtpParser, OtpParser, TeluguOtpParser
from indic_itn.parsers.percentage import (
    HindiPercentageParser,
    PercentageParser,
    TeluguPercentageParser,
)
from indic_itn.parsers.phone import (
    HindiPhoneParser,
    PhoneParser,
    TeluguPhoneParser,
)
from indic_itn.parsers.time import HindiTimeParser, TeluguTimeParser, TimeParser

__all__ = [
    "BaseParser",
    "CurrencyParser",
    "DateParser",
    "DecimalParser",
    "HindiCurrencyParser",
    "HindiDateParser",
    "HindiDecimalParser",
    "HindiNumberParser",
    "HindiOtpParser",
    "HindiPercentageParser",
    "HindiPhoneParser",
    "HindiTimeParser",
    "NumberParser",
    "OtpParser",
    "PercentageParser",
    "PhoneParser",
    "TeluguCurrencyParser",
    "TeluguDateParser",
    "TeluguDecimalParser",
    "TeluguNumberParser",
    "TeluguOtpParser",
    "TeluguPercentageParser",
    "TeluguPhoneParser",
    "TeluguTimeParser",
    "TimeParser",
]
