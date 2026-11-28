"""Translation of the frozen historical formats into the new domain values.

The packaged files in ``data/raw`` keep their historical field names on purpose;
only the new outputs use the compact schema. Every translation happens here.
"""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path

from hallucode.domain.candidates import CORRECT, Candidate, ReferenceOutcome, normalise_labels
from hallucode.domain.judgments import STATUS_OK, Explanation, Prediction, Rationale
from hallucode.domain.tasks import BODY, FULL, TaskSpec


def candidate_id(benchmark: str, benchmark_id: int | str, generator: str, index: int = 0) -> str:
    """Historical identity ``benchmark:benchmark_id:model`` plus an explicit response index."""
    base = f"{benchmark}:{benchmark_id}:{generator}"
    return base if index == 0 else f"{base}#{index}"


def task_id_of(benchmark: str, benchmark_id: int | str) -> str:
    prefix = "HumanEval" if benchmark == "humaneval" else "Mbpp"
    return f"{prefix}/{benchmark_id}"


def task_spec_from_row(row: dict) -> TaskSpec:
    return TaskSpec(
        task_id=str(row["task_id"]),
        benchmark=str(row["benchmark"]),
        prompt=str(row.get("prompt", "")),
        entry_point=str(row.get("entry_point", "")),
        signature=str(row.get("signature", "")),
        completion_mode=str(row.get("completion_mode") or BODY),
    )


def levels_of(row: dict) -> list[str]:
    return [str(item.get("level_name", item.get("level", ""))) for item in row.get("levels") or []]


def reference_from_row(row: dict) -> ReferenceOutcome:
    """dataset_base.json row -> execution-derived labels (Correct is exclusive of errors)."""
    labels = normalise_labels(levels_of(row)) if levels_of(row) else frozenset({CORRECT})
    evidences: list[str] = []
    for item in row.get("levels") or []:
        evidences.extend(str(text) for text in item.get("evidences") or [])
    return ReferenceOutcome(
        labels=labels,
        base_passed=bool(row.get("base_passed")),
        plus_passed=bool(row.get("plus_passed")),
        tc_ok=int(row.get("tc_ok") or 0),
        tc_fail=int(row.get("tc_fail") or 0),
        exception_type=row.get("exception_type"),
        failure_stage=row.get("failure_stage"),
        evidences=tuple(evidences),
    )


def candidate_from_row(row: dict, *, condition: str = "original", index: int = 0) -> Candidate:
    benchmark = str(row.get("benchmark") or ("humaneval" if str(row.get("task_id", "")).startswith("HumanEval") else "mbpp"))
    benchmark_id = row.get("benchmark_id", str(row.get("task_id", "0")).rsplit("/", 1)[-1])
    generator = str(row.get("model") or row.get("response_model") or row.get("generator") or "unknown")
    return Candidate(
        candidate_id=candidate_id(benchmark, benchmark_id, generator, index),
        task_id=str(row.get("task_id") or task_id_of(benchmark, benchmark_id)),
        benchmark=benchmark,
        generator=generator,
        response=str(row.get("code") or row.get("response") or ""),
        response_index=int(row.get("response_index") or index),
        condition=condition,
    )


def primary_label(row: dict) -> str:
    """Historical primary label: first level name, ``correct`` when explicit and empty."""
    levels = levels_of(row)
    return levels[0] if levels else CORRECT


def rationale_from_row(row: dict) -> Rationale:
    """judge/dataset_judge.jsonl row -> teacher supervision record."""
    benchmark = str(row.get("benchmark") or "humaneval")
    generator = str(row.get("response_model") or row.get("model") or "unknown")
    explanations = tuple(
        Explanation(level=str(item.get("level", "")), explanation=str(item.get("explanation", "")))
        for item in row.get("explanations") or []
    )
    labels = frozenset(item.level for item in explanations if item.level)
    return Rationale(
        candidate_id=candidate_id(benchmark, row.get("benchmark_id", 0), generator),
        teacher=str(row.get("judge_model") or "unknown"),
        labels=labels or frozenset({CORRECT}),
        explanations=explanations,
        status=str(row.get("status") or STATUS_OK),
        raw_response=row.get("raw_response"),
        fallback=bool(row.get("fallback")),
    )


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def sample_map_from_csv(path: str | Path) -> dict[int, dict]:
    """sample_index -> {task_id, candidate_sha, generator, expected_levels}."""
    mapping: dict[int, dict] = {}
    with Path(path).open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            mapping[int(row["sample_index"])] = row
    return mapping


def detection_from_row(row: dict, sample_map: dict[int, dict]) -> Prediction:
    """evaluation_results.jsonl row -> Prediction, resolving the legacy sample_index."""
    sample = sample_map.get(int(row.get("sample_index", -1)))
    if sample is None:
        raise KeyError(f"sample_index {row.get('sample_index')} has no candidate mapping")
    task_id = sample["task_id"]
    benchmark = "humaneval" if task_id.startswith("HumanEval") else "mbpp"
    cid = candidate_id(benchmark, task_id.rsplit("/", 1)[-1], sample["generator"])
    judge = row.get("judge_response") or {}
    analysis = judge.get("analysis") or {}
    levels = [str(item.get("level", "")) for item in analysis.get("levels") or []]
    return Prediction(
        detector=str(row.get("model_id") or row.get("detector") or "unknown"),
        candidate_id=cid,
        task_id=task_id,
        response_index=0,
        labels=normalise_labels(levels),
        status=str(row.get("status") or STATUS_OK),
        explanation="; ".join(str(item.get("explanation", "")) for item in analysis.get("levels") or []),
        raw_response=judge.get("raw_response"),
        condition="plain",
    )


__all__ = [
    "BODY",
    "FULL",
    "candidate_from_row",
    "candidate_id",
    "detection_from_row",
    "levels_of",
    "primary_label",
    "rationale_from_row",
    "reference_from_row",
    "sample_map_from_csv",
    "sha1",
    "task_id_of",
    "task_spec_from_row",
]
