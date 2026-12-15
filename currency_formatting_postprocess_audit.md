# Currency Formatting Post-Processing Audit Report

**Date:** 2026-10-27
**Branch:** `main-bug-fix`
**Status:** `PASS — DEFAULT-ON IMPLEMENTATION VERIFIED`

---

## 1. Executive Summary

This audit documents the design, implementation, and verification of the **default-on** currency formatting layer for `indic-itn`.

### Problem Statement
In voice conversation transcription across Hindi and other supported Indic languages, Inverse Text Normalization (ITN) correctly identifies and converts spoken currency expressions to numeric representations (e.g., `मुझे एक हज़ार रुपये चाहिए।` → `मुझे ₹1000 चाहिए।`), but previously did not format numeric amounts with thousands grouping separators (expected: `मुझे ₹1,000 चाहिए।`).

Modifying the core number parsers, span replacers, or entity detectors directly risks regressing other numeric entities (such as years, dates, times, phone numbers, OTPs, PINs, or measurements).

### Solution Delivered (Default-On)
1. **Non-Invasive Architecture:** Implemented a dedicated post-processing module (`src/indic_itn/postprocessing/currency_formatter.py`) containing the pure deterministic function `format_currency_amounts(text, grouping="indian")` and class `CurrencyFormatter`.
2. **Enabled by Default in PipelineConfig:** Set `format_currency: bool = True` (with `currency_grouping: str = "indian"`) in `PipelineConfig`. Existing consumers and applications receive formatted currency amounts automatically without any code changes.
3. **Intentional Output Change Notice:** Consumers or test suites comparing raw strings that previously asserted unseparated numbers (e.g., `₹1000` or `₹560000`) will now receive canonical grouped currency (`₹1,000` or `₹5,60,000`). If a consumer strictly requires unseparated numerals, they can explicitly pass `PipelineConfig(format_currency=False)` to opt out.
4. **Universal Availability & Opt-Out:**
   - **Default Execution:** Automatically active across `HindiITN()`, `IndicITN()`, `TeluguITN()`, `KannadaITN()`, `TamilITN()`, `EnglishITN()`, `MarathiITN()`, `OdiaITN()`, `normalize_text()`, and `auto_normalize_text()`.
   - **Explicit Opt-Out:** Available via `PipelineConfig(format_currency=False)`.
   - **Standalone Utility:** Can be invoked directly on already-normalized strings: `format_currency_amounts(text)`.
5. **Applied Exactly Once:** Standard engine paths (`IndicITNEngine`), custom component pipelines (`IndicITN`), and convenience wrappers (`normalize_text`, `auto_normalize_text`) format currency exactly once at the final normalization exit.
6. **Zero Parser/Detector Disruption:** Zero edits made to language-specific normalizers (`src/indic_itn/languages/*`), core detectors (`src/indic_itn/core/entity_detector.py`, `src/indic_itn/detector.py`), or number parsers.

---

## 2. Architecture and Pipeline Flow

### Conceptual Pipeline
```
[Raw Spoken ASR Text]
         │
         ▼
[Language Normalizer / Entity Detection / Span Replacer]
         │
         ▼
[Existing Postprocessing (Whitespace & Punctuation Clean-up)]
         │
         ▼
[Existing Language Hook (if language.postprocess exists)]
         │
         ├─────────────────────────────────────────────┐
         ▼ (format_currency=True, Default-On)          ▼ (format_currency=False, Opt-Out)
[Currency Formatter Post-Processing Layer]      [Unformatted ITN Output]
  (format_currency_amounts(text, grouping))      (e.g. "मुझे ₹1000 चाहिए।")
         │
         ▼
   [Final ITN Output]
 (e.g. "मुझे ₹1,000 चाहिए।")
```

### 1. Default Consumer Usage (No Configuration Required)
Existing downstream callers receive formatted currency amounts out of the box:
```python
from indic_itn import HindiITN

normalizer = HindiITN()
result = normalizer.normalize("मुझे एक हज़ार रुपये चाहिए।")
assert result == "मुझे ₹1,000 चाहिए।"
```

### 2. Explicit Opt-Out Usage Example
Consumers requiring raw unformatted currency numbers can opt out via `PipelineConfig`:
```python
from indic_itn import HindiITN, PipelineConfig

config = PipelineConfig(format_currency=False)
normalizer = HindiITN(config=config)
result = normalizer.normalize("मुझे एक हज़ार रुपये चाहिए।")
assert result == "मुझे ₹1000 चाहिए।"
```

### 3. Standalone Usage Example
The currency formatting module can also be invoked as a standalone post-processing utility:
```python
from indic_itn import format_currency_amounts

raw_itn_output = "भुगतान: ₹100000"
formatted = format_currency_amounts(raw_itn_output, grouping="indian")
assert formatted == "भुगतान: ₹1,00,000"
```

---

## 3. Currency Formatting Rules and Grouping Conventions

### Indian Numbering Convention (`grouping="indian"`, default)
- Amounts $\le 999$ have no comma separator.
- The rightmost three digits form the first group (hundreds, tens, units: `XXX`).
- Digits to the left are grouped in pairs of two (thousands, lakhs, crores, etc.): `XX,XX,XXX`.
- Examples:
  - `₹250` → `₹250`
  - `₹1000` → `₹1,000`
  - `₹10000` → `₹10,000`
  - `₹100000` → `₹1,00,000` (1 lakh)
  - `₹1000000` → `₹10,00,000` (10 lakhs)
  - `₹10000000` → `₹1,00,00,000` (1 crore)
  - `₹100000000` → `₹10,00,00,000` (10 crores)

### International Convention (`grouping="international"`)
- Digits are grouped in standard triplets of three from right to left (`XXX,XXX,XXX`).
- Examples:
  - `₹100000` → `₹100,000`
  - `₹10000000` → `₹10,000,000`
  - `$1000000` → `$1,000,000`

### Supported Currency Identifiers
- **Prefix Symbols:** `₹` (INR), `$` (USD), `€` (EUR), `£` (GBP), `¥` (JPY/CNY)
- **Prefix Codes/Abbreviations:** `INR`, `USD`, `EUR`, `GBP`, `JPY`, `Rs.`, `Rs`, `Re.`, `Re`
- **Suffix Symbols:** `1000₹`, `1000 ₹`, `50000$`
- **Suffix Words / Codes:** `1000 rupees`, `100000 INR`, `1000 रुपये`, `1000 dollars`, `1000 pounds`, `1000 euros`

### Preservation & Safety Invariants
1. **Idempotency:** Calling `format_currency_amounts` repeatedly produces identical output:
   `format_currency_amounts(format_currency_amounts(text)) == format_currency_amounts(text)`.
   Amounts already containing valid grouping separators (`₹1,000`, `₹1,00,000`) are detected and left untouched.
2. **Decimals & Signs:** Fractional precision and signs are preserved exactly:
   - `₹12.50` → `₹12.50`
   - `₹1000.50` → `₹1,000.50`
   - `-₹1000` → `-₹1,000`
   - `₹-1000` → `₹-1,000`
3. **Range Preservation:** Currency ranges (`₹1000-₹2000`, `₹1000 - ₹2000`, `₹1000 to ₹2000`, `₹1000 से ₹2000`, `₹1000/₹2000`) preserve range boundary characters while independently formatting each valid amount:
   `₹1000-₹2000` → `₹1,000-₹2,000`.
4. **Non-Currency Integrity:** Unrelated entities and numbers without currency indicators remain completely untouched:
   - Phone numbers: `मेरा नंबर 9876543210 है।` → unchanged
   - Years / Dates: `साल 1998 में जन्म हुआ।`, `2024-10-27` → unchanged
   - Times: `समय 10:10 AM है।` → unchanged
   - Measurements / Units: `तापमान 1000 डिग्री है।`, `1000 किमी`, `5000 किग्रा` → unchanged
   - Percentages: `ब्याज दर 10% है।`, `1000%` → unchanged
   - Identifiers: `COVID-19`, `10-12`, `OTP 123456`, `पिन 560001` → unchanged

---

## 4. Files Modified and Created

| File | Change Type | Description |
|---|---|---|
| `src/indic_itn/postprocessing/currency_formatter.py` | New File | Standalone formatting module containing regex matching, digit grouping helpers, `format_currency_amounts()`, and `CurrencyFormatter`. |
| `src/indic_itn/postprocessing/__init__.py` | New File | Package entry point exporting `format_currency_amounts`, `CurrencyFormatter`, and helpers. |
| `src/indic_itn/config/defaults.py` | Modified | Updated `PipelineConfig` to set `format_currency: bool = True` and `currency_grouping: str = "indian"` by default; preserved `PipelineConfig.for_voice_conversation()`. |
| `src/indic_itn/core/engine.py` | Modified | Added post-normalization currency formatting hook in `IndicITNEngine.normalize()` when `config.format_currency=True` (active by default). |
| `src/indic_itn/main.py` | Modified | Added post-normalization currency formatting hook in `IndicITN.normalize()` custom pipeline execution mode when `config.format_currency=True` (active by default). |
| `src/indic_itn/__init__.py` | Modified | Re-exported `format_currency_amounts` and `CurrencyFormatter` in public API `__all__`. |
| `tests/test_currency_formatting_postprocess.py` | New File | 22 comprehensive unit, regression, and voice flow integration tests covering default-on behavior, opt-out, idempotency, edge cases, and all supported languages. |
| `tests/test_*.py` (15 existing test suites) | Modified | Updated expected currency strings from unformatted to canonical grouped currency (e.g. `₹1,000`), verifying zero regression on non-currency entities. |

---

## 5. Before vs After Verification

| Input Case | Default Output (`format_currency=True`, Default-On) | Opt-Out Output (`format_currency=False`) |
|---|---|---|
| `मुझे एक हज़ार रुपये चाहिए।` (Hindi STT) | `मुझे ₹1,000 चाहिए।` | `मुझे ₹1000 चाहिए।` |
| `मला पाच लाख साठ हजार रुपये पाहिजे` (Marathi STT) | `मला ₹5,60,000 पाहिजे` | `मला ₹560000 पाहिजे` |
| `నాకు వెయ్యి రూపాయలు కావాలి` (Telugu STT) | `నాకు ₹1,000 కావాలి` | `నాకు ₹1000 కావాలి` |
| `ଦୁଇ ହଜାର ଟଙ୍କା` (Odia STT) | `₹2,000` | `₹2000` |
| `I need two thousand rupees` (English STT) | `I need ₹2,000` | `I need ₹2000` |
| `₹10000000` (Crore numeric) | `₹1,00,00,000` | `₹10000000` |
| `₹250` (Small amount $\le 999$) | `₹250` | `₹250` |
| `₹12.50` (Decimal amount) | `₹12.50` | `₹12.50` |
| `₹1,000` (Already grouped) | `₹1,000` | `₹1,000` |
| `-₹1000` (Negative amount) | `-₹1,000` | `-₹1000` |
| `₹1000-₹2000` (Range) | `₹1,000-₹2,000` | `₹1000-₹2000` |
| `मेरा नंबर 9876543210 है।` (Phone) | `मेरा नंबर 9876543210 है।` | `मेरा नंबर 9876543210 है।` |
| `साल 1998 में जन्म हुआ।` (Year) | `साल 1998 में जन्म हुआ।` | `साल 1998 में जन्म हुआ।` |
| `समय 10:10 AM है।` (Time) | `समय 10:10 AM है।` | `समय 10:10 AM है।` |
| `तापमान 1000 डिग्री है।` (Measurement) | `तापमान 1000 डिग्री है।` | `तापमान 1000 डिग्री है।` |
| `COVID-19` (Identifier) | `COVID-19` | `COVID-19` |
| `10-12` (Numeric range) | `10-12` | `10-12` |

---

## 6. Test Suite and Quality Gate Execution Results

### 1. Focused Currency Regression Test Suite
**Command:** `.venv/bin/pytest tests/test_currency_formatting_postprocess.py`
```
tests/test_currency_formatting_postprocess.py ......................     [100%]
22 passed in 1.46s
src/indic_itn/postprocessing/currency_formatter.py: 100% statement coverage (83/83 statements)
```

### 2. Full Repository Test Suite
**Command:** `.venv/bin/pytest`
```
============================= test session starts ==============================
collected 1278 items

tests/test_code_mixing.py .............................................. [  3%]
tests/test_currency_formatting_postprocess.py ......................     [  5%]
...
1278 passed in 32.52s
Overall test coverage: 88%
Zero regressions across all existing suites.
```

### 3. Pre-Commit Hooks and Code Quality Gates
**Command:** `.venv/bin/pre-commit run --all-files`
```
trim trailing whitespace.................................................Passed
fix end of files.........................................................Passed
check yaml...............................................................Passed
check for added large files..............................................Passed
black....................................................................Passed
ruff.....................................................................Passed
ruff-format..............................................................Passed
mypy.....................................................................Passed
```

### 4. Whitespace and Git Diff Integrity
**Command:** `git diff --check`
```
(clean exit, 0 whitespace warnings)
```

---

## 7. Downstream Raw String Comparison Notice & Usage Recommendations

### Intentional Output Change Notice for Downstream Consumers
With currency formatting enabled by default:
- **What Changed:** Any downstream service, consumer, or automated test asserting exact raw string equality on normalized currency outputs will now receive canonical grouped numerals (e.g., `"₹1,000"` instead of `"₹1000"`, `"₹5,60,000"` instead of `"₹560000"`).
- **Why:** This directly fulfills the core voice-conversation requirement where spoken numbers like `"मुझे एक हज़ार रुपये चाहिए।"` must output `"मुझे ₹1,000 चाहिए।"`.
- **How to Opt Out:** Consumers or test pipelines requiring unformatted digits without commas can disable formatting by initializing normalizers with `PipelineConfig(format_currency=False)`:
  ```python
  from indic_itn import HindiITN, PipelineConfig

  itn = HindiITN(config=PipelineConfig(format_currency=False))
  assert itn.normalize("मुझे एक हज़ार रुपये चाहिए।") == "मुझे ₹1000 चाहिए।"
  ```

### Context-Free Plain Numbers
Standalone numbers without currency symbols, abbreviations, or currency words (e.g., `1000` in `मुझे 1000 चाहिए`) are intentionally not formatted as currency. This is by design to avoid falsely formatting years, counts, identifiers, OTPs, PIN codes, or measurements. If the application knows a bare number represents monetary value, it should prefix it with `₹` or invoke a dedicated numeric grouping helper.

### Multi-Currency Texts
If a single document contains both Indian Rupee amounts (`₹`) and foreign currency amounts (`$`), `currency_grouping="indian"` will format both with Indian grouping by default (e.g., `$1,00,00,000`). If international grouping is preferred, callers should configure `currency_grouping="international"`.

---

## 8. Final Status Conclusion

`PASS — DEFAULT-ON IMPLEMENTATION VERIFIED`
