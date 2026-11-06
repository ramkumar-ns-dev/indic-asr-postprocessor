"""Standalone currency formatting module for post-processing normalized text."""

import re
from typing import Literal

# Regex pattern for prefix currency amounts:
# Handles:
# - Optional leading sign (- or +)
# - Currency symbols: ₹, $, €, £, ¥
# - Currency codes / abbreviations: INR, USD, EUR, GBP, JPY, Rs., Rs, Re., Re
# - Optional whitespace between sign and symbol
# - Optional inner sign (e.g. ₹-1000)
# - Optional whitespace before digits
# - Integer digits (possibly already containing commas)
# - Optional decimal fractional part (.xx)
# - Boundary lookahead: not followed by digit, word character, or colon+digit (time)
PREFIX_CURRENCY_PATTERN = re.compile(
    r"(?<![a-zA-Z0-9_₹$€£¥])"
    r"(?P<lead_sign>[-+])?"
    r"(?P<symbol>[₹$€£¥]|(?:INR|USD|EUR|GBP|JPY|Rs\.|Rs|Re\.|Re)(?![a-zA-Z0-9_]))"
    r"(?P<ws1>\s*)"
    r"(?P<inner_sign>[-+])?"
    r"(?P<ws2>\s*)"
    r"(?P<integer>\d{1,3}(?:,\d+)*|\d+)"
    r"(?P<fraction>\.\d+)?"
    r"(?!\d|[a-zA-Z_]|:\d)",
    re.IGNORECASE,
)

# Regex pattern for suffix currency amounts:
# Handles:
# - Optional leading sign (- or +)
# - Integer digits (possibly already containing commas)
# - Optional decimal fractional part (.xx)
# - Followed by:
#   * Suffix symbol (₹, $, €, £, ¥) with optional whitespace
#   * Suffix code/word (INR, USD, rupees, rupees, रुपये, etc.) with required whitespace
SUFFIX_CURRENCY_PATTERN = re.compile(
    r"(?<![a-zA-Z0-9_])"
    r"(?P<lead_sign>[-+])?"
    r"(?P<integer>\d{1,3}(?:,\d+)*|\d+)"
    r"(?P<fraction>\.\d+)?"
    r"(?:"
    r"(?P<ws_sym>\s*)(?P<sym_suffix>[₹$€£¥])(?![a-zA-Z0-9_₹$€£¥])"
    r"|"
    r"(?P<ws_word>\s+)(?P<word_suffix>(?:INR|USD|EUR|GBP|JPY|Rs\.|Rs|Re\.|Re|rupees?|dollars?|pounds?|euros?|रुपये|रुपया|रुपयों|రూపాయలు|రూపాయి|ರೂಪಾಯಿ|ರೂಪಾಯಿಗಳು|ரூபாய்|ଟଙ୍କା|ਰੁਪਏ|ਰੁਪਈਏ|ਰੁਪਈਆ)(?![a-zA-Z0-9_]|\w))"
    r")",
    re.IGNORECASE,
)


def group_integer_digits(int_str: str, grouping: str = "indian") -> str:
    """Group pure integer digits using specified grouping convention.

    Args:
        int_str: String of pure ASCII digits.
        grouping: 'indian' (e.g. 1,00,000) or 'international' (e.g. 100,000).

    Returns:
        Formatted integer string with digit separators.

    Raises:
        ValueError: If grouping is not 'indian' or 'international'.
    """
    if len(int_str) <= 3:
        return int_str

    if grouping == "indian":
        last_three = int_str[-3:]
        remaining = int_str[:-3]
        groups = []
        while len(remaining) > 2:
            groups.append(remaining[-2:])
            remaining = remaining[:-2]
        if remaining:
            groups.append(remaining)
        groups.reverse()
        return ",".join(groups) + "," + last_three
    elif grouping == "international":
        groups = []
        remaining = int_str
        while len(remaining) > 3:
            groups.append(remaining[-3:])
            remaining = remaining[:-3]
        if remaining:
            groups.append(remaining)
        groups.reverse()
        return ",".join(groups)
    else:
        raise ValueError(
            f"Unsupported grouping strategy: '{grouping}'. Supported: 'indian', 'international'."
        )


def is_already_grouped(
    int_str: str, grouping: str = "indian", preserve_any_valid: bool = True
) -> bool:
    """Check whether integer string already contains valid digit grouping commas.

    Args:
        int_str: String containing digits and possibly commas.
        grouping: Expected grouping scheme ('indian' or 'international').
        preserve_any_valid: If True, preserves amounts that are already correctly
            grouped under either convention.

    Returns:
        True if int_str is already correctly grouped, False otherwise.
    """
    if "," not in int_str:
        return False

    is_valid_indian = bool(re.match(r"^\d{1,2}(?:,\d{2})*,\d{3}$", int_str))
    is_valid_intl = bool(re.match(r"^\d{1,3}(?:,\d{3})+$", int_str))

    if preserve_any_valid:
        return is_valid_indian or is_valid_intl

    if grouping == "indian":
        return is_valid_indian
    elif grouping == "international":
        return is_valid_intl
    return False


def format_integer_part(
    integer: str, grouping: str = "indian", preserve_any_valid: bool = True
) -> str:
    """Format the integer component of a matched currency amount.

    Args:
        integer: Integer string, potentially containing existing commas.
        grouping: 'indian' or 'international'.
        preserve_any_valid: If True, keep already valid grouped amounts untouched.

    Returns:
        Properly grouped integer string.
    """
    if is_already_grouped(
        integer, grouping=grouping, preserve_any_valid=preserve_any_valid
    ):
        return integer

    clean_digits = integer.replace(",", "")
    return group_integer_digits(clean_digits, grouping=grouping)


def format_currency_amounts(
    text: str,
    grouping: Literal["indian", "international"] | str = "indian",
    preserve_existing_grouping: bool = True,
) -> str:
    """Format clearly identified numeric currency amounts with thousands separators.

    This pure function acts as a deterministic post-processing layer. It identifies
    numeric currency amounts (such as '₹1000', '$50000', 'INR 100000', '1000 rupees')
    and applies digit grouping without modifying non-currency numbers, phone numbers,
    years, dates, times, measurements, or identifiers.

    Args:
        text: Input text (typically normalized output from ITN pipeline).
        grouping: Digit grouping strategy ('indian' or 'international').
            Defaults to 'indian'.
        preserve_existing_grouping: If True, amounts that already have valid grouping
            separators are left untouched (idempotent).

    Returns:
        Formatted string with grouped currency amounts.
    """
    if not text:
        return text

    if grouping not in ("indian", "international"):
        raise ValueError(
            f"Unsupported grouping strategy: '{grouping}'. Supported: 'indian', 'international'."
        )

    def _replace_prefix(m: re.Match[str]) -> str:
        lead_sign = m.group("lead_sign") or ""
        symbol = m.group("symbol")
        ws1 = m.group("ws1") or ""
        inner_sign = m.group("inner_sign") or ""
        ws2 = m.group("ws2") or ""
        integer = m.group("integer")
        fraction = m.group("fraction") or ""
        fmt_int = format_integer_part(
            integer, grouping=grouping, preserve_any_valid=preserve_existing_grouping
        )
        return f"{lead_sign}{symbol}{ws1}{inner_sign}{ws2}{fmt_int}{fraction}"

    def _replace_suffix(m: re.Match[str]) -> str:
        lead_sign = m.group("lead_sign") or ""
        integer = m.group("integer")
        fraction = m.group("fraction") or ""
        fmt_int = format_integer_part(
            integer, grouping=grouping, preserve_any_valid=preserve_existing_grouping
        )
        if m.group("sym_suffix"):
            ws = m.group("ws_sym") or ""
            suffix = m.group("sym_suffix")
        else:
            ws = m.group("ws_word") or " "
            suffix = m.group("word_suffix") or ""
        return f"{lead_sign}{fmt_int}{fraction}{ws}{suffix}"

    res = PREFIX_CURRENCY_PATTERN.sub(_replace_prefix, text)
    res = SUFFIX_CURRENCY_PATTERN.sub(_replace_suffix, res)
    return res


class CurrencyFormatter:
    """Configurable currency formatting post-processor."""

    def __init__(
        self,
        grouping: Literal["indian", "international"] | str = "indian",
        preserve_existing_grouping: bool = True,
    ) -> None:
        """Initialize CurrencyFormatter.

        Args:
            grouping: Digit grouping convention ('indian' or 'international').
            preserve_existing_grouping: Whether to preserve already validly grouped numbers.
        """
        if grouping not in ("indian", "international"):
            raise ValueError(
                f"Unsupported grouping strategy: '{grouping}'. Supported: 'indian', 'international'."
            )
        self.grouping = grouping
        self.preserve_existing_grouping = preserve_existing_grouping

    def format(self, text: str) -> str:
        """Format currency amounts in text.

        Args:
            text: Input string.

        Returns:
            String with formatted currency amounts.
        """
        return format_currency_amounts(
            text,
            grouping=self.grouping,
            preserve_existing_grouping=self.preserve_existing_grouping,
        )
