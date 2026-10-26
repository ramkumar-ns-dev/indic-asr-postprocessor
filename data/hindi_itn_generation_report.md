# Hindi ITN Dataset Generation Report

**Generated on:** Python 3.11 / Indic-ITN Pipeline
**Random Seed:** 42
**Output Directory:** `data`

---

## 1. Executive Summary

| Metric | Count | Percentage |
|---|---|---|
| **Total Raw Candidates Generated** | 3000 | 100.0% |
| **Duplicate Candidates Purged** | 423 | 14.1% |
| **Unique Deduplicated Candidates** | 2577 | 100.0% (of unique) |
| **Verified Examples** | 2570 | 99.7% (of unique) |
| **Needs Review (Excluded)** | 7 | 0.3% (of unique) |
| **Training Split** | 1926 | 74.9% |
| **Validation Split** | 427 | 16.6% |
| **Test Split** | 217 | 8.4% |


---

## 2. Category Distribution (Verified Dataset)

| Normalization Category | Total Verified | Train | Validation | Test |
|---|---|---|---|---|
| `cardinal` | 289 | 115 | 167 | 7 |
| `currency` | 78 | 71 | 6 | 1 |
| `date` | 468 | 360 | 96 | 12 |
| `decimal` | 29 | 25 | 2 | 2 |
| `digit_sequence` | 179 | 104 | 35 | 40 |
| `duration` | 49 | 42 | 5 | 2 |
| `mixed_english` | 9 | 7 | 1 | 1 |
| `multi_entity` | 10 | 8 | 1 | 1 |
| `negative_unaltered` | 18 | 14 | 2 | 2 |
| `ordinal` | 50 | 42 | 3 | 5 |
| `otp` | 536 | 500 | 1 | 35 |
| `percentage` | 40 | 35 | 1 | 4 |
| `phone` | 709 | 508 | 102 | 99 |
| `time` | 106 | 95 | 5 | 6 |

---

## 3. Deduplication and Leakage-Prevention Methodology

1. **Exact-Match Deduplication:**
   Every candidate `(input_text, target_text)` was checked against a deterministic set. Redundant identical sentences were purged.

2. **Template Family Partitioning (Zero Test Leakage):**
   Instead of randomly shuffling sentences across splits, all templates were assigned a deterministic `family_id` (e.g. `cardinal_object_count`, `currency_spending_rupees`, `date_conference_schedule`, `time_baje_exact`, `phone_call_instruction`).
   Splits are formed by partitioning distinct family IDs. Consequently:
   - The test set sentences originate from template families completely absent from the training set.
   - Exact input string overlap between training and testing sets is **0.0%**.

---

## 4. Exclusion and Error Analysis (`hindi_itn_needs_review.csv`)

A total of **7** candidates were classified as requiring manual review and excluded from the verified training set.

| Reason for Review | Count | Description |
|---|---|---|
| `mismatch_normalizer_vs_target` | 3 | Flagged during verification check |
| `lexical_ambiguity_verb_vs_numeral` | 1 | Flagged during verification check |
| `unsupported_scale_multiplier` | 1 | Flagged during verification check |
| `detached_seconds_without_minute` | 1 | Flagged during verification check |
| `unhandled_fraction_vocabulary` | 1 | Flagged during verification check |

### Known Weaknesses & Edge Cases Documented:
1. **Verb vs. Numeral Ambiguity:** The Hindi word **"दो"** functions both as the cardinal numeral `2` and the imperative verb *"give"* (e.g. *"मुझे पुस्तक दो"*). The current normalizer converts *"दो"* to *"2"* in verb contexts.
2. **Unsupported High Scales:** Multipliers above करोड़ (such as **"अरब"** / **"खरब"**) are preserved as words or partially normalized.
3. **Detached Seconds:** Time expressions with seconds but omitting minutes (e.g. *"पांच बजकर चालीस सेकंड"*) can produce detached units.

---

## 5. Commands to Regenerate the Dataset

To regenerate this dataset with the exact seed and count:

```bash
# Default pilot generation (target ~3,000 examples)
.venv/bin/python scripts/generate_hindi_itn_dataset.py --target-count 3000 --seed 42 --output-dir data

# Scaled generation (e.g. 10,000 examples)
.venv/bin/python scripts/generate_hindi_itn_dataset.py --target-count 10000 --seed 42 --output-dir data
```

---

## 6. Sequence-to-Sequence Model Fine-Tuning Instructions

The generated CSV files (`data/hindi_itn_train.csv`, `data/hindi_itn_validation.csv`, `data/hindi_itn_test.csv`) are directly compatible with Hugging Face `datasets` and `transformers`.

### Loading with Hugging Face `datasets`:

```python
from datasets import load_dataset

data_files = {
    "train": "data/hindi_itn_train.csv",
    "validation": "data/hindi_itn_validation.csv",
    "test": "data/hindi_itn_test.csv"
}

dataset = load_dataset("csv", data_files=data_files)
print(dataset)
```

### Preprocessing for `google/mt5-small` or `google/byt5-small`:

For **`google/mt5-small`**:
We recommend prefixing the input with a task description prompt:
```python
prefix = "inverse text normalize hindi: "

def preprocess_function(examples, tokenizer, max_input_length=128, max_target_length=128):
    inputs = [prefix + text for text in examples["input_text"]]
    targets = examples["target_text"]

    model_inputs = tokenizer(inputs, max_length=max_input_length, truncation=True)
    labels = tokenizer(targets, max_length=max_target_length, truncation=True)
    model_inputs["labels"] = labels["input_ids"]
    return model_inputs
```

For **`google/byt5-small`**:
ByT5 operates directly on raw UTF-8 byte sequences without a sentencepiece subword vocabulary, making it exceptionally resilient to Devanagari character boundaries and mixed digits:
```python
prefix = "itn: "

def preprocess_byt5(examples, tokenizer, max_input_length=256, max_target_length=256):
    inputs = [prefix + text for text in examples["input_text"]]
    targets = examples["target_text"]

    model_inputs = tokenizer(inputs, max_length=max_input_length, truncation=True)
    labels = tokenizer(targets, max_length=max_target_length, truncation=True)
    model_inputs["labels"] = labels["input_ids"]
    return model_inputs
```

### Recommended Training Evaluation Metrics:
1. **Exact-Match Accuracy (EM):** String-level exact equality (`prediction.strip() == target.strip()`).
2. **Normalized Character Error Rate (CER) and Word Error Rate (WER):** To gauge character preservation accuracy outside of normalized numeric spans.
