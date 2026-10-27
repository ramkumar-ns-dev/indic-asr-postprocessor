"""Default configuration parameters and pipeline policy options."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class PipelineConfig:
    """Configurable pipeline options and policies.

    Attributes:
        normalize_numbers: Enable general number normalization.
        normalize_phone_numbers: Enable phone number normalization.
        normalize_dates: Enable date normalization.
        normalize_times: Enable time normalization.
        normalize_currency: Enable currency normalization.
        normalize_percentages: Enable percentage normalization.
        normalize_decimals: Enable decimal normalization.
        normalize_ordinals: Enable ordinal normalization.
        normalize_otp: Enable OTP normalization.
        phone_format: Formatting policy for phone numbers ("digits", "international").
        currency_format: Formatting policy for currency ("symbol", "text").
        percentage_format: Formatting policy for percentages ("symbol", "word").
        preserve_currency_words: Whether to preserve original currency words if unspecified.
        preserve_existing_numbers: Whether to protect and preserve existing written numeric digits.
        preserve_phone_numbers: Whether to protect and preserve existing phone number formats.
        preserve_dates: Whether to protect and preserve existing written dates.
        preserve_times: Whether to protect and preserve existing written times.
        preserve_decimals: Whether to protect and preserve existing written decimals.
        preserve_percentages: Whether to protect and preserve existing written percentages.
        preserve_currency_numbers: Whether to protect and preserve existing written currencies.
        format_currency: Enable thousands-separator formatting for currency amounts in postprocessing.
        currency_grouping: Digit grouping strategy for currency formatting ("indian", "international").
        redact_logs: Whether to redact sensitive values (e.g. phone numbers) in debug logs.
        entity_priority: Priority order for resolving overlapping candidate spans.
    """

    normalize_numbers: bool = True
    normalize_phone_numbers: bool = True
    normalize_dates: bool = True
    normalize_times: bool = True
    normalize_currency: bool = True
    normalize_percentages: bool = True
    normalize_decimals: bool = True
    normalize_ordinals: bool = True
    normalize_otp: bool = True
    phone_format: str = "digits"
    currency_format: str = "symbol"
    percentage_format: str = "symbol"
    preserve_currency_words: bool = False
    preserve_existing_numbers: bool = True
    preserve_phone_numbers: bool = True
    preserve_dates: bool = True
    preserve_times: bool = True
    preserve_decimals: bool = True
    preserve_percentages: bool = True
    preserve_currency_numbers: bool = True
    format_currency: bool = True
    currency_grouping: str = "indian"
    redact_logs: bool = False
    entity_priority: tuple[str, ...] = field(
        default_factory=lambda: (
            "url",
            "email",
            "phone",
            "otp",
            "date",
            "time",
            "currency",
            "decimal",
            "percentage",
            "ordinal",
            "number",
        )
    )

    @classmethod
    def for_voice_conversation(
        cls,
        currency_grouping: str = "indian",
        **kwargs: Any,
    ) -> "PipelineConfig":
        """Factory preset for voice conversation transcription pipelines.

        Enables currency thousands-separator formatting with specified grouping strategy
        (defaulting to "indian" numbering system).
        """
        return cls(
            format_currency=True,
            currency_grouping=currency_grouping,
            **kwargs,
        )
