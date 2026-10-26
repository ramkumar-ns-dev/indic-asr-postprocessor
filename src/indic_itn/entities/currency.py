from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.span import Span
from indic_itn.core.tokenizer import IndicTokenizer
from indic_itn.entities.base import BaseEntityHandler
from indic_itn.languages.base import BaseLanguage


class CurrencyEntityHandler(BaseEntityHandler):
    """Handler for CURRENCY entity parsing and rendering."""

    @property
    def entity_type(self) -> str:
        """Entity type string identifier."""
        return "currency"

    def parse(
        self,
        span: Span,
        lang: BaseLanguage,
        config: PipelineConfig | None = None,
    ) -> str:
        """Parse spoken currency expression into standard notation.

        Args:
            span: Detected currency Span.
            lang: Language plugin instance.
            config: Optional PipelineConfig options.

        Returns:
            Formatted currency string (e.g. '₹500', '₹560000', '₹5.50').
        """
        text = span.original_text.strip()
        is_negative = bool(span.metadata.get("is_negative"))

        tokenizer = IndicTokenizer(lang=lang.lang_code)
        tokens = [t.text for t in tokenizer.tokenize(text)]

        if tokens and lang.is_negative_token(tokens[0]):
            is_negative = True
            tokens = tokens[1:]
        elif is_negative and tokens and lang.is_negative_token(tokens[0]):
            tokens = tokens[1:]

        curr_kw = lang.currency_keywords
        rupee_words = set(curr_kw.get("rupee_words", []))
        dollar_words = set(curr_kw.get("dollar_words", []))
        pound_words = set(curr_kw.get("pound_words", []))
        euro_words = set(curr_kw.get("euro_words", []))
        paise_words = set(curr_kw.get("paise_words", []))
        all_major_words = rupee_words | dollar_words | pound_words | euro_words

        # Determine currency symbol and names
        symbol = "₹"
        major_name = "rupees"
        minor_name = "paise"
        for t in tokens:
            tl = t.lower()
            if t in dollar_words or tl in dollar_words:
                symbol = "$"
                major_name = "dollars"
                minor_name = "cents"
                break
            elif t in pound_words or tl in pound_words:
                symbol = "£"
                major_name = "pounds"
                minor_name = "pence"
                break
            elif t in euro_words or tl in euro_words:
                symbol = "€"
                major_name = "euros"
                minor_name = "cents"
                break
            elif t in rupee_words or tl in rupee_words:
                symbol = "₹"
                major_name = "rupees"
                minor_name = "paise"

        # Find major and minor indicators
        major_idx = -1
        paise_idx = -1
        for idx, token in enumerate(tokens):
            token_lower = token.lower()
            if (
                token in all_major_words or token_lower in all_major_words
            ) and major_idx == -1:
                major_idx = idx
            elif (
                token in paise_words or token_lower in paise_words
            ) and paise_idx == -1:
                paise_idx = idx

        rupee_tokens: list[str] = []
        paise_tokens: list[str] = []
        has_major_word = major_idx != -1

        if major_idx != -1 and paise_idx != -1:
            if major_idx == 0:
                rupee_tokens = tokens[1:paise_idx]
                paise_tokens = tokens[paise_idx + 1 :]
            elif paise_idx == 0:
                paise_tokens = tokens[1:major_idx]
                rupee_tokens = tokens[major_idx + 1 :]
            elif major_idx < paise_idx:
                rupee_tokens = tokens[:major_idx]
                paise_tokens = [
                    t for t in tokens[major_idx + 1 : paise_idx] if t.lower() != "and"
                ]
            else:
                paise_tokens = [t for t in tokens[:paise_idx] if t.lower() != "and"]
                rupee_tokens = tokens[paise_idx + 1 : major_idx]
        elif major_idx != -1:
            if major_idx == 0:
                rupee_tokens = tokens[1:]
            else:
                rupee_tokens = tokens[:major_idx]
        elif paise_idx != -1:
            if paise_idx == 0:
                paise_tokens = tokens[1:]
            else:
                paise_tokens = tokens[:paise_idx]
        else:
            rupee_tokens = tokens

        rupee_val = (
            lang.parse_number_tokens(rupee_tokens)
            if (rupee_tokens and (has_major_word or not paise_tokens))
            else 0
        )
        paise_val = lang.parse_number_tokens(paise_tokens) if paise_tokens else 0

        if int(rupee_val) == rupee_val:
            rupee_val = int(rupee_val)
        if int(paise_val) == paise_val:
            paise_val = int(paise_val)

        sign = "-" if is_negative else ""
        fmt = config.currency_format if config else "symbol"
        if fmt == "text":
            if rupee_val > 0 and paise_val > 0:
                return f"{sign}{rupee_val} {major_name} {paise_val} {minor_name}"
            if rupee_val > 0:
                return f"{sign}{rupee_val} {major_name}"
            if paise_val > 0:
                return f"{sign}{paise_val} {minor_name}"
            return f"{sign}0 {major_name}"

        if rupee_val > 0 and paise_val > 0:
            return f"{sign}{symbol}{rupee_val}.{paise_val:02d}"
        if rupee_val > 0:
            return f"{sign}{symbol}{rupee_val}"
        if paise_val > 0:
            return f"{sign}{symbol}0.{paise_val:02d}"

        return f"{sign}{symbol}0"
