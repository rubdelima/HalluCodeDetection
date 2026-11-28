"""Readers for ``data/processed``: legacy translation, identity keys, typed bundles; never writes."""
from __future__ import annotations

import csv
import json
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from hallucode.domain.candidates import CORRECT, Candidate, ReferenceOutcome, normalise_labels
from hallucode.storage import legacy

PARTS = ("original", "detection", "static", "feedback", "revision", "training")

class InputError(Exception):
    """Missing or malformed input; the message names the path (and line)."""
def read_jsonl(path: str | Path) -> Iterator[dict]:
    source = Path(path)
    if not source.is_file():
        raise InputError(f"{source}: no such file")
    with source.open(encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                raise InputError(f"{source}:{number}: invalid JSON ({exc.msg})") from exc

def candidate_key(task_id: str, generator: str) -> str:
    benchmark = "humaneval" if task_id.startswith("HumanEval") else "mbpp"
    return legacy.candidate_id(benchmark, task_id.rsplit("/", 1)[-1], generator)

def _levels(value: str) -> frozenset[str]:
    return normalise_labels(value.split("|")) if value else frozenset({CORRECT})

@dataclass(frozen=True)
class CandidateRow:
    candidate: Candidate
    reference: ReferenceOutcome

    @property
    def key(self) -> str: return self.candidate.candidate_id

    @property
    def labels(self) -> frozenset[str]: return self.reference.labels


@dataclass(frozen=True)
class SampleRow:
    sample_index: int
    task_id: str
    candidate_sha: str
    generator: str
    expected_levels: frozenset[str]
    judge_model: str

    @property
    def key(self) -> str: return candidate_key(self.task_id, self.generator)
@dataclass(frozen=True)
class DetectionRow:
    detector: str
    key: str
    labels: frozenset[str]
    valid: bool
    unknown: tuple[str, ...] = ()

@dataclass(frozen=True)
class StaticRow:
    tool: str
    key: str
    is_test: bool
    expected_runtime: bool
    expected_syntax: bool
    predicted_runtime: bool | None
    predicted_syntax: bool | None
    status: str
    elapsed_seconds: float
    diagnostics: tuple[str, ...]


@dataclass(frozen=True)
class FeedbackRow:
    detector: str
    key: str
    reference: frozenset[str]
    prediction: frozenset[str]
    correct: bool | None
    error: str | None


@dataclass(frozen=True)
class RevisionRecord:
    protocol: str
    model: str
    task_id: str
    rounds: int
    final_labels: frozenset[str]
    initial_labels: frozenset[str] | None = None

OriginalBundle = tuple[tuple[CandidateRow, ...], tuple[SampleRow, ...], dict[str, str]]
FeedbackBundle = tuple[tuple[FeedbackRow, ...], tuple[FeedbackRow, ...]]
RevisionBundle = tuple[tuple[RevisionRecord, ...], tuple[RevisionRecord, ...], tuple[RevisionRecord, ...]]

@dataclass(frozen=True)
class ProcessedInputs:
    root: Path
    original: OriginalBundle | None = None
    detection: tuple[DetectionRow, ...] | None = None
    static: tuple[StaticRow, ...] | None = None
    feedback: FeedbackBundle | None = None
    revision: RevisionBundle | None = None
    trials: tuple[dict, ...] | None = None
def load_original(root: Path) -> OriginalBundle:
    candidates = []
    for row in read_jsonl(root / "original/candidates.jsonl"):
        candidate = legacy.candidate_from_row(row)
        candidates.append(CandidateRow(candidate, legacy.reference_from_row(row)))
    samples = []
    for index, row in legacy.sample_map_from_csv(root / "original/sample_indices.csv").items():
        try:
            levels = _levels(row["expected_levels"])
        except ValueError as exc:
            raise InputError(f"{root}/original/sample_indices.csv: sample_index {index}: {exc}") from exc
        samples.append(SampleRow(index, row["task_id"], row["candidate_sha"], row["generator"], levels, row["judge_model"]))
    splits = json.loads((root / "original/task_splits.json").read_text(encoding="utf-8"))
    return tuple(candidates), tuple(samples), splits
def load_detection(root: Path) -> tuple[DetectionRow, ...]:
    sample_map = legacy.sample_map_from_csv(root / "original/sample_indices.csv")
    rows = []
    for record in read_jsonl(root / "detection/judgments.jsonl"):
        try:
            prediction = legacy.detection_from_row(record, sample_map)
        except KeyError as exc:
            raise InputError(f"{root}/detection/judgments.jsonl: {exc}") from exc
        except ValueError:
            sample = sample_map[int(record["sample_index"])]
            key = candidate_key(sample["task_id"], sample["generator"])
            judge = record.get("judge_response") or {}
            unknown = tuple(str(item.get("level", "")) for item in (judge.get("analysis") or {}).get("levels") or [])
            rows.append(DetectionRow(str(record["model_id"]), key, frozenset(), False, unknown))
            continue
        rows.append(DetectionRow(prediction.detector, prediction.candidate_id, prediction.labels, True))
    return tuple(rows)


def load_static(root: Path) -> tuple[StaticRow, ...]:
    rows = []
    for record in read_jsonl(root / "static/diagnostics.jsonl"):
        rows.append(StaticRow(
            tool=str(record["tool"]), key=str(record["sample_id"]), is_test=bool(record["is_test"]), expected_runtime=bool(record["expected_runtime"]),
            expected_syntax=bool(record["expected_syntax"]), predicted_runtime=record.get("predicted_runtime"),
            predicted_syntax=record.get("predicted_syntax"), status=str(record.get("status") or "ok"),
            elapsed_seconds=float(record.get("elapsed_seconds") or 0.0),
            diagnostics=tuple(str(item) for item in record.get("diagnostics") or [])))
    return tuple(rows)


def _feedback_rows(path: Path) -> tuple[FeedbackRow, ...]:
    rows = []
    for record in read_jsonl(path):
        rows.append(FeedbackRow(
            detector=str(record["model_id"]), key=str(record["sample_id"]),
            reference=normalise_labels(record.get("expected_levels") or [CORRECT]),
            prediction=normalise_labels(record.get("predicted_levels") or []),
            correct=record.get("correct"), error=record.get("error")))
    return tuple(rows)


def load_feedback(root: Path) -> FeedbackBundle:
    return _feedback_rows(root / "feedback/local.jsonl"), _feedback_rows(root / "feedback/hosted.jsonl")
def load_revision(root: Path) -> RevisionBundle:
    def records(name: str, protocol: str) -> tuple[RevisionRecord, ...]:
        return tuple(RevisionRecord(protocol, str(record["model"]), str(record["task_id"]),
                                    len(record.get("rounds") or []), legacy.reference_from_row(record).labels)
                     for record in read_jsonl(root / f"revision/{name}.jsonl"))

    with (root / "revision/initial_outcomes.csv").open(encoding="utf-8", newline="") as handle:
        outcomes = tuple(RevisionRecord(row["protocol"], row["model"], row["task_id"], 0,
                                        _levels(row["final_labels"]), _levels(row["initial_labels"]))
                         for row in csv.DictReader(handle))
    return records("single", "direct"), records("dual", "agentic"), outcomes


def load_processed(input_dir: str | Path, parts: tuple[str, ...] = ("original",)) -> ProcessedInputs:
    """Load only the requested bundles; ``parts`` decides exactly which files are decoded."""
    root = Path(input_dir)
    unknown = set(parts) - set(PARTS)
    if unknown:
        raise InputError(f"{root}: unknown parts {sorted(unknown)}")
    return ProcessedInputs(
        root=root,
        original=load_original(root) if "original" in parts else None,
        detection=load_detection(root) if "detection" in parts else None,
        static=load_static(root) if "static" in parts else None,
        feedback=load_feedback(root) if "feedback" in parts else None,
        revision=load_revision(root) if "revision" in parts else None,
        trials=tuple(read_jsonl(root / "training/trials.jsonl")) if "training" in parts else None,
    )
