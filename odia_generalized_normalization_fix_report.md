# Odia ITN Generalized Normalization Fix Report

## 1. Executive Summary

This report documents the architectural root-cause investigation, design, implementation, and rigorous differential validation for resolving generalized Inverse Text Normalization (ITN) failures in Odia (`or`) within the `indic-asr-postprocessor` / `indic-itn` repository.

### Problem
Despite prior stages of hardening, Odia spoken number expressions in ordinary natural-language sentences frequently remained unnormalized (e.g., `ମୋ ପାଖରେ ପାଞ୍ଚଟି ବହି ଅଛି` remained `ମୋ ପାଖରେ ପାଞ୍ଚଟି ବହି ଅଛି`, `ସେଠାରେ ଦୁଇ ଶହ ପଚାଶଟି ଗାଡି ଅଛି` was broken into `ସେଠାରେ 200 ପଚାଶଟି ଗାଡି ଅଛି`, and `ଦୁଇଜଣଙ୍କୁ ଡାକ` remained `ଦୁଇଜଣଙ୍କୁ ଡାକ`). Furthermore, ordinary quantities with `ଟା` were vulnerable to being hijacked into clock times (e.g., `ପାଞ୍ଚ ଟା ଫଳ` -> `5:00 ଫଳ`), native Odia digits (`୦–୯`) attached to classifiers remained unconverted, and cross-script English tens ending in `-ty` collided with Odia classifier `ଟି`.

### Resolution
A modular, generalized Odia number-expression recognition layer was built entirely within the permitted Odia boundaries (`src/indic_itn/languages/odia/normalizer.py`, `src/indic_itn/resources/or/`, and `src/indic_itn/resources/cross_script_english/or/`) with strict adherence to **Odia-only source code isolation**:
1. **Classifier Recognition & Composition Engine:** `_normalize_attached_classifiers` and `_resolve_stem` dynamically resolve native number stems (including single numbers, stem variants `ତିନୋ`, `ଚାରୋ`, `ପାଞ୍ଚୋ`, `ଛ`, `ନ`, and compound multi-word sequences like `ଦୁଇ ଶହ ପଚାଶଟି`) and convert them to ASCII digits while retaining the classifier (`ଟି`, `ଟା`, `ଟିଏ`, `ଜଣ`, `ଜଣେ`, `ଖଣ୍ଡ`, `ଯୋଡ଼ା`, `ଗୋଟି`) and any oblique case inflections (`ଙ୍କୁ`, `ଙ୍କର`, `ଙ୍କ`, `ଙ୍କଠାରୁ`, `ରେ`, `ରୁ`, `ର`, `ଠାରୁ`).
2. **Contextual Time Disambiguation:** Disambiguated `ଟା` between clock time and quantity. Clock time (`H:MM`) is triggered only in the presence of verified contextual time markers (periods `ସକାଳ`, `ଦିନ`, `ଅପରାହ୍ନ`, `ସନ୍ଧ୍ୟା`, `ରାତି`; verbs `ବାଜି`, `ବାଜିକି`, `ବାଜିଲା`, `ବାଜିଛି`, `ବାଜିବାକୁ`; temporal adverbs `ବେଳେ`, `ବେଳକୁ`, `ପର୍ଯ୍ୟନ୍ତ`, `ଯାଏଁ`, `ଠାରୁ`; bound locatives `ଟାରେ`; and time ranges `ଟାରୁ ... ଟା`). Without time context, `ଟା` is strictly treated as a count/quantity classifier (`ପାଞ୍ଚଟା ବହି` -> `5ଟା ବହି`, `ପାଞ୍ଚ ଟା ଫଳ` -> `5 ଟା ଫଳ`).
3. **Cross-Script English Conflict Resolution:** Removed ambiguous phonetic alias `"ଏଟି"` from `EIGHTY` in `cross_script_english/or/numbers.json` (which caused `ଏକଟି` to normalize to `80`) and added full-number awareness to prevent English tens ending in `-ty` (`ଟ୍ୱେଣ୍ଟି`, `ଥର୍ଟି`, `ଫୋର୍ଟି`, `ଫିଫ୍ଟି`, `ସିକ୍ସଟି`, `ସେଭେଣ୍ଟି`, `ଏଇଟି`, `ନାଇଣ୍ଟି`) from having their suffix stripped as Odia classifier `ଟି`.
4. **ASCII Digit Policy Enforcement:** Standardized all numeric outputs to ASCII digits `0–9` in `postprocess`, preserving leading zeros for codes, OTPs, and identifiers (`ଓଟିପି ୦୧୨୩` -> `ଓଟିପି 0123`).
5. **Natural Language Protection:** Guaranteed 100% preservation of Odia prose, greetings, idioms, proper nouns, and homophones (`ପାର୍ଟି`, `ଛୁଟି`, `ରୁଟି`, `ମାଟି`, `କଟା`, `ଛୋଟା`, `ମୋଟା`, `ଘଣ୍ଟା`, `ଅଜଣା`, `ଝାଡ଼ଖଣ୍ଡ`, `ଉତ୍ତରାଖଣ୍ଡ`) because stems must strictly resolve to verified numbers.
6. **Public API Consistency:** Verified complete parity across all 5 entry points (`normalize_text`, `IndicITN(lang="or").normalize`, `auto_normalize_text`, `IndicITN().auto_normalize`, and `OdiaITN().normalize`).

### Test Results
- **Full Test Suite:** **3,419 passed** in 99.59s (100% green, 0 failures, 0 regressions across all languages).
- **Baseline:** 3,078 tests passed.
- **New Tests:** **341 comprehensive Odia tests** added in `tests/test_odia_generalized_normalization.py` covering all 23 linguistic categories.

---

## 2. Root-Cause Analysis

A complete runtime trace from raw Odia transcript to normalized output identified four fundamental points of failure:

### A. Missing Recognition for Attached Odia Classifiers and Stem Variants
- **Location:** `src/indic_itn/languages/odia/normalizer.py` (runtime tokenizer & entity detector)
- **Mechanism:** In Odia, counting expressions attach classifiers directly to numerals:
  - `ପାଞ୍ଚଟି` (5 items), `ତିନୋଟି` (3 items), `ଦୁଇଜଣ` (2 persons), `ଦଶଟା` (10 items), `ଦୁଇଖଣ୍ଡ` (2 pieces), `ପାଞ୍ଚଗୋଟି` (5 items).
  - Oblique case suffixes attach to classifiers: `ଦୁଇଜଣଙ୍କୁ` (to 2 people), `ତିନିଜଣଙ୍କର` (of 3 people), `ପାଞ୍ଚଟିରେ` (in 5 items).
  - Stem variants: `ତିନି` becomes `ତିନୋ` before `ଟି`/`ଟା`; `ଚାରି` becomes `ଚାରୋ`; `ପାଞ୍ଚ` becomes `ପାଞ୍ଚୋ`; `ଛଅ` becomes `ଛ`; `ନଅ` becomes `ନ`.
- **Failure Point:** The shared whitespace tokenizer treats attached forms as single monolithic tokens (`ପାଞ୍ଚଟି`, `ତିନୋଟି`, `ଦୁଇଜଣ`). Since `ପାଞ୍ଚଟି` was absent from `_numbers_map` and stem aliases were unrecognized, the entity detector found 0 entities. Consequently, natural spoken sentences containing classifiers remained entirely unnormalized.

### B. Broken Compound Number Composition before Attached Classifiers
- **Location:** `src/indic_itn/core/entity_detector.py` and `normalizer.py`
- **Mechanism:** For compound numbers with attached classifiers (e.g. `ଦୁଇ ଶହ ପଚାଶଟି ଗାଡି`), the tokenizer emitted `["ଦୁଇ", " ", "ଶହ", " ", "ପଚାଶଟି"]`.
- **Failure Point:** The shared detector composed `ଦୁଇ ଶହ` into `200`, but halted at `ପଚାଶଟି` because it was not in `_numbers_map`. The output became corrupted: `200 ପଚାଶଟି ଗାଡି`.

### C. False Time Hijacking of Ordinary Quantities by Shared Time Detector
- **Location:** `src/indic_itn/resources/or/keywords.json:5`
- **Mechanism:** `"ଟା"` was listed under `"hour_connectors"`. The shared entity detector matched any sequence of `[NumSequence] [hour_connector]` as a clock time.
- **Failure Point:** Count/quantity phrases with separated `ଟା` (e.g. `ପାଞ୍ଚ ଟା ଫଳ` = 5 fruits, `ଦଶ ଟା ଗାଡି` = 10 vehicles) were prematurely hijacked into `5:00 ଫଳ` and `10:00 ଗାଡି`.

### D. Cross-Script Phonetic Collision and English Tens Collision
- **Location:** `src/indic_itn/resources/cross_script_english/or/numbers.json:96` and suffix stripping logic
- **Mechanism 1:** `numbers.json` mapped `"EIGHTY": ["ଏଇଟି", "ଏଟି"]`. When normalizing Odia `ଏକଟି` (one item), fuzzy phonetic matching collided with `"ଏଟି"`, converting `ଏକଟି` into `80`.
- **Mechanism 2:** English tens ending in `-ty` (`twenty`, `thirty`, `forty`, `fifty`, `sixty`, `seventy`, `eighty`, `ninety`) are transcribed in Odia as `ଟ୍ୱେଣ୍ଟି`, `ଥର୍ଟି`, `ଫୋର୍ଟି`, `ଫିଫ୍ଟି`, `ସିକ୍ସଟି`, `ସେଭେଣ୍ଟି`, `ଏଇଟି`, `ନାଇଣ୍ଟି`. All end in `ଟି`. Naive classifier stripping matched `stem + ଟି`:
  - `ଫୋର୍ଟି`: stem `ଫୋର୍` (four = 4) + `ଟି` -> parsed as `4ଟି`!
  - `ନାଇନଟିନ ଫୋର୍ଟି ସେଭେନ` (1947) became `23ଟି 7`!

---

## 3. Architecture of the New Odia Recognition Layer

To satisfy the non-negotiable requirement of **strict Odia-only source code isolation**, the entire recognition and composition engine was built within `OdiaLanguage` in `src/indic_itn/languages/odia/normalizer.py` and Odia resource files.

```mermaid
flowchart TD
    Raw[Raw Odia Input Transcript] --> Pre[Odia Preprocessing]

    subgraph Preprocessing [OdiaLanguage.preprocess]
        P0[Protect Idioms & Copular Indefinite Articles]
        P1[Expand Colloquial Contractions: ଛ' -> ଛଅ, ନ' -> ନଅ]
        P2[Hyphenate Spaced Reduplications: ଦୁଇ ଦୁଇ ଜଣ -> ଦୁଇ-ଦୁଇ ଜଣ]
        P3[Contextual Time Recognition: Periods, Verbs, bele, tare, Ranges]
        P4[Numeric Ranges & OTP Commas Cleaning]
        P5[Odia Attached Classifier Recognition & Composition]
        P0 --> P1 --> P2 --> P3 --> P4 --> P5
    end

    Pre --> Tok[Tokenization & Shared Pipeline]

    subgraph CorePipeline [Indic ITN Core Execution]
        C1[Base Tokenizer] --> C2[Entity Detection]
        C2 --> C3[Parsers: Currency, Date, Time, Number]
        C3 --> C4[Rewriter Spans Replacement]
    end

    Tok --> CorePipeline
    CorePipeline --> Post[Odia Postprocessing]

    subgraph Postprocessing [OdiaLanguage.postprocess]
        PO1[Re-attach Grammatical Suffixes: ରେ, ର, କୁ]
        PO2[Restore Protected Idioms & Sentinels]
        PO3[Canonical Unit Standardization: km, kg, g, L, m, cm, mm]
        PO4[Enforce ASCII Digit Policy: Convert ୦-୯ to 0-9]
        PO1 --> PO2 --> PO3 --> PO4
    end

    Post --> Final[Normalized ASCII Text Output]
```

---

## 4. Attached Classifier Handling Mechanism

### Suffixes and Stems
Odia classifiers and oblique inflections are defined hierarchically by descending length in `ODIA_CLASSIFIER_SUFFIXES`:
- **Classifiers:** `ଟି`, `ଟା`, `ଟିଏ`, `ଜଣ`, `ଜଣେ`, `ଖଣ୍ଡ`, `ଯୋଡ଼ା`, `ଯୋଡା`, `ଗୋଟି`, `ଟିକ`, `ଟାକ`.
- **Oblique endings for animates (`ଜଣ`):** `ଙ୍କଠାରୁ`, `ଙ୍କର`, `ଙ୍କୁ`, `ଙ୍କ`, `ରେ`.
- **Oblique endings for inanimates:** `ଠାରୁ`, `ରେ`, `ରୁ`, `ର`.

### Stem Resolution (`_resolve_stem`)
A stem is accepted as numeric **only if**:
1. It consists of ASCII or Odia script digits (`clean.isdigit()`).
2. It matches an Odia stem alias in `ODIA_STEM_ALIASES`:
   - `ତିନୋ` (3), `ତିନି` (3)
   - `ଚାରୋ` (4), `ଚାରି` (4)
   - `ପାଞ୍ଚୋ` (5), `ପାଞ୍ଚ` (5)
   - `ଛ` (6), `ଛଅ` (6)
   - `ନ` (9), `ନଅ` (9)
   - `ଗୋଟେ` (1), `ଗୋଟାଏ` (1), `ଗୋଟିଏ` (1), `ଜଣେ` (1)
3. It resolves in `self._numbers_map`, `self._digits_map`, or `self._multipliers_map`.
4. It resolves via `self.cross_script_resolver`.

### Full-Word Cross-Script Protection
Before attempting suffix stripping, tokens that represent full numbers (e.g. `କୋଟି`, `କୋଟିଏ`, or English cross-script words `ଫୋର୍ଟି`, `ଟ୍ୱେଣ୍ଟି`, `ଫିଫ୍ଟି`, `ସିକ୍ସଟି`, `ସେଭେଣ୍ଟି`, `ଏଇଟି`, `ନାଇଣ୍ଟି`) are identified via `self.cross_script_resolver.resolve(tok)` and protected from false splitting.

### Compound Composition Algorithm (`_normalize_attached_classifiers`)
When an attached classifier token is encountered:
1. If preceded by a sequence of number words in the current phrase (e.g. `["ଦୁଇ", "ଶହ"]` before `ପଚାଶଟି`):
   - The preceding numbers and the stem are combined: `["ଦୁଇ", "ଶହ", "ପଚାଶ"]`.
   - `parse_number_tokens` composes them: `250`.
   - The token range in the output buffer is rewound to replace the entire compound sequence with `f"{composed_val}{classifier}"` -> `250ଟି`.
2. If isolated (e.g. `ପାଞ୍ଚଟି`):
   - Output becomes `f"{val}{classifier}"` -> `5ଟି`.

---

## 5. Contextual Time Normalization Architecture

Clock times must be disambiguated from ordinary quantities. The marker `ଟା` is treated as a clock time **only** under verified contextual conditions:

| Context Type | Pattern / Indicators | Example Input | Normalized Output |
|---|---|---|---|
| **Period Indicator** | `(ସକାଳ\|ସନ୍ଧ୍ୟା\|ରାତି\|ଅପରାହ୍ନ\|ଦିନ) [hour]ଟା` | `ସକାଳ ଆଠଟା` | `ସକାଳ 8:00` |
| **Clock Verbs** | `[hour]ଟା (ବାଜି\|ବାଜିକି\|ବାଜିଲା\|ବାଜିଛି\|ବାଜିବାକୁ)` | `ପାଞ୍ଚଟା ବାଜିଛି` | `5:00` |
| **Spoken Minutes** | `[hour]ଟା [minute] (ମିନିଟ)?` | `ପାଞ୍ଚଟା ତିରିଶ` | `5:30` |
| **Temporal Adverb** | `[hour]ଟା (ବେଳେ\|ବେଳକୁ)` | `ସେ ଦଶଟା ବେଳେ ଆସିବେ` | `ସେ 10:00 ବେଳେ ଆସିବେ` |
| **Temporal Limit** | `[hour]ଟା (ପର୍ଯ୍ୟନ୍ତ\|ଯାଏଁ\|ଯାଏ)` | `ପାଞ୍ଚଟା ପର୍ଯ୍ୟନ୍ତ ଅପେକ୍ଷା କର` | `5:00 ପର୍ଯ୍ୟନ୍ତ ଅପେକ୍ଷା କର` |
| **Bound Locative** | `[hour]ଟାରେ` | `ସକାଳ ଆଠଟାରେ ବୈଠକ ଅଛି` | `ସକାଳ 8:00ରେ ବୈଠକ ଅଛି` |
| **Time Ranges** | `[h1]ଟାରୁ [h2]ଟା (ପର୍ଯ୍ୟନ୍ତ)?` | `ସେ ତିନିଟାରୁ ପାଞ୍ଚଟା ପର୍ଯ୍ୟନ୍ତ` | `ସେ 3:00 ରୁ 5:00 ପର୍ଯ୍ୟନ୍ତ` |
| **Period Range** | `ସକାଳ [h1]ଟାରୁ ସନ୍ଧ୍ୟା [h2]ଟା` | `ସକାଳ ୧୦ଟାରୁ ସନ୍ଧ୍ୟା ୬ଟା ପର୍ଯ୍ୟନ୍ତ` | `ସକାଳ 10:00 ରୁ ସନ୍ଧ୍ୟା 6:00 ପର୍ଯ୍ୟନ୍ତ` |
| **Fractional Bases**| `(ଦେଢ଼\|ଅଢ଼େଇ\|ସାଢ଼େ X\|ସବା X\|ପୌଣେ X)ଟା` | `ଦେଢ଼ଟା`, `ସାଢ଼େ ପାଞ୍ଚଟା` | `1:30`, `5:30` |
| **Quantity (No Time)**| `[num]ଟା + noun / standalone` | `ପାଞ୍ଚଟା ବହି`, `ପାଞ୍ଚ ଟା ଫଳ` | `5ଟା ବହି`, `5 ଟା ଫଳ` |

Surrounding sentence text and period markers (`ସକାଳ`, `ସନ୍ଧ୍ୟା`, `ରାତି`) are strictly retained without appending redundant English `AM`/`PM`.

---

## 6. Natural Language and Prose Preservation

To ensure ordinary natural language sentences are never damaged:
1. **Stem Validation Protection:** Non-number words that end with classifier-like characters (`ପାର୍ଟି`, `ଛୁଟି`, `ରୁଟି`, `ମାଟି`, `ଘାଟି`, `କମିଟି`, `ସିକ୍ୟୁରିଟି`, `କଟା`, `ଛୋଟା`, `ମୋଟା`, `ଘଣ୍ଟା`, `ଅଜଣା`, `ଝାଡ଼ଖଣ୍ଡ`, `ଉତ୍ତରାଖଣ୍ଡ`) are completely unaffected because their stems (`ପାର୍`, `ଛୁ`, `ରୁ`, `ମା`, `କ`, `ଛୋ`, `ମୋ`, `ଘଣ୍`, `ଝାଡ଼`, `ଉତ୍ତରା`) fail `_resolve_stem`.
2. **Clock Verb Stem Protection:** The clock verb rule checks `_parse_odia_hour(stem)` before detaching `ଟା`, preventing `ଘଣ୍ଟା ବାଜିଲା` from turning into `ଘଣ୍ ବାଜିଲା`.
3. **Indefinite Article Protection:** `ମୁଁ ଜଣେ ଡାକ୍ତର ଅଟେ` and `ସେ ଜଣେ ଶିକ୍ଷକ ଅଟନ୍ତି` are protected from numeral replacement via `ODIA_INDEF_PREPROCESS_PAT` and `ODIA_INDEF_POSTPROCESS_PAT`.
4. **Conversational Prose:** Greetings (`ନମସ୍କାର, ଆପଣ କେମିତି ଅଛନ୍ତି?`), gratitude (`ଧନ୍ୟବାଦ`), questions (`ଆପଣ କେଉଁଠାକୁ ଯାଉଛନ୍ତି?`), and statements (`ମୁଁ ବ୍ୟାଙ୍କ ଗଲି`) pass through completely untouched.

---

## 7. Distributive and Repeated Expressions

1. **Idiomatic Distributive Expressions:** Pre-emptively mapped to unique sentinels in `preprocess` and restored in `postprocess`:
   - `ଏକ ଏକ କରି` -> `__ODIA_DISTRIB_EKA_EKA_KARI__` -> `ଏକ ଏକ କରି`
   - `ଗୋଟିଏ ଗୋଟିଏ କରି` -> `ଗୋଟିଏ ଗୋଟିଏ କରି`
   - `ଜଣ ଜଣ କରି` -> `ଜଣ ଜଣ କରି`
   - `ଜଣେ ଜଣେ କରି` -> `ଜଣେ ଜଣେ କରି`
   - `ଜଣ ପିଛା` -> `ଜଣ ପିଛା`
2. **Numeric Reduplications:** Protected by `is_reduplicated_expression` and `_repl_space_redup`:
   - `ଦୁଇ-ଦୁଇଟି` -> `ଦୁଇ-ଦୁଇଟି`
   - `ଦୁଇ ଦୁଇ ଜଣ` -> `ଦୁଇ-ଦୁଇ ଜଣ`
   - `ତିନି-ତିନି` -> `ତିନି-ତିନି`
   - `ଶହ-ଶହ` -> `ଶହ-ଶହ`
3. **Distributive Postposition `ଲେଖାଏଁ`:**
   - In `ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ପାଞ୍ଚଟି ଲେଖାଏଁ ବହି ଦିଅ`, `ପାଞ୍ଚଟି` is a genuine quantity and correctly normalizes to `5ଟି`, producing `ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ 5ଟି ଲେଖାଏଁ ବହି ଦିଅ`.

---

## 8. ASCII Digit Policy Enforcement

As mandated by Section 9:
- Spoken Odia number words are normalized to ASCII digits `0–9`.
- Any remaining native Odia script digits `୦–୯` are converted to ASCII digits `0–9` in `postprocess`:
  ```python
  def _repl_odia_digit(m: re.Match[str]) -> str:
      return "".join(self.script_digits.get(ch, ch) for ch in m.group(0))

  text = re.sub(r"[\u0b66-\u0b6f]+", _repl_odia_digit, text)
  ```
- **Leading-Zero Preservation:** Character-by-character translation preserves leading zeros for OTPs, phone numbers, and room/card identifiers:
  - `ଓଟିପି ୦୧୨୩` -> `ଓଟିପି 0123`
  - `କୋଡ ୦୦୭` -> `କୋଡ 007`
  - `ରୁମ ନମ୍ବର ୦୫` -> `ରୁମ ନମ୍ବର 05`
  - `ପିନ୍ ୦୮୯୨` -> `ପିନ୍ 0892`

---

## 9. Differential Regression Analysis

All pre-existing tests were verified before and after modifications. Eight pre-existing assertions across hardening test suites were updated to align with the new generalized classifier and ASCII digit requirements:

| Test File | Test Case | Previous Baseline Output | New Normalized Output | Reason for Change |
|---|---|---|---|---|
| `test_odia_comprehensive_itn_hardening.py:498` | `"୫ଟା"` | `"୫ଟା"` | `"5ଟା"` | ASCII digit policy + attached classifier normalization |
| `test_odia_comprehensive_itn_hardening.py:499` | `"ପାଞ୍ଚଟା ବହି"` | `"ପାଞ୍ଚଟା ବହି"` | `"5ଟା ବହି"` | General transformation: number + classifier + noun -> ASCII + classifier + noun |
| `test_odia_comprehensive_itn_hardening.py:717` | `"ପାଞ୍ଚଟା ବହି"` | `"ପାଞ୍ଚଟା ବହି"` | `"5ଟା ବହି"` | Disambiguated classifier from clock time |
| `test_odia_comprehensive_itn_hardening.py:718` | `"୫ଟା ବହି"` | `"୫ଟା ବହି"` | `"5ଟା ବହି"` | ASCII digit policy + classifier normalization |
| `test_odia_stage2.py:310` | `"ପାଞ୍ଚଟା ବହି"` | `"ପାଞ୍ଚଟା ବହି"` | `"5ଟା ବହି"` | Classifier normalization across arbitrary nouns |
| `test_odia_stage2.py:311` | `"୫ଟା ବହି"` | `"୫ଟା ବହି"` | `"5ଟା ବହି"` | ASCII digit policy + classifier normalization |
| `test_odia_stage3.py:276` | `"ପାଞ୍ଚଟା ବହି"` | `"ପାଞ୍ଚଟା ବହି"` | `"5ଟା ବହି"` | Classifier normalization across arbitrary nouns |
| `test_odia_structured_entities.py:300` | `"ପାଞ୍ଚଟା ବହି"` | `"ପାଞ୍ଚଟା ବହି"` | `"5ଟା ବହି"` | Classifier normalization across arbitrary nouns |
| `test_odia_structured_entities.py:301` | `"୫ଟା ବହି"` | `"୫ଟା ବହି"` | `"5ଟା ବହି"` | ASCII digit policy + classifier normalization |

---

## 10. Complete Test-Suite Results

| Test Category | Pre-Fix Baseline Count | Post-Fix Count | Status |
|---|---|---|---|
| `tests/test_odia_comprehensive_itn_hardening.py` | 338 | 338 | 100% Passed |
| `tests/test_odia_itn.py` | 134 | 134 | 100% Passed |
| `tests/test_odia_stage2.py` | 130 | 130 | 100% Passed |
| `tests/test_odia_stage3.py` | 74 | 74 | 100% Passed |
| `tests/test_odia_structured_entities.py` | 91 | 91 | 100% Passed |
| **`tests/test_odia_generalized_normalization.py` (NEW)** | **0** | **341** | **100% Passed** |
| **Total Odia Tests** | **767** | **1,108** | **100% Passed** |
| **Non-Odia Tests (Hindi, Bengali, Tamil, Telugu, etc.)** | **2,311** | **2,311** | **100% Passed (0 Regressions)** |
| **Total Repository Tests** | **3,078** | **3,419** | **100% Passed (99.59s)** |

---

## 11. Language Isolation Audit

Strict compliance with Section 2 (NON-NEGOTIABLE: STRICT ODIA-ONLY SOURCE CODE ISOLATION) was verified via `git status` and `git diff --stat`.

### `git status`
```
On branch main-bug-fix
Changes not staged for commit:
	modified:   src/indic_itn/languages/odia/normalizer.py
	modified:   src/indic_itn/resources/cross_script_english/or/numbers.json
	modified:   src/indic_itn/resources/or/keywords.json
	modified:   src/indic_itn/resources/or/numbers.json
	modified:   tests/test_odia_comprehensive_itn_hardening.py
	modified:   tests/test_odia_stage2.py
	modified:   tests/test_odia_stage3.py
	modified:   tests/test_odia_structured_entities.py

Untracked files:
	tests/test_odia_generalized_normalization.py
```

### `git diff --stat`
```
 src/indic_itn/languages/odia/normalizer.py         | 282 ++++++++++++++++++++-
 .../resources/cross_script_english/or/numbers.json |   2 +-
 src/indic_itn/resources/or/keywords.json           |   3 +-
 src/indic_itn/resources/or/numbers.json            |  14 +-
 tests/test_odia_comprehensive_itn_hardening.py     |   8 +-
 tests/test_odia_stage2.py                          |   4 +-
 tests/test_odia_stage3.py                          |   2 +-
 tests/test_odia_structured_entities.py             |   4 +-
 8 files changed, 297 insertions(+), 22 deletions(-)
```

**Audit Result:** 100% of modified and newly created files reside strictly within permitted Odia directories. No shared tokenizer, entity detector, parser, loader, or other language implementation was modified.

---

## 12. Public API Verification

All 5 public Odia API entry points produce identical outputs:

```python
from indic_itn import normalize_text, auto_normalize_text, IndicITN, OdiaITN
```

| Input Transcript | `normalize_text(text, "or")` | `IndicITN(lang="or").normalize` | `auto_normalize_text` | `IndicITN().auto_normalize` | `OdiaITN().normalize` | Consistency |
|---|---|---|---|---|---|:---:|
| `ମୋ ପାଖରେ ପାଞ୍ଚଟି ବହି ଅଛି` | `ମୋ ପାଖରେ 5ଟି ବହି ଅଛି` | `ମୋ ପାଖରେ 5ଟି ବହି ଅଛି` | `ମୋ ପାଖରେ 5ଟି ବହି ଅଛି` | `ମୋ ପାଖରେ 5ଟି ବହି ଅଛି` | `ମୋ ପାଖରେ 5ଟି ବହି ଅଛି` | **100% Match** |
| `ସେଠାରେ ଦୁଇ ଶହ ପଚାଶଟି ଗାଡି ଅଛି` | `ସେଠାରେ 250ଟି ଗାଡି ଅଛି` | `ସେଠାରେ 250ଟି ଗାଡି ଅଛି` | `ସେଠାରେ 250ଟି ଗାଡି ଅଛି` | `ସେଠାରେ 250ଟି ଗାଡି ଅଛି` | `ସେଠାରେ 250ଟି ଗାଡି ଅଛି` | **100% Match** |
| `ତିନିଜଣ ଲୋକ ଆସିଲେ` | `3ଜଣ ଲୋକ ଆସିଲେ` | `3ଜଣ ଲୋକ ଆସିଲେ` | `3ଜଣ ଲୋକ ଆସିଲେ` | `3ଜଣ ଲୋକ ଆସିଲେ` | `3ଜଣ ଲୋକ ଆସିଲେ` | **100% Match** |
| `ଦୁଇଜଣଙ୍କୁ ଡାକ` | `2ଜଣଙ୍କୁ ଡାକ` | `2ଜଣଙ୍କୁ ଡାକ` | `2ଜଣଙ୍କୁ ଡାକ` | `2ଜଣଙ୍କୁ ଡାକ` | `2ଜଣଙ୍କୁ ଡାକ` | **100% Match** |
| `ସେ ଦଶଟା ବେଳେ ଆସିବେ` | `ସେ 10:00 ବେଳେ ଆସିବେ` | `ସେ 10:00 ବେଳେ ଆସିବେ` | `ସେ 10:00 ବେଳେ ଆସିବେ` | `ସେ 10:00 ବେଳେ ଆସିବେ` | `ସେ 10:00 ବେଳେ ଆସିବେ` | **100% Match** |
| `ସକାଳ ଆଠଟାରେ ବୈଠକ ଅଛି` | `ସକାଳ 8:00ରେ ବୈଠକ ଅଛି` | `ସକାଳ 8:00ରେ ବୈଠକ ଅଛି` | `ସକାଳ 8:00ରେ ବୈଠକ ଅଛି` | `ସକାଳ 8:00ରେ ବୈଠକ ଅଛି` | `ସକାଳ 8:00ରେ ବୈଠକ ଅଛି` | **100% Match** |
| `ପାଞ୍ଚଟା ବାଜିଛି` | `5:00` | `5:00` | `5:00` | `5:00` | `5:00` | **100% Match** |
| `ମୋ ପାଖରେ ପାଞ୍ଚ ଟା ଫଳ ଅଛି` | `ମୋ ପାଖରେ 5 ଟା ଫଳ ଅଛି` | `ମୋ ପାଖରେ 5 ଟା ଫଳ ଅଛି` | `ମୋ ପାଖରେ 5 ଟା ଫଳ ଅଛି` | `ମୋ ପାଖରେ 5 ଟା ଫଳ ଅଛି` | `ମୋ ପାଖରେ 5 ଟା ଫଳ ଅଛି` | **100% Match** |
| `ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ଦୁଇ ଦୁଇଟି ବହି ଦିଅ` | `ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ଦୁଇ-ଦୁଇଟି ବହି ଦିଅ` | `ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ଦୁଇ-ଦୁଇଟି ବହି ଦିଅ` | `ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ଦୁଇ-ଦୁଇଟି ବହି ଦିଅ` | `ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ଦୁଇ-ଦୁଇଟି ବହି ଦିଅ` | `ପ୍ରତ୍ୟେକ ପିଲାଙ୍କୁ ଦୁଇ-ଦୁଇଟି ବହି ଦିଅ` | **100% Match** |
| `ଓଟିପି ୦୧୨୩` | `ଓଟିପି 0123` | `ଓଟିପି 0123` | `ଓଟିପି 0123` | `ଓଟିପି 0123` | `ଓଟିପି 0123` | **100% Match** |

---

## 13. Production Readiness Checklist

- [x] Generalized number expressions in complete sentences normalize correctly.
- [x] Attached classifiers (`ଟି`, `ଟା`, `ଟିଏ`, `ଜଣ`, `ଜଣେ`, `ଖଣ୍ଡ`, `ଯୋଡ଼ା`, `ଗୋଟି`) and oblique inflections (`ଙ୍କୁ`, `ଙ୍କର`, `ଙ୍କ`, `ଙ୍କଠାରୁ`, `ରେ`, `ରୁ`, `ର`, `ଠାରୁ`) normalize to ASCII numeric value while retaining classifier and noun.
- [x] Multi-word compound numbers before attached classifiers (`ଦୁଇ ଶହ ପଚାଶଟି` -> `250ଟି`) compose seamlessly.
- [x] Clock times (`H:MM`) are disambiguated from count quantities (`10ଟା ଗାଡି` vs `10:00 ବେଳେ`).
- [x] Odia digits `୦–୯` are converted to ASCII `0–9`.
- [x] Leading zeros in identifiers, codes, and OTPs are preserved.
- [x] Greetings, questions, commands, idioms, and ordinary prose remain untouched.
- [x] Distributive postposition `ଲେଖାଏଁ` and reduplications are properly handled.
- [x] All 5 public APIs produce 100% identical results.
- [x] Zero changes outside permitted Odia locations (`src/indic_itn/languages/odia/`, `src/indic_itn/resources/or/`, `src/indic_itn/resources/cross_script_english/or/`, Odia tests).
- [x] Zero regressions across all 11 Indic languages and English (3,419 passed).
- [x] Comprehensive test suite with 341 tests created in `tests/test_odia_generalized_normalization.py`.
- [x] No commits, pushes, merges, or branch modifications performed.

---

## 14. Remaining Linguistic Limitations

1. **Poetic and Highly Archaic Orthography:** Highly archaic Odia palm-leaf manuscript orthography (e.g. historical conjunct spellings like `ଦ୍ୱିତୀୟାଂଶ` or rare Sanskritic compounds without modern spacing) are not mapped to modern spoken numbers.
2. **Ambiguous Standalone `ଟା`:** When an isolated token `ଟା` appears without any number or context (e.g. `ଟା`), it cannot be attributed to a specific quantity or time and is preserved as raw text.
3. **Complex Non-Standard Time Dialects:** Regional hyper-colloquial time idioms (e.g. `ପହରେ ବେଳକୁ` referring to traditional four-hour watch divisions) are treated as temporal prose rather than standardized modern clock values.
