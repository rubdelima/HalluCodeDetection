"""Joins over the frozen persisted formats, order preserving.

Provenance (nothing is re-derived here):
``data/processed/original/tasks.jsonl``            benchmark task public view;
``data/processed/original/candidates.jsonl``       ``dataset_base.json`` rows: delivered
                                                   ``code`` + execution-derived ``levels``;
``data/processed/original/rationales.jsonl``       ``judge/dataset_judge.jsonl`` rows:
                                                   ``judge_model``/``response_model``;
``data/processed/original/evaluation_results.jsonl`` phase-4 rows keyed by ``sample_index``
                                                   (resolved by ``storage.legacy``);
``data/processed/original/task_splits.json``       ``task_id -> train|validation|test``.

Field translation lives in ``hallucode.storage.legacy`` so there is exactly one
translation layer; the functions below only join and filter.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Sequence
from pathlib import Path

from hallucode.domain.candidates import Candidate, CandidateRecord, ReferenceOutcome
from hallucode.domain.judgments import Rationale
from hallucode.domain.tasks import TaskSpec
from hallucode.storage.jsonl import read_jsonl


def _rows(path: str | Path | None) -> list[dict]:
    if path is None:
        return []
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(
            f"input file not found: {file_path}. Extract the packages first: "
            "mkdir -p data/processed && for f in data/raw/*.tar.gz; do tar -xzf \"$f\" -C data/processed; done"
        )
    return list(read_jsonl(file_path, allow_incomplete_tail=True))


def load_public_tasks(data) -> dict[str, TaskSpec]:
    """Task id -> public view, in file order."""
    from hallucode.storage.legacy import task_spec_from_row

    tasks: dict[str, TaskSpec] = {}
    for row in _rows(data.tasks_file):
        spec = task_spec_from_row(row)
        tasks.setdefault(spec.task_id, spec)
    return tasks


def load_task_splits(data) -> dict[str, str]:
    """Read the frozen split map; an absent file yields an empty map."""
    path = Path(data.splits_file)
    if not path.exists():
        return {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, dict) and isinstance(payload.get("splits"), dict):
        payload = payload["splits"]
    if not isinstance(payload, dict):
        raise TypeError(f"{path}: expected a task_id -> split object")
    return {str(task_id): str(split) for task_id, split in payload.items()}


def _record_from_row(row: dict) -> CandidateRecord:
    """Frozen ``dataset_base.json`` rows, or the compact rows written by this repo."""
    from hallucode.storage.legacy import candidate_from_row, reference_from_row

    if "levels" in row:
        candidate = candidate_from_row(row)
        reference = reference_from_row(row)
        return CandidateRecord(candidate=candidate, delivered_code=candidate.response, reference=reference, extra={})
    nested = row.get("reference") or {}
    benchmark = str(row.get("benchmark") or ("humaneval" if str(row.get("task_id", "")).startswith("HumanEval") else "mbpp"))
    candidate = Candidate(
        candidate_id=str(row["candidate_id"]),
        task_id=str(row["task_id"]),
        benchmark=benchmark,
        generator=str(row.get("generator") or row.get("model") or "unknown"),
        response=str(row.get("response") or row.get("delivered_code") or ""),
        response_index=int(row.get("response_index") or 0),
        condition=str(row.get("condition") or "original"),
    )
    reference = ReferenceOutcome(
        labels=frozenset(str(label) for label in (nested.get("labels") or row.get("labels") or ())),
        base_passed=bool(nested.get("base_passed", row.get("base_passed", False))),
        plus_passed=bool(nested.get("plus_passed", row.get("plus_passed", False))),
        tc_ok=int(nested.get("tc_ok", row.get("tc_ok", 0)) or 0),
        tc_fail=int(nested.get("tc_fail", row.get("tc_fail", 0)) or 0),
        exception_type=nested.get("exception_type", row.get("exception_type")),
        failure_stage=nested.get("failure_stage", row.get("failure_stage")),
        evidences=tuple(str(text) for text in (nested.get("evidences") or row.get("evidences") or ())),
    )
    return CandidateRecord(
        candidate=candidate,
        delivered_code=str(row.get("delivered_code") or candidate.response),
        reference=reference,
        extra={"status": row.get("status", "ok")},
    )


def load_candidate_records(data) -> list[CandidateRecord]:
    """Candidate rows plus their execution-derived reference, preserving file order."""
    splits = load_task_splits(data)
    records: list[CandidateRecord] = []
    for row in _rows(data.candidates_file):
        record = _record_from_row(row)
        split = splits.get(record.candidate.task_id)
        records.append(
            CandidateRecord(
                candidate=record.candidate,
                delivered_code=record.delivered_code,
                reference=record.reference,
                extra={**record.extra, "split": split},
            )
        )
    return records


def load_rationales(data) -> list[Rationale]:
    """Teacher explanations, preserving file order."""
    from hallucode.storage.legacy import rationale_from_row

    return [rationale_from_row(row) for row in _rows(data.rationales_file)]


def load_sample_map(data) -> dict[int, dict]:
    """Legacy ``sample_index`` -> candidate fields (see ``datasets.views``)."""
    from hallucode.storage.legacy import sample_map_from_csv

    path = Path(data.sample_indices_file)
    return sample_map_from_csv(path) if path.exists() else {}


def select_split(records: Sequence[CandidateRecord], splits: dict[str, str], split: str) -> list[CandidateRecord]:
    """Filter by frozen split; ``all`` returns every record unchanged."""
    if split == "all":
        return list(records)
    if split not in {"train", "validation", "test"}:
        raise ValueError(f"unknown split {split!r}")
    return [record for record in records if splits.get(record.candidate.task_id) == split]


def group_by_task(records: Iterable[CandidateRecord]) -> dict[str, list[CandidateRecord]]:
    """Task id -> records, preserving the original order inside each task."""
    grouped: dict[str, list[CandidateRecord]] = {}
    for record in records:
        grouped.setdefault(record.candidate.task_id, []).append(record)
    return grouped
