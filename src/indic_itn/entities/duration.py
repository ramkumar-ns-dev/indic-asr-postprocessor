from indic_itn.config.defaults import PipelineConfig
from indic_itn.core.span import Span
from indic_itn.core.tokenizer import IndicTokenizer
from indic_itn.entities.base import BaseEntityHandler
from indic_itn.languages.base import BaseLanguage


class DurationEntityHandler(BaseEntityHandler):
    """Handler for DURATION entity parsing and unit-preserving rendering."""

    @property
    def entity_type(self) -> str:
        """Entity type string identifier."""
        return "duration"

    def parse(
        self,
        span: Span,
        lang: BaseLanguage,
        config: PipelineConfig | None = None,
    ) -> str:
        """Parse spoken duration expressions into formatted duration with preserved units.

        Examples:
            'डेढ़ घंटे' -> '1:30 घंटे'
            'ढाई घंटे' -> '2:30 घंटे'
            'साढ़े पाँच घंटे' -> '5:30 घंटे'
            'डेढ़ घंटा' -> '1:30 घंटा'
            'दो घंटे' -> '2 घंटे'
            'एक घंटा' -> '1 घंटा'
            '15 मिनट' -> '15 मिनट'

        Args:
            span: Detected duration Span.
            lang: Language plugin instance.
            config: Optional PipelineConfig options.

        Returns:
            Formatted duration string preserving source unit.
        """
        text = span.original_text.strip()
        tokenizer = IndicTokenizer(lang=lang.lang_code)
        tokens = [t.text for t in tokenizer.tokenize(text)]

        dur_kw = lang.duration_keywords
        duration_units = set(dur_kw.get("duration_units", []))
        duration_units.update(
            {
                "घंटे",
                "घण्टे",
                "घंटा",
                "घण्टा",
                "घंटों",
                "घण्टों",
                "मिनट",
                "सेकंड",
                "सेकण्ड",
                "तास",
                "तासाचा",
                "तासात",
                "मिनिटे",
                "मिनिटात",
                "सेकंदात",
                "दिवस",
                "आठवडा",
                "आठवडे",
                "महिना",
                "महिने",
                "वर्ष",
                "वर्षे",
                "hours",
                "hour",
                "hr",
                "hrs",
                "minutes",
                "minute",
                "min",
                "mins",
                "seconds",
                "second",
                "sec",
                "secs",
            }
        )

        unit_tokens: list[str] = []
        num_tokens: list[str] = []

        for t in tokens:
            if t in duration_units or t.lower() in duration_units:
                unit_tokens.append(t)
            else:
                num_tokens.append(t)

        unit_str = " ".join(unit_tokens)

        if not num_tokens:
            return text

        # Check for fractional hour expressions
        is_hour_unit = any(
            u.lower()
            in {
                "घंटे",
                "घण्टे",
                "घंटा",
                "घण्टा",
                "घंटों",
                "घण्टों",
                "hours",
                "hour",
                "hr",
                "hrs",
                "గంటలు",
                "గంట",
                "மணிநேரம்",
                "மணி",
                "ಗಂಟೆಗಳು",
                "ಗಂಟೆ",
                "ଘଣ୍ଟା",
                "ଘଣ୍ଟେ",
                "ଘଣ୍ଟାର",
                "तास",
                "तासाचा",
                "तासात",
                "ਘੰਟਾ",
                "ਘੰਟੇ",
                "ਘੰਟਿਆਂ",
            }
            for u in unit_tokens
        )

        if is_hour_unit:
            first_tok = num_tokens[0]
            # Handle 'डेढ़'/'ଦେଢ଼'/'दीड', 'ढाई'/'ଅଢ଼େଇ'/'अडीच', 'साढ़े'/'सवा'/'सव्वा', 'पौने'/'पावणे'
            if first_tok in ("डेढ़", "डेढ़", "डेढ", "ଦେଢ଼", "ଦେଢ", "दीड", "ਡੇਢ", "ਡੇਢ਼"):
                formatted_num = "1:30"
            elif first_tok in ("ढाई", "ଅଢ଼େଇ", "ଅଢେଇ", "अडीच", "ਢਾਈ"):
                formatted_num = "2:30"
            elif (
                first_tok in ("सवा", "ସବା", "ସୱା", "सव्वा", "ਸਵਾ")
                and len(num_tokens) == 1
            ):
                formatted_num = "1:15"
            elif (
                first_tok in ("साढ़े", "साढ़े", "साडे", "ସାଢ଼େ", "ସାଢେ", "ਸਾਢੇ")
                and len(num_tokens) > 1
            ):
                base_val = lang.parse_number_tokens(num_tokens[1:])
                formatted_num = f"{base_val}:30"
            elif (
                first_tok in ("सवा", "ସବା", "ସୱା", "सव्वा", "ਸਵਾ")
                and len(num_tokens) > 1
            ):
                base_val = lang.parse_number_tokens(num_tokens[1:])
                formatted_num = f"{base_val}:15"
            elif (
                first_tok in ("पौने", "पवणे", "पावणे", "ପୌଣେ", "ਪੌਣੇ")
                and len(num_tokens) > 1
            ):
                base_val = lang.parse_number_tokens(num_tokens[1:])
                h_val = base_val - 1 if base_val > 1 else 12
                formatted_num = f"{h_val}:45"
            else:
                val = lang.parse_number_tokens(num_tokens)
                if isinstance(val, float):
                    h = int(val)
                    m = round((val - h) * 60)
                    formatted_num = f"{h}:{m:02d}"
                else:
                    formatted_num = str(val)
        else:
            val = lang.parse_number_tokens(num_tokens)
            formatted_num = str(val)

        if unit_str:
            return f"{formatted_num} {unit_str}"
        return formatted_num
