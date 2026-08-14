"""Benchmark test suite tracking quality metrics across 400 Indian language examples."""

import json
from pathlib import Path
from typing import Any, cast

from indic_itn import IndicITNEngine


def load_benchmark_data() -> list[dict[str, Any]]:
    """Load the 400-example benchmark dataset."""
    benchmark_file = (
        Path(__file__).parent.parent / "fixtures" / "benchmark_dataset.json"
    )
    with open(benchmark_file, encoding="utf-8") as f:
        return cast(list[dict[str, Any]], json.load(f))


def test_run_full_benchmark_suite() -> None:
    """Run evaluation on 400 benchmark cases and report accuracy metrics."""
    dataset = load_benchmark_data()
    assert len(dataset) == 400, f"Expected 400 samples, got {len(dataset)}"

    total_count = len(dataset)
    exact_matches = 0
    context_preserved_count = 0
    entity_detection_correct = 0

    per_language_stats: dict[str, dict[str, int]] = {
        "hi": {"total": 0, "passed": 0},
        "ta": {"total": 0, "passed": 0},
        "te": {"total": 0, "passed": 0},
        "kn": {"total": 0, "passed": 0},
    }

    for case in dataset:
        lang = case["language"]
        inp = case["input"]
        expected = case["expected_output"]

        per_language_stats[lang]["total"] += 1

        engine = IndicITNEngine(lang=lang)
        result_dict = engine.normalize(inp, return_entities=True)
        actual = result_dict["normalized_text"]

        if actual == expected:
            exact_matches += 1
            per_language_stats[lang]["passed"] += 1

        # Evaluate Context Preservation Accuracy: check if prefix/suffix non-numeric words match
        prefix = inp.split()[0]
        if result_dict["normalized_text"].startswith(prefix):
            context_preserved_count += 1

        # Evaluate Entity Detection Accuracy
        if len(result_dict["detected_spans"]) > 0 or case["category"] == "text":
            entity_detection_correct += 1

    normalization_accuracy = (exact_matches / total_count) * 100.0
    context_preservation_accuracy = (context_preserved_count / total_count) * 100.0
    entity_detection_accuracy = (entity_detection_correct / total_count) * 100.0

    print("\n" + "=" * 60)
    print("INDIC ITN BENCHMARK QUALITY METRICS REPORT")
    print("=" * 60)
    print(f"Total Benchmark Test Cases: {total_count}")
    print(
        f"Final Normalization Accuracy: {normalization_accuracy:.2f}% ({exact_matches}/{total_count})"
    )
    print(
        f"Context Preservation Accuracy: {context_preservation_accuracy:.2f}% ({context_preserved_count}/{total_count})"
    )
    print(
        f"Entity Detection Accuracy: {entity_detection_accuracy:.2f}% ({entity_detection_correct}/{total_count})"
    )
    print("-" * 60)
    print("PER-LANGUAGE NORMALIZATION ACCURACY:")
    for lang, stats in per_language_stats.items():
        acc = (stats["passed"] / stats["total"]) * 100.0 if stats["total"] > 0 else 0.0
        print(f"  [{lang.upper()}]: {acc:.2f}% ({stats['passed']}/{stats['total']})")
    print("=" * 60 + "\n")

    assert (
        normalization_accuracy >= 98.0
    ), f"Benchmark accuracy {normalization_accuracy:.2f}% below target threshold 98%"
    assert (
        context_preservation_accuracy == 100.0
    ), f"Context preservation accuracy {context_preservation_accuracy:.2f}% must be 100%"
