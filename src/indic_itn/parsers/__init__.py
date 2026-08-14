"""Available entity parsers for the ITN pipeline."""

from indic_itn.parsers.base import BaseParser
from indic_itn.parsers.currency import (
    CurrencyParser,
    HindiCurrencyParser,
    KannadaCurrencyParser,
    TamilCurrencyParser,
    TeluguCurrencyParser,
)
from indic_itn.parsers.date import (
    DateParser,
    HindiDateParser,
    KannadaDateParser,
    TamilDateParser,
    TeluguDateParser,
)
from indic_itn.parsers.decimal import (
    DecimalParser,
    HindiDecimalParser,
    KannadaDecimalParser,
    TamilDecimalParser,
    TeluguDecimalParser,
)
from indic_itn.parsers.number import (
    HindiNumberParser,
    KannadaNumberParser,
    NumberParser,
    TamilNumberParser,
    TeluguNumberParser,
)
from indic_itn.parsers.otp import (
    HindiOtpParser,
    KannadaOtpParser,
    OtpParser,
    TamilOtpParser,
    TeluguOtpParser,
)
from indic_itn.parsers.percentage import (
    HindiPercentageParser,
    KannadaPercentageParser,
    PercentageParser,
    TamilPercentageParser,
    TeluguPercentageParser,
)
from indic_itn.parsers.phone import (
    HindiPhoneParser,
    KannadaPhoneParser,
    PhoneParser,
    TamilPhoneParser,
    TeluguPhoneParser,
)
from indic_itn.parsers.time import (
    HindiTimeParser,
    KannadaTimeParser,
    TamilTimeParser,
    TeluguTimeParser,
    TimeParser,
)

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
    "KannadaCurrencyParser",
    "KannadaDateParser",
    "KannadaDecimalParser",
    "KannadaNumberParser",
    "KannadaOtpParser",
    "KannadaPercentageParser",
    "KannadaPhoneParser",
    "KannadaTimeParser",
    "NumberParser",
    "OtpParser",
    "PercentageParser",
    "PhoneParser",
    "TamilCurrencyParser",
    "TamilDateParser",
    "TamilDecimalParser",
    "TamilNumberParser",
    "TamilOtpParser",
    "TamilPercentageParser",
    "TamilPhoneParser",
    "TamilTimeParser",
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
