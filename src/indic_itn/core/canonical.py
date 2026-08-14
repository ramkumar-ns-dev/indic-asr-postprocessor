"""Canonical semantic vocabulary layer for Indic ITN.

Defines standardized semantic representations for numbers, operators, currency,
percentages, temporal entities, ordinals, and units.
"""

from enum import StrEnum


class CanonicalCategory(StrEnum):
    """Broad semantic category of a canonical lexical token."""

    DIGIT = "digit"
    NUMBER = "number"
    MULTIPLIER = "multiplier"
    OPERATOR = "operator"
    PERCENTAGE = "percentage"
    CURRENCY = "currency"
    TIME = "time"
    DATE = "date"
    ORDINAL = "ordinal"
    UNIT = "unit"
    CONTEXT = "context"


class CanonicalToken(StrEnum):
    """Standardized canonical lexical tokens across native and cross-script inputs."""

    # Digits
    ZERO = "ZERO"
    ONE = "ONE"
    TWO = "TWO"
    THREE = "THREE"
    FOUR = "FOUR"
    FIVE = "FIVE"
    SIX = "SIX"
    SEVEN = "SEVEN"
    EIGHT = "EIGHT"
    NINE = "NINE"

    # Teens & Tens
    TEN = "TEN"
    ELEVEN = "ELEVEN"
    TWELVE = "TWELVE"
    THIRTEEN = "THIRTEEN"
    FOURTEEN = "FOURTEEN"
    FIFTEEN = "FIFTEEN"
    SIXTEEN = "SIXTEEN"
    SEVENTEEN = "SEVENTEEN"
    EIGHTEEN = "EIGHTEEN"
    NINETEEN = "NINETEEN"
    TWENTY = "TWENTY"
    THIRTY = "THIRTY"
    FORTY = "FORTY"
    FIFTY = "FIFTY"
    SIXTY = "SIXTY"
    SEVENTY = "SEVENTY"
    EIGHTY = "EIGHTY"
    NINETY = "NINETY"

    # Multipliers / Scales
    HUNDRED = "HUNDRED"
    THOUSAND = "THOUSAND"
    LAKH = "LAKH"
    LAC = "LAC"
    CRORE = "CRORE"
    MILLION = "MILLION"
    BILLION = "BILLION"

    # Operators
    DOUBLE = "DOUBLE"
    TRIPLE = "TRIPLE"
    POINT = "POINT"
    DECIMAL = "DECIMAL"
    PLUS = "PLUS"
    MINUS = "MINUS"

    # Percentage
    PERCENT = "PERCENT"
    PERCENTAGE = "PERCENTAGE"

    # Currency
    RUPEE = "RUPEE"
    RUPEES = "RUPEES"
    INR = "INR"
    PAISE = "PAISE"
    DOLLAR = "DOLLAR"
    DOLLARS = "DOLLARS"
    CENT = "CENT"
    CENTS = "CENTS"

    # Time / Temporal
    AM = "AM"
    PM = "PM"
    O_CLOCK = "O_CLOCK"
    HOURS = "HOURS"
    MINUTES = "MINUTES"
    SECONDS = "SECONDS"
    HALF = "HALF"
    QUARTER = "QUARTER"
    PAST = "PAST"
    TO = "TO"

    # Months
    JANUARY = "JANUARY"
    FEBRUARY = "FEBRUARY"
    MARCH = "MARCH"
    APRIL = "APRIL"
    MAY = "MAY"
    JUNE = "JUNE"
    JULY = "JULY"
    AUGUST = "AUGUST"
    SEPTEMBER = "SEPTEMBER"
    OCTOBER = "OCTOBER"
    NOVEMBER = "NOVEMBER"
    DECEMBER = "DECEMBER"

    # Ordinals
    FIRST = "FIRST"
    SECOND = "SECOND"
    THIRD = "THIRD"
    FOURTH = "FOURTH"
    FIFTH = "FIFTH"
    SIXTH = "SIXTH"
    SEVENTH = "SEVENTH"
    EIGHTH = "EIGHTH"
    NINTH = "NINTH"
    TENTH = "TENTH"
    ELEVENTH = "ELEVENTH"
    TWELFTH = "TWELFTH"
    THIRTEENTH = "THIRTEENTH"
    FOURTEENTH = "FOURTEENTH"
    FIFTEENTH = "FIFTEENTH"
    SIXTEENTH = "SIXTEENTH"
    SEVENTEENTH = "SEVENTEENTH"
    EIGHTEENTH = "EIGHTEENTH"
    NINETEENTH = "NINETEENTH"
    TWENTIETH = "TWENTIETH"
    TWENTY_FIRST = "TWENTY_FIRST"
    TWENTY_SECOND = "TWENTY_SECOND"
    TWENTY_THIRD = "TWENTY_THIRD"
    TWENTY_FOURTH = "TWENTY_FOURTH"
    TWENTY_FIFTH = "TWENTY_FIFTH"
    THIRTIETH = "THIRTIETH"
    THIRTY_FIRST = "THIRTY_FIRST"

    # Units
    KG = "KG"
    KILOGRAM = "KILOGRAM"
    KM = "KM"
    KILOMETER = "KILOMETER"
    METER = "METER"
    CM = "CM"
    CENTIMETER = "CENTIMETER"
    MM = "MM"
    LITRE = "LITRE"
    LITER = "LITER"
    INCH = "INCH"
    FEET = "FEET"

    # Context Triggers
    PHONE = "PHONE"
    MOBILE = "MOBILE"
    NUMBER_CONTEXT = "NUMBER_CONTEXT"
    OTP = "OTP"


CANONICAL_DIGIT_VALUES: dict[CanonicalToken, int] = {
    CanonicalToken.ZERO: 0,
    CanonicalToken.ONE: 1,
    CanonicalToken.TWO: 2,
    CanonicalToken.THREE: 3,
    CanonicalToken.FOUR: 4,
    CanonicalToken.FIVE: 5,
    CanonicalToken.SIX: 6,
    CanonicalToken.SEVEN: 7,
    CanonicalToken.EIGHT: 8,
    CanonicalToken.NINE: 9,
}

CANONICAL_NUMBER_VALUES: dict[CanonicalToken, int] = {
    **CANONICAL_DIGIT_VALUES,
    CanonicalToken.TEN: 10,
    CanonicalToken.ELEVEN: 11,
    CanonicalToken.TWELVE: 12,
    CanonicalToken.THIRTEEN: 13,
    CanonicalToken.FOURTEEN: 14,
    CanonicalToken.FIFTEEN: 15,
    CanonicalToken.SIXTEEN: 16,
    CanonicalToken.SEVENTEEN: 17,
    CanonicalToken.EIGHTEEN: 18,
    CanonicalToken.NINETEEN: 19,
    CanonicalToken.TWENTY: 20,
    CanonicalToken.THIRTY: 30,
    CanonicalToken.FORTY: 40,
    CanonicalToken.FIFTY: 50,
    CanonicalToken.SIXTY: 60,
    CanonicalToken.SEVENTY: 70,
    CanonicalToken.EIGHTY: 80,
    CanonicalToken.NINETY: 90,
}

CANONICAL_MULTIPLIER_VALUES: dict[CanonicalToken, int] = {
    CanonicalToken.HUNDRED: 100,
    CanonicalToken.THOUSAND: 1000,
    CanonicalToken.LAKH: 100000,
    CanonicalToken.LAC: 100000,
    CanonicalToken.CRORE: 10000000,
    CanonicalToken.MILLION: 1000000,
    CanonicalToken.BILLION: 1000000000,
}

CANONICAL_ORDINAL_VALUES: dict[CanonicalToken, int] = {
    CanonicalToken.FIRST: 1,
    CanonicalToken.SECOND: 2,
    CanonicalToken.THIRD: 3,
    CanonicalToken.FOURTH: 4,
    CanonicalToken.FIFTH: 5,
    CanonicalToken.SIXTH: 6,
    CanonicalToken.SEVENTH: 7,
    CanonicalToken.EIGHTH: 8,
    CanonicalToken.NINTH: 9,
    CanonicalToken.TENTH: 10,
    CanonicalToken.ELEVENTH: 11,
    CanonicalToken.TWELFTH: 12,
    CanonicalToken.THIRTEENTH: 13,
    CanonicalToken.FOURTEENTH: 14,
    CanonicalToken.FIFTEENTH: 15,
    CanonicalToken.SIXTEENTH: 16,
    CanonicalToken.SEVENTEENTH: 17,
    CanonicalToken.EIGHTEENTH: 18,
    CanonicalToken.NINETEENTH: 19,
    CanonicalToken.TWENTIETH: 20,
    CanonicalToken.TWENTY_FIRST: 21,
    CanonicalToken.TWENTY_SECOND: 22,
    CanonicalToken.TWENTY_THIRD: 23,
    CanonicalToken.TWENTY_FOURTH: 24,
    CanonicalToken.TWENTY_FIFTH: 25,
    CanonicalToken.THIRTIETH: 30,
    CanonicalToken.THIRTY_FIRST: 31,
}

CANONICAL_MONTH_VALUES: dict[CanonicalToken, int] = {
    CanonicalToken.JANUARY: 1,
    CanonicalToken.FEBRUARY: 2,
    CanonicalToken.MARCH: 3,
    CanonicalToken.APRIL: 4,
    CanonicalToken.MAY: 5,
    CanonicalToken.JUNE: 6,
    CanonicalToken.JULY: 7,
    CanonicalToken.AUGUST: 8,
    CanonicalToken.SEPTEMBER: 9,
    CanonicalToken.OCTOBER: 10,
    CanonicalToken.NOVEMBER: 11,
    CanonicalToken.DECEMBER: 12,
}

TOKEN_TO_CATEGORY: dict[CanonicalToken, CanonicalCategory] = {}
for tok in CANONICAL_DIGIT_VALUES:
    TOKEN_TO_CATEGORY[tok] = CanonicalCategory.DIGIT
for tok in CANONICAL_NUMBER_VALUES:
    if tok not in TOKEN_TO_CATEGORY:
        TOKEN_TO_CATEGORY[tok] = CanonicalCategory.NUMBER
for tok in CANONICAL_MULTIPLIER_VALUES:
    TOKEN_TO_CATEGORY[tok] = CanonicalCategory.MULTIPLIER
for tok in (
    CanonicalToken.DOUBLE,
    CanonicalToken.TRIPLE,
    CanonicalToken.POINT,
    CanonicalToken.DECIMAL,
    CanonicalToken.PLUS,
    CanonicalToken.MINUS,
):
    TOKEN_TO_CATEGORY[tok] = CanonicalCategory.OPERATOR
for tok in (CanonicalToken.PERCENT, CanonicalToken.PERCENTAGE):
    TOKEN_TO_CATEGORY[tok] = CanonicalCategory.PERCENTAGE
for tok in (
    CanonicalToken.RUPEE,
    CanonicalToken.RUPEES,
    CanonicalToken.INR,
    CanonicalToken.PAISE,
    CanonicalToken.DOLLAR,
    CanonicalToken.DOLLARS,
    CanonicalToken.CENT,
    CanonicalToken.CENTS,
):
    TOKEN_TO_CATEGORY[tok] = CanonicalCategory.CURRENCY
for tok in (
    CanonicalToken.AM,
    CanonicalToken.PM,
    CanonicalToken.O_CLOCK,
    CanonicalToken.HOURS,
    CanonicalToken.MINUTES,
    CanonicalToken.SECONDS,
    CanonicalToken.HALF,
    CanonicalToken.QUARTER,
    CanonicalToken.PAST,
    CanonicalToken.TO,
):
    TOKEN_TO_CATEGORY[tok] = CanonicalCategory.TIME
for tok in CANONICAL_MONTH_VALUES:
    TOKEN_TO_CATEGORY[tok] = CanonicalCategory.DATE
for tok in CANONICAL_ORDINAL_VALUES:
    TOKEN_TO_CATEGORY[tok] = CanonicalCategory.ORDINAL
for tok in (
    CanonicalToken.KG,
    CanonicalToken.KILOGRAM,
    CanonicalToken.KM,
    CanonicalToken.KILOMETER,
    CanonicalToken.METER,
    CanonicalToken.CM,
    CanonicalToken.CENTIMETER,
    CanonicalToken.MM,
    CanonicalToken.LITRE,
    CanonicalToken.LITER,
    CanonicalToken.INCH,
    CanonicalToken.FEET,
):
    TOKEN_TO_CATEGORY[tok] = CanonicalCategory.UNIT
for tok in (
    CanonicalToken.PHONE,
    CanonicalToken.MOBILE,
    CanonicalToken.NUMBER_CONTEXT,
    CanonicalToken.OTP,
):
    TOKEN_TO_CATEGORY[tok] = CanonicalCategory.CONTEXT


def get_token_category(token: CanonicalToken) -> CanonicalCategory:
    """Get the semantic category for a given CanonicalToken."""
    return TOKEN_TO_CATEGORY.get(token, CanonicalCategory.CONTEXT)


def get_token_numeric_value(token: CanonicalToken) -> int | None:
    """Get the integer value corresponding to a canonical number, digit, multiplier, or ordinal."""
    if token in CANONICAL_NUMBER_VALUES:
        return CANONICAL_NUMBER_VALUES[token]
    if token in CANONICAL_MULTIPLIER_VALUES:
        return CANONICAL_MULTIPLIER_VALUES[token]
    if token in CANONICAL_ORDINAL_VALUES:
        return CANONICAL_ORDINAL_VALUES[token]
    return None
