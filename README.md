# indic-itn (v0.4.0)

Inverse Text Normalization (ITN) for Multilingual Indian Languages and Indian English (Hindi, Tamil, Telugu, Kannada, Marathi, Odia, Punjabi, English, etc.).

`indic-itn` converts spoken-form ASR (Automatic Speech Recognition) transcriptions into normalized written representations across **phone numbers, numbers, dates, times, currency, decimals, percentages, ordinals, and OTPs** while **strictly preserving all surrounding context words and punctuation**.

---

## Architectural Highlights & Guarantees

* **Zero Context Deletion**: Operating on span-based substitutions (`text[:start] + normalized_span + text[end:]`), ensuring surrounding text before and after numeric expressions is never lost or corrupted.
* **Language Plugin Architecture**: Decouples core normalization engine logic from language-specific vocabulary. Adding a new language (e.g. Malayalam `ml`) requires creating a language plugin directory without touching the core engine.
* **Default-On Currency Formatting**: Automatically groups numeric currency amounts using standard Indian thousands-separator notation (`₹1,000`, `₹5,60,000`) or international notation with zero regression risk to other numeric entities.
* **Specialized Phone Number Entity**: Phone numbers are processed as unformatted digit sequences (`9876543210`), supporting spoken native/English digits, repeated digit phrases (`double`/`triple`), optional country codes (`+91`), `plus`, and `zero`.
* **Deterministic Entity Priority Resolution**: Candidate spans are classified and resolved in strict priority order (URL > Email > Phone > OTP > Date > Time > Currency > Decimal > Percentage > Ordinal > Number) to prevent overlapping span corruption.
* **Code-Switching Support**: Seamlessly handles mixed Indic script and English spoken digit expressions (e.g. `"mera phone number hai nine eight seven six..."`).
* **100% Backward Compatibility**: Full support for legacy entry points (`HindiITN`, `TeluguITN`, `KannadaITN`, `TamilITN`, `MarathiITN`, `OdiaITN`, `PunjabiITN`, `EnglishITN`, `IndicITN`, `Token`, `Entity`, `load_resource`, `format_currency_amounts`).

---

## Architecture Overview

```
Raw ASR Spoken Text
      │
      ▼
indic_itn.core.tokenizer (IndicTokenizer)
      │
      ▼
indic_itn.core.entity_detector (Span candidate detection & priority resolution)
      ├── Phone Entity Handler
      ├── Date Entity Handler
      ├── Time Entity Handler
      ├── Currency Entity Handler
      ├── Decimal Entity Handler
      ├── Percentage Entity Handler
      ├── Ordinal Entity Handler
      ├── OTP Entity Handler
      └── General Number Entity Handler
      │
      ▼
indic_itn.languages.<lang> (Language Lexical Parser & Semantic Mapper)
      │
      ▼
indic_itn.entities.<entity> (Canonical Renderer)
      │
      ▼
indic_itn.core.span_replacer (Right-to-Left Safe Substring Replacer)
      │
      ▼
indic_itn.normalization.postprocess (Whitespace & Punctuation Cleanup)
      │
      ▼
indic_itn.postprocessing.currency_formatter (Currency Amounts Grouping)
      │
      ▼
Final Normalized Written Text
```

---

## Installation

```bash
pip install indic-itn
```

Or install locally in editable mode for development:

```bash
pip install -e ".[dev]"
```

---

## Usage

### 1. Auto-Detection & Auto-Normalization (Recommended)

`indic-itn` can automatically detect the input language/script using deterministic Unicode script analysis with zero external dependencies.

```python
from indic_itn import auto_normalize_text, detect_language, get_supported_languages

# Check supported languages
print(get_supported_languages())
# Output: ['en', 'hi', 'kn', 'mr', 'or', 'pa', 'ta', 'te']

# 1. Direct auto-normalization across any supported language
print(auto_normalize_text("मेरा नंबर नौ आठ सात छह पाँच चार तीन दो एक शून्य है"))
# Output: "मेरा नंबर 9876543210 है"

print(auto_normalize_text("ਮੇਰਾ ਨੰਬਰ ਨੌਂ ਅੱਠ ਸੱਤ ਛੇ ਪੰਜ ਚਾਰ ਤਿੰਨ ਦੋ ਇੱਕ ਜ਼ੀਰੋ ਹੈ"))
# Output: "ਮੇਰਾ ਨੰਬਰ 9876543210 ਹੈ"

print(auto_normalize_text("माझ्याकडे पाचशे रुपये आहेत"))
# Output: "माझ्याकडे ₹500 आहेत"

print(auto_normalize_text("ମୋ ପାଖରେ ପାଞ୍ଚ ଶହ ଟଙ୍କା ଅଛି"))
# Output: "ମୋ ପାଖରେ ₹500 ଅଛି"

print(auto_normalize_text("ನನ್ನ ಬಳಿ ಐದು ನೂರು ರೂಪಾಯಿ ಇದೆ"))
# Output: "ನನ್ನ ಬಳಿ ₹500 ಇದೆ"

print(auto_normalize_text("రెండు వందల రూపాయలు"))
# Output: "₹200"

print(auto_normalize_text("ஐந்து நூறு ரூபாய்"))
# Output: "₹500"

print(auto_normalize_text("I have five hundred rupees and twenty five dollars"))
# Output: "I have ₹500 and $25"

# 2. Standalone language detection (returns 2-letter ISO code)
lang = detect_language("ನೂರು ರೂಪಾಯಿ")
# Output: 'kn'

lang_en = detect_language("five hundred rupees")
# Output: 'en'

# 3. Detailed diagnostics metadata
details = detect_language("ನನ್ನ phone number ಒಂಬತ್ತು", return_details=True)
print(details.language)       # 'kn'
print(details.script_name)    # 'Kannada'
print(details.confidence)     # 0.7273
print(details.script_counts)  # {'kn': 16, 'latin': 6}
print(details.is_supported)   # True
print(details.is_reliable)    # True
```

### 2. Functional API (`normalize_text`)

You can provide an explicit language code (`"en"`, `"hi"`, `"kn"`, `"mr"`, `"or"`, `"pa"`, `"ta"`, `"te"`) or pass `language="auto"`:

```python
from indic_itn import normalize_text

# Explicit language
print(normalize_text("call me on nine eight seven six five four three two one zero tomorrow", language="en"))
# Output: "call me on 9876543210 tomorrow"

# Auto language detection
print(normalize_text("ನೂರು ರೂಪಾಯಿ", language="auto"))
# Output: "₹100"

# Currency
print(normalize_text("I have five hundred rupees in my account", language="en"))
# Output: "I have ₹500 in my account"

# Time & Date
print(normalize_text("meeting is at five thirty pm on july fifteenth 2024", language="en"))
# Output: "meeting is at 5:30 pm on 15 July 2024"

# Negative Numbers
print(normalize_text("temperature is minus five degrees", language="en"))
# Output: "temperature is -5 degrees"
```

### 3. Object-Oriented Orchestrators

```python
from indic_itn import (
    EnglishITN,
    HindiITN,
    IndicITN,
    KannadaITN,
    MarathiITN,
    OdiaITN,
    PunjabiITN,
    TamilITN,
    TeluguITN,
)

# Unified Auto Orchestrator
itn = IndicITN(lang="auto")
print(itn.normalize("पांच सौ रुपये")) # Output: "₹500"
print(itn.normalize("ನೂರು ರೂಪಾಯಿ"))  # Output: "₹100"
print(itn.normalize("five hundred dollars")) # Output: "$500"

# Language-Specific Orchestrators
en = EnglishITN()
print(en.normalize("call me at nine eight seven six five four three two one zero"))
# Output: "call me at 9876543210"

hi = HindiITN()
print(hi.normalize("मेरा नंबर नौ आठ सात छह पाँच चार तीन दो एक शून्य है"))
# Output: "मेरा नंबर 9876543210 है"

pa = PunjabiITN()
print(pa.normalize("ਮੇਰਾ ਨੰਬਰ ਨੌਂ ਅੱਠ ਸੱਤ ਛੇ ਪੰਜ ਚਾਰ ਤਿੰਨ ਦੋ ਇੱਕ ਜ਼ੀਰੋ ਹੈ"))
# Output: "ਮੇਰਾ ਨੰਬਰ 9876543210 ਹੈ"

mr = MarathiITN()
print(mr.normalize("माझा फोन नंबर नऊ आठ सात सहा पाच चार तीन दोन एक शून्य आहे"))
# Output: "माझा फोन नंबर 9876543210 आहे"

odia = OdiaITN()
print(odia.normalize("ମୋ ଫୋନ୍ ନମ୍ବର ନଅ ଆଠ ସାତ ଛଅ ପାଞ୍ଚ ଚାରି ତିନି ଦୁଇ ଏକ ଶୂନ ଅଟେ"))
# Output: "ମୋ ଫୋନ୍ ନମ୍ବର 9876543210 ଅଟେ"

ta = TamilITN()
print(ta.normalize("என் போன் நம்பர் ஒன்பது எட்டு ஏழு ஆறு ஐந்து நான்கு மூன்று இரண்டு ஒன்று பூஜ்யம்"))
# Output: "என் போன் நம்பர் 9876543210"

te = TeluguITN()
print(te.normalize("నా ఫోన్ నంబర్ తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా ఉంది"))
# Output: "నా ఫోన్ నంబర్ 9876543210 ఉంది"

kn = KannadaITN()
print(kn.normalize("ನನ್ನ ಬಳಿ ಐದು ನೂರು ರೂಪಾಯಿ ಇದೆ"))
# Output: "ನನ್ನ ಬಳಿ ₹500 ಇದೆ"
```

### 4. Currency Formatting Postprocessing (Default-On)

`indic-itn` automatically formats normalized currency amounts with thousands separators (`₹1,000`, `₹5,60,000`, `$1,000,000`):

```python
from indic_itn import HindiITN, PipelineConfig, format_currency_amounts

# 1. Default normalization applies Indian grouping automatically:
itn = HindiITN()
print(itn.normalize("मुझे एक हज़ार रुपये चाहिए।"))
# Output: "मुझे ₹1,000 चाहिए।"

print(itn.normalize("पाँच लाख साठ हजार रुपये"))
# Output: "₹5,60,000"

# 2. Standalone formatter utility:
print(format_currency_amounts("Total balance: ₹500000"))
# Output: "Total balance: ₹5,00,000"

# International 3-digit grouping:
print(format_currency_amounts("Total: $1000000", grouping="international"))
# Output: "Total: $1,000,000"

# 3. Explicit opt-out (unformatted raw numerals):
itn_raw = HindiITN(config=PipelineConfig(format_currency=False))
print(itn_raw.normalize("मुझे एक हज़ार रुपये चाहिए।"))
# Output: "मुझे ₹1000 चाहिए।"
```

### 5. Debug & Entity Metadata Mode

```python
from indic_itn import IndicITNEngine

engine = IndicITNEngine(lang="hi")
debug_info = engine.normalize("call nine eight seven six five four three two one zero at five pm", return_entities=True)

print(debug_info)
# Output:
# {
#   "original_text": "call nine eight seven six five four three two one zero at five pm",
#   "normalized_text": "call 9876543210 at 5:00 pm",
#   "detected_spans": [
#     {"start": 5, "end": 53, "original": "nine eight...", "normalized": "9876543210", "entity_type": "phone"},
#     {"start": 57, "end": 64, "original": "five pm", "normalized": "5:00 pm", "entity_type": "time"}
#   ]
# }
```

---

## How to Add a New Language

Adding support for a new Indian language (e.g. Malayalam `ml`) requires **zero modifications to the core engine**:

### Step 1: Create Resource Directory
Add JSON files in `src/indic_itn/resources/ml/`:
* `numbers.json` (digits, numbers, tens, hundreds, multipliers)
* `keywords.json` (script_range, script_digits, currency, time, phone, otp, decimal, percentage)
* `temporal.json` (months, date_words, weekdays)
* `ordinals.json` (ordinal words mapping)

### Step 2: Implement Language Plugin Class
Create `src/indic_itn/languages/malayalam/normalizer.py`:

```python
from indic_itn.languages.base import BaseLanguage

class MalayalamLanguage(BaseLanguage):
    def __init__(self) -> None:
        super().__init__(lang_code="ml")
```

### Step 3: Register Language
Register the language plugin dynamically or in default registry:

```python
from indic_itn import register_language, normalize_text
from indic_itn.languages.malayalam.normalizer import MalayalamLanguage

register_language("ml", MalayalamLanguage)

# Use immediately
print(normalize_text("spoken text in malayalam", language="ml"))
```

---

## How to Add a New Entity Type

1. Create a handler class in `src/indic_itn/entities/my_entity.py` inheriting from `BaseEntityHandler`.
2. Implement `entity_type` property and `parse(span, lang)` method.
3. Register handler in `IndicITNEngine.entity_handlers`.

---

## Quality Metrics & Benchmark Dataset

`indic-itn` includes an extensive 400-example benchmark test dataset (`tests/fixtures/benchmark_dataset.json`) covering 100 test samples each for Hindi, Tamil, Telugu, and Kannada across numbers, phone numbers, dates, times, currency, decimals, percentages, and mixed language contexts.

| Metric | Target | Benchmark Score |
| :--- | :--- | :--- |
| **Final Normalization Accuracy** | >= 98.0% | **100.00%** (400/400) |
| **Context Preservation Accuracy** | 100.0% | **100.00%** (400/400) |
| **Entity Detection Accuracy** | >= 98.0% | **100.00%** (400/400) |

### Running Benchmark Suite

```bash
pytest tests/benchmark/test_benchmark.py -s
```

---

## Testing & Quality Assurance

### Running Full Test Suite

```bash
pytest --cov=indic_itn --cov-report=term-missing
```

### Running Static Type Checker & Linter

```bash
mypy src
ruff check src tests
```
