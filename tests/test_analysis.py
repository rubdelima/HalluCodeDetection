"""Hand-computed tests for the analysis front; no packaged corpus is used."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import pytest

from analysis import bootstrap, cohorts, inputs, rq1, static


def _jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


def _candidate(task: str, model: str, level: str, code: str) -> dict:
    benchmark, benchmark_id = task.split("/")
    return {"benchmark": benchmark.lower(), "benchmark_id": int(benchmark_id), "task_id": task, "model": model,
            "code": code, "base_passed": level == "correct", "plus_passed": level == "correct", "tc_ok": 1,
            "tc_fail": 0, "exception_type": None, "failure_stage": None,
            "levels": [] if level == "correct" else [{"level_name": level, "evidences": []}]}


def _analysis(level: str) -> dict:
    return {"analysis": {"levels": [{"level": level, "explanation": ""}]}, "raw_response": "{}", "thoughts": ""}


CANDIDATES = [
    _candidate("HumanEval/1", "m1", "correct", "def f():\n    return 1\n"),
    _candidate("HumanEval/1", "m2", "functional", "def f():\n    return 2\n"),
    _candidate("HumanEval/2", "m1", "correct", "def f():\n    return 3\n"),
    _candidate("HumanEval/2", "m2", "runtime", "def f():\n    return 4\n"),
]
PREDICTIONS = {  # detector -> candidate key -> the three stored levels
    "det-a": {("HumanEval/1", "m1"): ["functional", "functional", "correct"],
              ("HumanEval/1", "m2"): ["correct", "correct", "functional"],
              ("HumanEval/2", "m1"): ["correct", "correct", "functional"],
              ("HumanEval/2", "m2"): ["runtime", "runtime", "correct"]},
    "det-b": {("HumanEval/1", "m1"): ["correct", "correct", "correct"],
              ("HumanEval/1", "m2"): ["functional", "functional", "functional"],
              ("HumanEval/2", "m1"): ["correct", "correct", "correct"],
              ("HumanEval/2", "m2"): ["runtime", "runtime", "runtime"]},
}


def _write_corpus(root: Path) -> None:
    _jsonl(root / "original/candidates.jsonl", CANDIDATES)
    (root / "original/task_splits.json").write_text(json.dumps(
        {"HumanEval/1": "test", "HumanEval/2": "test", "HumanEval/3": "train"}), encoding="utf-8")
    samples, detection = [], []
    index = 0
    for task, model, level in (("HumanEval/1", "m1", "correct"), ("HumanEval/1", "m2", "functional"),
                               ("HumanEval/2", "m1", "correct"), ("HumanEval/2", "m2", "runtime")):
        for judge_index, judge in enumerate(("j1", "j2", "j3")):
            samples.append({"sample_index": index, "task_id": task, "candidate_sha": f"sha-{task}-{model}",
                            "generator": model, "expected_levels": level, "judge_model": judge})
            for detector, predictions in PREDICTIONS.items():
                level_of_row = predictions[(task, model)][judge_index]
                detection.append({"model_id": detector, "kind": "test", "sample_index": index,
                                  "expected_levels": [level], "predicted_levels": [level_of_row],
                                  "correct": False, "judge_response": _analysis(level_of_row)})
            index += 1
    with (root / "original/sample_indices.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(samples[0]))
        writer.writeheader()
        writer.writerows(samples)
    _jsonl(root / "detection/judgments.jsonl", detection)
    diagnostics = []
    for tool, target in (("compile", "syntax"), ("pyright", "runtime")):
        for task, model, expected, predicted, status in (
                ("HumanEval/1", "m1", True, True, "ok"), ("HumanEval/1", "m2", True, False, "error"),
                ("HumanEval/2", "m1", True, True, "ok"), ("HumanEval/2", "m2", True, True, "ok")):
            diagnostics.append({
                "tool": tool, "tool_label": tool, "tool_version": "test", "sample_id": f"humaneval:{task[-1]}:{model}",
                "task_id": task, "is_test": task != "HumanEval/2", "expected_runtime": expected, "expected_syntax": expected,
                "predicted_runtime": predicted, "predicted_syntax": predicted, "diagnostics": [],
                "elapsed_seconds": 0.5 if status == "ok" else 9.0, "status": status})
    _jsonl(root / "static/diagnostics.jsonl", diagnostics)


def test_bootstrap_is_deterministic_and_task_clustered() -> None:
    values = np.array([1.0, 0.0, 1.0, 1.0])
    index = bootstrap.TaskIndex.of(["A", "A", "B", "B"])
    first = bootstrap.resample_ratio(values, np.ones(4), index, draws=25, seed=11)
    second = bootstrap.resample_ratio(values, np.ones(4), index, draws=25, seed=11)
    np.testing.assert_array_equal(first, second)
    assert not np.array_equal(first, bootstrap.resample_ratio(values, np.ones(4), index, draws=25, seed=12))
    counts = np.array([[1, 0], [0, 1], [1, 1], [2, 0]])  # explicit draws, hand-computed below
    drawn = bootstrap.resample_ratio(values, np.ones(4), index, counts=counts)
    np.testing.assert_allclose(drawn, [0.5, 1.0, 0.75, 0.5])  # A mean=.5, B mean=1.0
    assert (bootstrap.draw_counts(3, draws=10, seed=1).sum(axis=1) == 3).all()


def test_paired_delta_of_identical_arms_is_zero() -> None:
    arm = np.array([1.0, 0.0, 1.0, 1.0, 0.0])
    delta = bootstrap.paired_delta(arm, arm.copy(), bootstrap.TaskIndex.of(["A", "A", "B", "B", "C"]), draws=20, seed=5)
    assert np.all(delta == 0.0)


def test_cohorts_pair_by_identity_not_row_position() -> None:
    detection = []
    for detector, predictions in PREDICTIONS.items():
        for (task, model), levels in predictions.items():
            for level in levels:
                detection.append(inputs.DetectionRow(detector, f"humaneval:{task[-1]}:{model}", frozenset({level}), True))
    votes = cohorts.detector_votes(tuple(reversed(detection)))
    majority = votes["det-a"].per_label_majority()
    assert majority["humaneval:1:m1"] == frozenset({"functional"})
    assert majority["humaneval:1:m2"] == frozenset({"correct"})
    assert cohorts.paired_keys(votes["det-a"], votes["det-b"], sorted(majority)) == tuple(sorted(majority))
    mixed = cohorts.DetectorVotes("mixed", {"k": (
        inputs.DetectionRow("mixed", "k", frozenset({"functional"}), True),
        inputs.DetectionRow("mixed", "k", frozenset({"runtime"}), True),
        inputs.DetectionRow("mixed", "k", frozenset({"syntax"}), True))})
    assert mixed.per_label_majority()["k"] == frozenset()
    assert mixed.whole_set_majority()["k"] is None


def _feedback_fixture(root: Path) -> None:
    rows = []
    for detector in ("det-a", "det-b"):
        for task, model, level in (("HumanEval/1", "m1", "correct"), ("HumanEval/2", "m2", "runtime")):
            rows.append({"model_id": detector, "kind": "test", "sample_id": f"humaneval:{task[-1]}:{model}",
                         "benchmark": "humaneval", "benchmark_id": int(task[-1]), "task_id": task,
                         "response_model": model, "expected_levels": [level], "predicted_levels": ["correct"],
                         "correct": False, "tool_feedback": "{}", "judge_response": {}, "error": None})
    _jsonl(root / "feedback/local.jsonl", rows[-2:])
    _jsonl(root / "feedback/hosted.jsonl", rows[:2])


def test_feedback_pairs_join_on_candidate_and_detector(tmp_path: Path) -> None:
    _write_corpus(tmp_path)
    _feedback_fixture(tmp_path)
    bundle = inputs.load_processed(tmp_path, parts=("detection", "feedback"))
    votes = cohorts.detector_votes(bundle.detection)
    pairs = cohorts.feedback_pairs(bundle.feedback, votes)
    assert len(pairs) == 4
    for pair in pairs:
        expected = {"det-a": {"humaneval:1:m1": {"functional"}, "humaneval:2:m2": {"runtime"}},
                    "det-b": {"humaneval:1:m1": {"correct"}, "humaneval:2:m2": {"runtime"}}}
        assert pair.before == frozenset(expected[pair.detector][pair.key])


def test_rq1_and_static_end_to_end_on_synthetic_corpus(tmp_path: Path) -> None:
    root = tmp_path / "processed"
    _write_corpus(root)
    assert rq1.main(["--input", str(root), "--output", str(tmp_path / "rq1"), "--draws", "40", "--seed", "3"]) == 0
    with (tmp_path / "rq1" / "rq1_metrics.csv").open(encoding="utf-8", newline="") as handle:
        rows = {row["detector"]: row for row in csv.DictReader(handle)}
    assert rows["det-a"]["exact_accuracy"] == "0.5"  # two exact-set misses
    assert rows["det-b"]["exact_accuracy"] == "1.0"  # every collapsed set matches
    with (tmp_path / "rq1" / "rq1_validation.json").open(encoding="utf-8") as handle:
        report = json.load(handle)
    assert report["population"]["candidates"] == 4 and report["population"]["tasks"] == 2
    assert report["population"]["correct"] == 2 and report["population"]["error"] == 2

    assert static.main(["--input", str(root), "--output", str(tmp_path / "static"), "--draws", "40"]) == 0
    with (tmp_path / "static" / "static_recall.csv").open(encoding="utf-8", newline="") as handle:
        rows = {(row["tool"], row["scope"]): row for row in csv.DictReader(handle)}
    assert rows[("compile", "T")]["positives"] == "2" and rows[("compile", "T")]["detected"] == "1"
    assert rows[("compile", "T")]["recall"] == "0.5"
    assert rows[("pyright", "T")]["not_run"] == "1"  # error status is its own state, not a clean row
    assert rows[("pyright", "T")]["detected"] == "1"
    assert rows[("pyright", "G")]["mean_seconds_ok"] == "0.5"
