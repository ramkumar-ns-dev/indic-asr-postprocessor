# indic-itn Architecture

This document describes the design and components of the `indic-itn` package, which is designed to normalize spoken-form ASR (Automatic Speech Recognition) transcriptions across 8 languages (English, Hindi, Kannada, Marathi, Odia, Punjabi, Tamil, and Telugu).

## Normalization Pipeline Flow

The package processes input text sequentially through five main stages:

```mermaid
graph TD
    Input[Input Text] --> Tokenizer[Tokenizer]
    Tokenizer --> |List of Tokens| Detector[Entity Detector]
    Detector --> |List of Entities| ParserRouter{Parser Router}

    ParserRouter -->|number| NumberParser[Number Parser]
    ParserRouter -->|phone| PhoneParser[Phone Parser]
    ParserRouter -->|otp| OtpParser[OTP Parser]
    ParserRouter -->|currency| CurrencyParser[Currency Parser]
    ParserRouter -->|date| DateParser[Date Parser]
    ParserRouter -->|time| TimeParser[Time Parser]
    ParserRouter -->|percentage| PercentageParser[Percentage Parser]
    ParserRouter -->|decimal| DecimalParser[Decimal Parser]

    NumberParser --> Rewriter[Rewriter]
    PhoneParser --> Rewriter
    OtpParser --> Rewriter
    CurrencyParser --> Rewriter
    DateParser --> Rewriter
    TimeParser --> Rewriter
    PercentageParser --> Rewriter
    DecimalParser --> Rewriter

    Rewriter --> CurrencyFormatter[Currency Formatter Postprocessor]
    CurrencyFormatter --> Output[Normalized Output]
```

---

## Component Stages

### 1. Tokenizer
- **Interface**: `BaseTokenizer` ([base.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/base.py))
- **Responsibilities**: Splits the input string into a list of `Token` objects. Each `Token` preserves its text value along with its exact start (inclusive) and end (exclusive) character indexes in the source string.
- **Default**: `DummyTokenizer` (splits by whitespace).

### 2. Entity Detector
- **Interface**: `BaseEntityDetector` ([base.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/base.py))
- **Responsibilities**: Scans the list of tokens to identify segments that represent normalizeable concepts. It outputs a list of `Entity` objects, specifying their text, type (e.g., `"date"`, `"phone"`), indices, and optional metadata.
- **Default**: `DummyEntityDetector`.

### 3. Parser (Router & Individual Parsers)
- **Interface**: `BaseParser` ([parsers/base.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/base.py))
- **Responsibilities**: The main `HindiITN` orchestrator acts as a router, matching the detected `Entity` to its corresponding parser using `entity_type`.
- **Parser Submodules**:
  - **NumberParser** ([parsers/number.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/number.py)): Parses spoken cardinal/ordinal number expressions into digits.
  - **PhoneParser** ([parsers/phone.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/phone.py)): Parses and formats spoken telephone or mobile number strings.
  - **OtpParser** ([parsers/otp.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/otp.py)): Formats spaced/grouped verification codes into consecutive digits.
  - **CurrencyParser** ([parsers/currency.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/currency.py)): Normalizes currency terms (e.g., Rupees, Paise) into currency notation.
  - **DateParser** ([parsers/date.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/date.py)): Formats spoken dates into standard date formats (e.g. DD/MM/YYYY).
  - **TimeParser** ([parsers/time.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/time.py)): Formats spoken time expressions into HH:MM format.
  - **PercentageParser** ([parsers/percentage.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/percentage.py)): Formats percentage terms to `%` sign notation.
  - **DecimalParser** ([parsers/decimal.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/parsers/decimal.py)): Normalizes decimal points (spoken as "point" or Hindi equivalents) into decimal notation.

### 4. Rewriter
- **Interface**: `BaseRewriter` ([base.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/base.py))
- **Responsibilities**: Substitutes original entity segments in the source string with their parsed and normalized string replacements.
- **Default**: `SimpleRewriter` ([rewriter.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/rewriter.py)).

### 5. Currency Formatter Postprocessor
- **Interface**: `CurrencyFormatter`, `format_currency_amounts` ([postprocessing/currency_formatter.py](file:///Users/ramkumar_pacewisdom/indic-asr-postprocessor/src/indic_itn/postprocessing/currency_formatter.py))
- **Responsibilities**: Formats numeric currency amounts with thousands separators (`₹1,000`, `₹5,60,000`) using Indian or International digit grouping, enabled by default with opt-out support in `PipelineConfig`.

---

## Modularity & Extensibility

### Adding a New Parser
1. Inherit from `BaseParser` in a new module under `src/indic_itn/parsers/`.
2. Define the `entity_type` property.
3. Implement the `parse(self, entity: Entity) -> str` method.
4. Expose the new class in `src/indic_itn/parsers/__init__.py`.
5. Register it in `HindiITN`'s init method or pass it dynamically in the `parsers` constructor list.
