"""Unit tests for the Hindi ITN synthetic dataset generator and leakage-free splitting."""

import csv
from pathlib import Path

from indic_itn import HindiITN

from scripts.generate_hindi_itn_dataset import (
    Example,
    deduplicate_examples,
    generate_candidate_pool,
    run_csv_integrity_checks,
    split_by_family,
    validate_examples,
    write_dataset_csv,
)


def test_candidate_generation_covers_categories() -> None:
    """Verify candidate pool generation produces instances across all categories."""
    candidates = generate_candidate_pool(target_count=500, seed=42)
    assert len(candidates) >= 500

    observed_cats = {ex.category for ex in candidates}
    for cat in [
        "cardinal",
        "digit_sequence",
        "currency",
        "date",
        "time",
        "duration",
        "decimal",
        "percentage",
        "phone",
        "otp",
        "ordinal",
        "mixed_english",
        "multi_entity",
        "negative_unaltered",
    ]:
        assert (
            cat in observed_cats
        ), f"Category '{cat}' missing from generated candidate pool"


def test_deduplication_removes_identical_pairs() -> None:
    """Verify deduplication purges duplicate input-target pairs deterministically."""
    ex1 = Example("एक", "1", "cardinal", "fam1", "test")
    ex2 = Example("एक", "1", "cardinal", "fam1", "test")
    ex3 = Example("दो", "2", "cardinal", "fam1", "test")

    deduped = deduplicate_examples([ex1, ex2, ex3])
    assert len(deduped) == 2
    assert deduped[0].input_text == "एक"
    assert deduped[1].input_text == "दो"


def test_validation_logic() -> None:
    """Verify validation separates matching candidates from mismatches."""
    normalizer = HindiITN()

    valid_ex = Example(
        input_text="दो सौ रुपये",
        target_text="₹200",
        category="currency",
        family_id="fam1",
        source="test",
    )
    # Intentionally mismatched target to test failure routing
    invalid_ex = Example(
        input_text="दो सौ रुपये",
        target_text="₹999",
        category="currency",
        family_id="fam2",
        source="test",
    )

    verified, needs_review = validate_examples([valid_ex, invalid_ex], normalizer)

    assert len(verified) == 1
    assert verified[0].target_text == "₹200"
    assert verified[0].verification_status == "verified"

    assert len(needs_review) == 1
    assert needs_review[0].target_text == "₹999"
    assert needs_review[0].verification_status == "needs_review"
    assert needs_review[0].reason_for_review == "mismatch_normalizer_vs_target"


def test_split_by_family_zero_leakage() -> None:
    """Verify splitting partitions strictly by family_id with zero test leakage."""
    examples = [
        Example(f"text {i}", f"tgt {i}", "cat1", f"fam_{i % 5}", "test")
        for i in range(50)
    ]

    train, val, test = split_by_family(examples, ratios=(0.8, 0.1, 0.1), seed=42)

    assert len(train) > 0
    assert len(val) > 0
    assert len(test) > 0

    train_fams = {ex.family_id for ex in train}
    test_fams = {ex.family_id for ex in test}

    # Strict zero leakage assertion: no family in test can be in train
    overlap = train_fams & test_fams
    assert (
        len(overlap) == 0
    ), f"Family leakage detected between train and test: {overlap}"

    # Also input text overlap must be zero
    train_inputs = {ex.input_text for ex in train}
    test_inputs = {ex.input_text for ex in test}
    text_overlap = train_inputs & test_inputs
    assert len(text_overlap) == 0, f"Input text leakage detected: {text_overlap}"


def test_csv_generation_and_integrity(tmp_path: Path) -> None:
    """Verify written CSV files match expected format, headers, and pass integrity checks."""
    train_ex = [
        Example(
            "दो सौ रुपये", "₹200", "currency", "fam_curr", "synth", "verified", "₹200"
        )
    ]
    val_ex = [
        Example(
            "तीन सौ रुपये", "₹300", "currency", "fam_val", "synth", "verified", "₹300"
        )
    ]
    test_ex = [
        Example(
            "चार सौ रुपये", "₹400", "currency", "fam_test", "synth", "verified", "₹400"
        )
    ]
    review_ex = [
        Example(
            "अज्ञात",
            "अज्ञात",
            "cardinal",
            "fam_rev",
            "synth",
            "needs_review",
            "अज्ञात",
            "manual_flag",
        )
    ]

    train_csv = tmp_path / "hindi_itn_train.csv"
    val_csv = tmp_path / "hindi_itn_validation.csv"
    test_csv = tmp_path / "hindi_itn_test.csv"
    review_csv = tmp_path / "hindi_itn_needs_review.csv"

    write_dataset_csv(train_csv, train_ex)
    write_dataset_csv(val_csv, val_ex)
    write_dataset_csv(test_csv, test_ex)
    write_dataset_csv(review_csv, review_ex, is_review=True)

    # Run integrity checks
    run_csv_integrity_checks(train_csv, val_csv, test_csv, review_csv)

    # Verify column headers in train CSV
    with open(train_csv, encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader)
        assert headers == [
            "input_text",
            "target_text",
            "category",
            "source",
            "verification_status",
            "normalizer_output",
        ]

    # Verify column headers in review CSV
    with open(review_csv, encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader)
        assert headers == [
            "input_text",
            "candidate_output",
            "expected_output",
            "category",
            "reason_for_review",
            "verification_status",
        ]
