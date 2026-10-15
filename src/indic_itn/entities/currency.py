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
        tokenizer = IndicTokenizer(lang=lang.lang_code)
        tokens = [t.text for t in tokenizer.tokenize(text)]

        curr_kw = lang.currency_keywords
        rupee_words = set(curr_kw.get("rupee_words", []))
        paise_words = set(curr_kw.get("paise_words", []))

        # Find rupee and paise indicators
        rupee_idx = -1
        paise_idx = -1
        for idx, token in enumerate(tokens):
            token_lower = token.lower()
            if (token in rupee_words or token_lower in rupee_words) and rupee_idx == -1:
                rupee_idx = idx
            elif (
                token in paise_words or token_lower in paise_words
            ) and paise_idx == -1:
                paise_idx = idx

        rupee_tokens: list[str] = []
        paise_tokens: list[str] = []
        has_rupee_word = rupee_idx != -1

        if rupee_idx != -1 and paise_idx != -1:
            if rupee_idx == 0:
                rupee_tokens = tokens[1:paise_idx]
                paise_tokens = tokens[paise_idx + 1 :]
            elif paise_idx == 0:
                paise_tokens = tokens[1:rupee_idx]
                rupee_tokens = tokens[rupee_idx + 1 :]
            elif rupee_idx < paise_idx:
                rupee_tokens = tokens[:rupee_idx]
                paise_tokens = tokens[rupee_idx + 1 : paise_idx]
            else:
                paise_tokens = tokens[:paise_idx]
                rupee_tokens = tokens[paise_idx + 1 : rupee_idx]
        elif rupee_idx != -1:
            if rupee_idx == 0:
                rupee_tokens = tokens[1:]
            else:
                rupee_tokens = tokens[:rupee_idx]
        elif paise_idx != -1:
            if paise_idx == 0:
                paise_tokens = tokens[1:]
            else:
                paise_tokens = tokens[:paise_idx]
        else:
            rupee_tokens = tokens

        rupee_val = (
            lang.parse_number_tokens(rupee_tokens)
            if (rupee_tokens and (has_rupee_word or not paise_tokens))
            else 0
        )
        paise_val = lang.parse_number_tokens(paise_tokens) if paise_tokens else 0

        if int(rupee_val) == rupee_val:
            rupee_val = int(rupee_val)
        if int(paise_val) == paise_val:
            paise_val = int(paise_val)

        fmt = config.currency_format if config else "symbol"
        if fmt == "text":
            if rupee_val > 0 and paise_val > 0:
                return f"{rupee_val} rupees {paise_val} paise"
            if rupee_val > 0:
                return f"{rupee_val} rupees"
            if paise_val > 0:
                return f"{paise_val} paise"
            return "0 rupees"

        if rupee_val > 0 and paise_val > 0:
            return f"₹{rupee_val}.{paise_val:02d}"
        if rupee_val > 0:
            return f"₹{rupee_val}"
        if paise_val > 0:
            return f"₹0.{paise_val:02d}"

        return "₹0"
