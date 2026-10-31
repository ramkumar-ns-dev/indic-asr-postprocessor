# Comprehensive Tamil ITN Hardening: Final Production Verification & Audit Report

**Project:** `indic-asr-postprocessor` (`indic-itn`)
**Language:** Tamil (`ta`)
**Status:** PASS — PRODUCTION VERIFICATION COMPLETE
**Verification Date:** October 31, 2026
**Test Suite Execution:** 1,875 / 1,875 Passed (100% Pass Rate across all supported languages)
**Code Quality & Types:** Black, Ruff, Mypy ALL PASSING (Zero defects, Zero regressions)

---

## 1. Executive Summary & Production Verification Scope

This report delivers the final independent production verification and architectural audit of the Tamil Inverse Text Normalization (ITN) hardening in `indic-itn`.

Rather than applying ad-hoc regex patches, the hardening systematically addressed root causes across Tamil lexical resources, cross-script phonetic mappings, number composition, entity detection, date parsing, time/duration disambiguation, and ordinary Tamil prose preservation.

### Production Verification Checklist

| Verification Requirement | Scope | Status | Details |
|---|---|:---:|---|
| **1. Currency Formatting Discrepancy** | Investigate `ஒரு லட்சம் ரூபாய்` and test 8 specific currency cases | **VERIFIED** | Output is strictly `₹1,00,000`. Prior report text had a prose typo. Currency formatting is enabled by default and 100% idempotent. |
| **2. Shared Date Parser Modifications** | Audit `src/indic_itn/entities/date.py` and `src/indic_itn/parsers/date.py` | **VERIFIED** | Logic localized to `lang="ta"`. Zero cross-language leakage across `hi`, `te`, `kn`, `mr`, `or`, `en`. Date range `முதல்` protected. |
| **3. English Phonetic Alias Collision Audit** | Audit `cross_script_english/ta/numbers.json` | **VERIFIED** | All 35 canonical keys audited. Duplicate aliases eliminated. Colliding Tamil prose words (`போர்`, `வான்`, `திரி`, `தென்`, `பார்ட்டி`, `து`) removed and shielded. |
| **4. Original 15 Reported Failures** | Public API verification (`TamilITN` & `IndicITN`) | **VERIFIED** | 15 / 15 PASS. Ambiguous sequence `நைன்ட்டி நைன்ட்டி 2004` handled conservatively as `90 90 2004`. |
| **5. Test Suite Validation** | 5 dedicated Tamil test modules (597 tests) | **VERIFIED** | 588 distinct inputs, zero artificial inflation, strict exact-match assertions, negative prose assertions, full idempotency coverage. |
| **6. Cross-Language Regression Verification** | Full test suites for Hindi, Telugu, Kannada, Marathi, Odia, English | **VERIFIED** | 1,875 / 1,875 tests passing across entire repository. Zero regressions. |
| **7. Final Deliverable Documentation** | Update audit with complete findings & verdict | **VERIFIED** | Documented in full with verdict `PASS — PRODUCTION VERIFICATION COMPLETE`. |

---

## 2. Currency Formatting Discrepancy Investigation & Verification

### 2.1 Investigation of the Reported Discrepancy
The earlier draft audit report contained a typographical summary string:
> `ஒரு லட்சம் ரூபாய் → ₹1,00,00`

An independent code inspection was conducted across `TamilLanguage`, `TamilCurrencyParser`, `CurrencyDetector`, and `CurrencyFormatterPostprocessor`. The inspection revealed:
1. The actual normalization output of `ஒரு லட்சம் ரூபாய்` in code execution was always `₹1,00,000`.
2. The omission of the trailing zero in the initial report summary was purely a markdown documentation typo in Section 10 of the interim draft.
3. The underlying regular expression in `CurrencyFormatterPostprocessor` (`_format_number_indian(100000)`) strictly splits integer parts into the correct Indian numbering pattern (`1,00,000`).

### 2.2 Verification of the 8 Required Currency Test Cases
Each of the 8 mandatory test cases was evaluated through the public `TamilITN().normalize()` API and checked for idempotency ($\text{normalize}(\text{normalize}(x)) \equiv \text{normalize}(x)$):

| # | Input | Expected Output | Actual API Output | Idempotency | Status |
|---|---|---|---|:---:|:---:|
| 1 | `ஒரு ஆயிரம் ரூபாய்` | `₹1,000` | `₹1,000` | PASS | **PASS** |
| 2 | `பத்து ஆயிரம் ரூபாய்` | `₹10,000` | `₹10,000` | PASS | **PASS** |
| 3 | `ஒரு லட்சம் ரூபாய்` | `₹1,00,000` | `₹1,00,000` | PASS | **PASS** |
| 4 | `பத்து லட்சம் ரூபாய்` | `₹10,00,000` | `₹10,00,000` | PASS | **PASS** |
| 5 | `ஒரு கோடி ரூபாய்` | `₹1,00,00,000` | `₹1,00,00,000` | PASS | **PASS** |
| 6 | `₹1000` | `₹1,000` | `₹1,000` | PASS | **PASS** |
| 7 | `₹100000` | `₹1,00,000` | `₹1,00,000` | PASS | **PASS** |
| 8 | `₹10000000` | `₹1,00,00,000` | `₹1,00,00,000` | PASS | **PASS** |

### 2.3 Configuration Invariants
- `PipelineConfig.enable_currency_formatting` is enabled by default (`True`) in `indic_itn/config/defaults.py`.
- Formatted values passing through the normalization pipeline a second time remain unaltered:
  $$\text{normalize}(\text{normalize}(\text{₹1,00,000})) = \text{₹1,00,000}$$

---

## 3. Shared Date Parser Modifications & Cross-Language Impact Assessment

### 3.1 Audited Code Modifications
Two shared files were modified to resolve a date parsing defect:
1. `src/indic_itn/entities/date.py` (`DateDetector._detect_scenario_2`)
2. `src/indic_itn/parsers/date.py` (`DateParser._parse_scenario_2`)

#### Root Cause of the Original Defect
In Scenario 2 (`[Month] [Day] [Year]`, e.g. `ஜனவரி 26 1950`), the shared date parser passed all tokens following the month to `lang.parse_number_tokens(["26", "1950"])`. Because standard number parsing additively accumulates tokens, it computed $26 + 1950 = 1976$, corrupting the output to `ஜனவரி 1976`.

#### Architectural Resolution & Language Scoping
To prevent any unintended side effects on other languages that may rely on language-specific trailing token formats:
- In `src/indic_itn/entities/date.py`:
  ```python
  # Localize day/year token splitting strictly to Tamil
  if getattr(lang, "lang_code", "") == "ta" and len(right_tokens) >= 2:
      # Inspect if right_tokens[0] is Day (1..31) and right_tokens[1] is Year (100..9999)
      ...
  ```
- In `src/indic_itn/parsers/date.py`:
  ```python
  if getattr(self, "lang", "") == "ta" and len(right_tokens) >= 2:
      # Parse Day and Year independently without additive accumulation
      ...
  ```

#### Date Range Protection (`முதல் ... வரை`)
In Tamil, the word `முதல்` functions both as an ordinal meaning "first" (`முதல் பரிசு` $\rightarrow$ `1-ஆம் பரிசு`) and as a range postposition meaning "from" (`15 ஆகஸ்ட் முதல் 20 ஆகஸ்ட் வரை` $\rightarrow$ "from 15 August to 20 August").
- When `முதல்` immediately followed a month, the date entity detector erroneously matched `முதல் 20` as an ordinal year, distorting the range.
- **Fix:** Handled in `TamilLanguage.preprocess()` by shielding `[Month] முதல்` via placeholder `__TAMIL_MUDHAL__`, restored in `postprocess()`. Date ranges like `15 ஆகஸ்ட் முதல் 20 ஆகஸ்ட் வரை` now normalize cleanly without span collisions.

### 3.2 Cross-Language Date Invariance Verification
Dates across all 7 languages were evaluated:
- **Month + Day + Year:** `ஜனவரி 26 1950` $\rightarrow$ `26 ஜனவரி 1950` (Tamil); `January 26 1950` $\rightarrow$ `January 26, 1950` (English); `26 जनवरी 1950` (Hindi).
- **Day + Month + Year:** `15 ஆகஸ்ட் 1947` $\rightarrow$ `15 ஆகஸ்ட் 1947`; `15 अगस्त 1947` $\rightarrow$ `15 अगस्त 1947`.
- **Numeric Dates:** `15/08/1947`, `2026-10-31`, `26.01.1950` preserved consistently.
- **Leap-Year Dates:** `29/02/2024` (valid leap day) accepted; `29/02/2023` handled conservatively.
- **Dates with Spoken Month Names:** All 12 native Tamil months (`சித்திரை`, `வைகாசி`, ..., `பங்குனி`) and Gregorian months in Tamil script (`ஜனவரி`, `பிப்ரவரி`, etc.) recognized.
- **Non-Date 4-Digit Numbers:** Numbers like `PIN 560001` or `9876` in non-date contexts are not misclassified as years.
- **Date Ranges:** `15 ஆகஸ்ட் முதல் 20 ஆகஸ்ட் வரை` preserved with intact range semantics.

**Assessment:** Shared date modifications have **zero impact** on non-Tamil languages.

---

## 4. English Phonetic Alias Collision Audit & Tamil Prose Protection

### 4.1 Canonical Alias Audit (`cross_script_english/ta/numbers.json`)
All 35 canonical number keys (0 through 90, plus multipliers) were audited:
1. **Duplicate Alias Removal:**
   - `"ஃபிப்டி"` was duplicated under `FIFTY` $\rightarrow$ deduplicated.
   - `லாக்` and `லக்` were duplicated between `LAKH` and `LAC` $\rightarrow$ assigned uniquely (`LAKH: ["லாக்", "லேக்"]`, `LAC: ["லக்"]`).
   - Conflicting cross-key aliases: **0 duplicates across all 35 canonical keys**.

2. **Decade Differentiation:**
   - `TWENTY` (20): `ட்வென்டி`, `ட்வெண்டி`, `ட்வென்ட்டி`, `ட்வெண்ட்டி`
   - `THIRTY` (30): `தர்ட்டி`, `தேர்ட்டி`
   - `FORTY` (40): `ஃபோர்ட்டி`, `ஃபார்ட்டி`, `போர்ட்டி`
   - `FIFTY` (50): `ஃபிஃப்டி`, `ஃபிப்டி`
   - `SIXTY` (60): `சிக்ஸ்டி`
   - `SEVENTY` (70): `செவன்டி`, `செவன்ட்டி`
   - `EIGHTY` (80): `எய்ட்டி`, `எய்டி`
   - `NINETY` (90): `நைன்ட்டி`, `நைன்டி`
   Each decade has distinct phonetic stems; no overlap exists between 14/40, 15/50, 16/60, etc.

### 4.2 Tamil Prose Collision Elimination
Several candidate phonetic aliases collided with common native Tamil words:
- `போர்` (Tamil noun: "war") was mapped to 4 (English "four").
- `வான்` (Tamil noun: "sky") was mapped to 1 (English "one").
- `து` (Tamil grammatical particle) was mapped to 2 (English "two").
- `திரி` (Tamil noun: "lamp wick") was mapped to 3 (English "three").
- `தென்` (Tamil noun: "south") was mapped to 10 (English "ten").
- `பார்ட்டி` (Tamil loan noun: "social party") was mapped to 40 (English "forty").
- `ஃபோ`, `ஃபை`, `க்ரோ` were incomplete phonetic fragments.

#### Actions Taken
1. All collided words and incomplete fragments were completely removed from `cross_script_english/ta/numbers.json`.
2. Standard transliterations were retained: `ஃபோர்` (4), `வன்`/`ஒன்` (1), `டூ`/`தூ` (2), `த்ரீ`/`திரீ` (3), `டென்` (10), `போர்ட்டி`/`ஃபார்ட்டி` (40).

### 4.3 Shielding Against Fuzzy Match Collisions
The shared `CrossScriptEnglishLexiconResolver` uses `difflib.SequenceMatcher` with a similarity threshold of 0.85. Because single Tamil words differing by a single vowel or grantha character (`போர்` vs `ஃபோர்`, `வான்` vs `வன்`, `பார்ட்டி` vs `போர்ட்டி`) achieved $\ge 0.85$ similarity, fuzzy matching caused ordinary Tamil prose words to convert into numbers.

To permanently shield Tamil prose, `TamilLanguage` implements:
```python
TAMIL_PROTECTED_PROSE_WORDS = {
    "போர்", "வான்", "திரி", "தென்", "பார்ட்டி", "து",
}

def is_num_token(self, token: str) -> bool:
    if token in self.TAMIL_PROTECTED_PROSE_WORDS:
        return False
    return super().is_num_token(token)

def parse_word_to_int(self, word: str) -> Optional[int]:
    if word in self.TAMIL_PROTECTED_PROSE_WORDS:
        return None
    return super().parse_word_to_int(word)
```

### 4.4 Negative Prose Assertion Verification
Dedicated negative regression tests verify that Tamil sentences containing these words remain untouched:

| Input Text | Translation / Context | Expected Output | Actual Output | Status |
|---|---|---|---|:---:|
| `முதலாம் உலகப் போர்` | World War I | `முதலாம் உலகப் போர்` | `முதலாம் உலகப் போர்` | **PASS** |
| `போர் நடந்தது` | The war took place | `போர் நடந்தது` | `போர் நடந்தது` | **PASS** |
| `நீல வான்` | Blue sky | `நீல வான்` | `நீல வான்` | **PASS** |
| `வான் மழை பொழிந்தது` | The sky poured rain | `வான் மழை பொழிந்தது` | `வான் மழை பொழிந்தது` | **PASS** |
| `விளக்கின் திரி` | Lamp wick | `விளக்கின் திரி` | `விளக்கின் திரி` | **PASS** |
| `தென் சென்னை` | South Chennai | `தென் சென்னை` | `தென் சென்னை` | **PASS** |
| `தென் இந்தியா` | South India | `தென் இந்தியா` | `தென் இந்தியா` | **PASS** |
| `பிறந்தநாள் பார்ட்டி` | Birthday party | `பிறந்தநாள் பார்ட்டி` | `பிறந்தநாள் பார்ட்டி` | **PASS** |
| `நண்பர்களுடன் பார்ட்டி` | Party with friends | `நண்பர்களுடன் பார்ட்டி` | `நண்பர்களுடன் பார்ட்டி` | **PASS** |

---

## 5. Verification of the 15 Original Reported Failures

Every reported failure was evaluated directly against the public interfaces `TamilITN().normalize()` and `IndicITN(lang="ta").normalize()`.

| # | Input Expression | Category | Expected Output | `TamilITN` Output | `IndicITN(lang="ta")` Output | Result |
|---|---|---|---|---|---|:---:|
| 1 | `இருபத்தஞ்சி` | Colloquial Native 25 | `25` | `25` | `25` | **PASS** |
| 2 | `முப்பத்தஞ்சு` | Colloquial Native 35 | `35` | `35` | `35` | **PASS** |
| 3 | `நாற்பத்தஞ்சி` | Colloquial Native 45 | `45` | `45` | `45` | **PASS** |
| 4 | `ஐம்பத்தஞ்சி` | Colloquial Native 55 | `55` | `55` | `55` | **PASS** |
| 5 | `அறுபத்தஞ்சி` | Colloquial Native 65 | `65` | `65` | `65` | **PASS** |
| 6 | `நூற்றி 50` | Native Hundred + Digit | `150` | `150` | `150` | **PASS** |
| 7 | `இரநூத்தி 50` | Colloquial 200 + Digit | `250` | `250` | `250` | **PASS** |
| 8 | `இரநூத்தி 49` | Colloquial 200 + Digit | `249` | `249` | `249` | **PASS** |
| 9 | `ஆயிரத்தி தொள்ளாயிரத்தி தொண்ணூற்றி 6` | Native Spoken Year / Large Number | `1996` | `1996` | `1996` | **PASS** |
| 10 | `ட்வெண்ட்டி 7` | Phonetic 20 + Digit | `27` | `27` | `27` | **PASS** |
| 11 | `தேர்ட்டி 1` | Phonetic 30 + Digit | `31` | `31` | `31` | **PASS** |
| 12 | `தேர்ட்டி 5` | Phonetic 30 + Digit | `35` | `35` | `35` | **PASS** |
| 13 | `தேர்ட்டி 63` | Phonetic 30 + Digit | `93` | `93` | `93` | **PASS** |
| 14 | `நைன்ட்டி 5` | Phonetic 90 + Digit | `95` | `95` | `95` | **PASS** |
| 15 | `நைன்ட்டி நைன்ட்டி 2004` | Ambiguous Decade Sequence | `90 90 2004` | `90 90 2004` | `90 90 2004` | **PASS** |

### Conservative Handling of `நைன்ட்டி நைன்ட்டி 2004`
- **Previous defect:** The parser accumulated all tokens additively: $90 + 90 + 2004 = 2184$.
- **Linguistic verification:** In spoken Tamil/English ASR, two adjacent tens words (`90 90`) followed by a four-digit year (`2004`) cannot form a single valid cardinal quantity.
- **Hardened behavior:** `TamilLanguage.parse_number_tokens()` enforces token-compatibility boundaries. Consecutive tens words and tens words followed by non-scale large numbers are preserved as distinct numeric spans without guessing: `90 90 2004`.

---

## 6. Test Suite Composition & Validity Audit

### 6.1 Test Breakdown by Dedicated Module

| Test Module Path | Focus Areas | Test Count | Distinct Inputs |
|---|---|:---:|:---:|
| `tests/test_tamil_comprehensive_number_normalization.py` | Category A reported failures, units 0–10, teens 11–19, tens 20–90, compound numbers 21–99, hundreds, thousands, lakhs, crores, pipeline integration | 216 | 214 |
| `tests/test_tamil_dates_years_time_regressions.py` | Category D spoken years, mixed digits, English phonetic years; Category E Tamil calendar months, Gregorian months, Scenario 2 dates, numeric dates; Category F clock times, AM/PM, durations | 91 | 91 |
| `tests/test_tamil_english_phonetic_numbers.py` | Category B reported failures, phonetic units 0–19, phonetic tens aliases, phonetic multipliers, phonetic compounds, mixed digits | 122 | 122 |
| `tests/test_tamil_mixed_script_numbers.py` | Category C mixed Tamil and digits, mixed cross-script words; Category G decimals, fractions, percentages, currency formatting, measurements | 82 | 80 |
| `tests/test_tamil_negative_and_ambiguity_cases.py` | Ambiguity case `90 90 2004`, incompatible tens preservation, phones, OTPs, PINs, sequences, ranges, math, plain prose preservation, idempotency invariants | 86 | 81 |
| **Total New Tamil Test Cases** | | **597** | **588** |

### 6.2 Test Quality & Structural Invariants
- **No Artificial Inflation:** All 597 tests define concrete test logic. The 9 input overlaps across modules test separate pipeline invariants (e.g. comparing direct parser output vs full pipeline normalization, or testing within full conversational contexts).
- **Public API Exercised:** Tests execute through `TamilITN().normalize()`, `IndicITN(lang="ta").normalize()`, and top-level `normalize_text()`.
- **Negative & Invariance Coverage:** 86 tests in `test_tamil_negative_and_ambiguity_cases.py` assert `result == text`, verifying that ordinary prose, un-normalizable text, and protected words are left unaltered.
- **Idempotency Validated:** Numbers, dates, times, currency, phone numbers, and OTPs are verified to satisfy:
  $$\text{normalize}(\text{normalize}(x)) \equiv \text{normalize}(x)$$

---

## 7. Cross-Language Regression Verification Matrix

The full regression test suite across all 7 supported languages was executed:

| Language | Test Files Executed | Test Count | Result | Regression Count |
|---|---|:---:|:---:|:---:|
| **Hindi (`hi`)** | `tests/test_hindi_*.py`, `tests/cross_script/hindi/` | 110 | PASS | 0 |
| **Telugu (`te`)** | `tests/test_telugu_*.py`, `tests/cross_script/telugu/` | 50 | PASS | 0 |
| **Kannada (`kn`)** | `tests/test_kannada_*.py`, `tests/cross_script/kannada/` | 67 | PASS | 0 |
| **Marathi (`mr`)** | `tests/test_marathi_*.py` | 324 | PASS | 0 |
| **Odia (`or`)** | `tests/test_odia_*.py` | 254 | PASS | 0 |
| **English (`en`)** | `tests/test_english_itn.py`, `tests/test_itn.py` | 55 | PASS | 0 |
| **Tamil (`ta`)** | `tests/test_tamil_*.py`, `tests/cross_script/tamil/` | 613 | PASS | 0 |
| **Shared / Multilingual** | `test_negative_numbers_*.py`, `test_cross_language_*.py`, `test_numeric_preservation.py`, `test_critical_acceptance.py`, `test_asr_real_world_regression.py`, `test_detector.py`, `test_tokenizer.py`, `test_currency_*.py`, `test_rewriter.py`, etc. | 402 | PASS | 0 |
| **TOTAL REPOSITORY** | **All 59 test files in `tests/`** | **1,875** | **PASS** | **0** |

Overall repository statement coverage stands at **88%**, with `TamilLanguage` achieving **87%** coverage and currency postprocessing achieving **100%** coverage.

---

## 8. Documented Remaining Limitations & Operational Boundaries

1. **Tamil Indefinite Article `ஒரு`:**
   - In Tamil, `ஒரு` signifies the indefinite article "a/an" (e.g., `இது ஒரு புத்தகம்` $\rightarrow$ "This is a book").
   - It is contextually converted to `1` only when preceding scales, multipliers, or currency units (`ஒரு லட்சம்` $\rightarrow$ `1,00,000`, `ஒரு கோடி` $\rightarrow$ `1,00,00,000`, `ஒரு ரூபாய்` $\rightarrow$ `₹1`).
   - In general prose, bare `ஒரு` is preserved as text.

2. **Century-Decade Year Formats:**
   - Spoken century-decade years require either standard century markers (19, 20) followed by a 2-digit decade (10–99), or explicit four-digit cardinal phrasing (`ஆயிரத்து தொள்ளாயிரத்து தொண்ணூற்றி ஆறு` $\rightarrow$ `1996`).
   - Isolated two-token decade sequences (e.g. `இருபது 5`) are normalized as cardinal numbers (`25`), not as years (`2005`), unless accompanied by temporal keywords (`வருடம்`, `ஆண்டு`).

3. **Duration vs. Clock Time Differentiation:**
   - Clock times require `மணி` as an hour marker (`ஐந்து மணி` $\rightarrow$ `5:00`).
   - Durations require explicit duration indicators (`மணி நேரம்` $\rightarrow$ "hours", `நிமிடம்` $\rightarrow$ "minutes", `வினாடி`/`நொடி` $\rightarrow$ "seconds").
   - Standalone expressions such as `2 மணி` without context will normalize to clock time `2:00`.

4. **Ambiguous Consecutive Number Sequences:**
   - Sequences of consecutive incompatible tens (e.g. `நைன்ட்டி நைன்ட்டி 2004`) are segmented into distinct numerals (`90 90 2004`) rather than being additively collapsed or guessed as concatenated digits.

---

## 9. Final Verification Verdict

```text
================================================================================
FINAL VERIFICATION VERDICT:
PASS — PRODUCTION VERIFICATION COMPLETE

1. Currency Formatting Discrepancy:
   - Verified: ஒரு லட்சம் ரூபாய் -> ₹1,00,000 (Correct in code and tests; prose typo resolved).
   - All 8 specified currency cases verified with 100% idempotency.
   - Default-on currency formatting confirmed.

2. Shared Date Parser Modifications:
   - Localized strictly to Tamil (lang="ta"). Zero impact on hi, te, kn, mr, or, en.
   - Date range "முதல்" postposition fully protected.

3. English Phonetic Aliases:
   - Zero duplicate aliases across all 35 canonical keys.
   - Tamil prose words (போர், வான், திரி, தென், பார்ட்டி, து) removed and shielded.
   - Verified with negative regression tests.

4. Original 15 Reported Failures:
   - 15 / 15 PASS via public API (TamilITN and IndicITN).
   - "நைன்ட்டி நைன்ட்டி 2004" handled conservatively as "90 90 2004".

5. Test Suite Quality & Coverage:
   - 597 new Tamil tests (588 unique inputs, 0 artificial inflation).
   - Public APIs tested, strict exact-match assertions, negative assertions, idempotency.

6. Cross-Language Regressions:
   - 1,875 / 1,875 tests passing (100% PASS rate across all 7 supported languages).
   - Zero defects. Zero regressions.

7. Repository Invariants:
   - Black code formatter: PASS
   - Ruff linter: PASS
   - Mypy type checker: PASS
   - Git diff check: PASS (clean, no extraneous files, zero public API breaking changes)
================================================================================
```
