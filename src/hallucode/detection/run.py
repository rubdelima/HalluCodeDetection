"""Detector service plus the resumable batch used by plain and feedback conditions."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

from hallucode.detection.requests import build_request, condition_name
from hallucode.domain.candidates import Candidate, ReferenceOutcome, normalise_labels
from hallucode.domain.diagnostics import StaticFeedback
from hallucode.domain.judgments import (
    STATUS_BACKEND_ERROR,
    STATUS_EMPTY_RESPONSE,
    Prediction,
)
from hallucode.domain.tasks import TaskSpec
from hallucode.parsing.judgments import parse_prediction
from hallucode.providers.protocol import BackendError, ChatBackend
from hallucode.storage.jsonl import JsonlWriter
from hallucode.storage.resume import completed_keys, effective_records, repair_interrupted_tail


@dataclass
class DetectionService:
    """Shared executor; `feedback=None` is the plain condition."""

    backend: ChatBackend
    detector_id: str
    temperature: float = 0.0
    max_tokens: int = 1024
    context_tokens: int | None = None
    attempts: int = 3
    backoff_seconds: float = 1.0

    def predict(
        self,
        task: TaskSpec,
        candidate: Candidate,
        feedback: StaticFeedback | None = None,
        response_index: int | None = None,
    ) -> Prediction:
        request = build_request(
            task,
            candidate.response,
            feedback,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            context_tokens=self.context_tokens,
        )
        try:
            from hallucode.runtime.retry import call_with_retry

            response = call_with_retry(
                lambda: self.backend.generate(request),
                attempts=self.attempts,
                backoff_seconds=self.backoff_seconds,
            )
        except BackendError as exc:
            return Prediction(
                detector=self.detector_id,
                candidate_id=candidate.candidate_id,
                task_id=candidate.task_id,
                response_index=candidate.response_index if response_index is None else response_index,
                status=STATUS_BACKEND_ERROR,
                raw_response=str(exc),
                condition=condition_name(feedback),
            )
        if not response.text.strip():
            return Prediction(
                detector=self.detector_id,
                candidate_id=candidate.candidate_id,
                task_id=candidate.task_id,
                response_index=candidate.response_index if response_index is None else response_index,
                status=STATUS_EMPTY_RESPONSE,
                raw_response=response.text,
                condition=condition_name(feedback),
            )
        labels, explanation, status = parse_prediction(response.text)
        return Prediction(
            detector=self.detector_id,
            candidate_id=candidate.candidate_id,
            task_id=candidate.task_id,
            response_index=candidate.response_index if response_index is None else response_index,
            labels=labels,
            status=status,
            explanation=explanation,
            raw_response=response.text,
            condition=condition_name(feedback),
        )


def row_key(record: dict) -> tuple:
    return (
        record.get("detector"),
        record.get("candidate_id"),
        record.get("response_index", 0),
        record.get("condition", "plain"),
    )


def to_row(prediction: Prediction, reference: ReferenceOutcome) -> dict:
    return {
        "detector": prediction.detector,
        "candidate_id": prediction.candidate_id,
        "task_id": prediction.task_id,
        "response_index": prediction.response_index,
        "condition": prediction.condition,
        "predicted_labels": sorted(prediction.labels),
        "labels": sorted(prediction.labels),
        "reference_labels": sorted(reference.labels),
        "status": prediction.status,
        "explanation": prediction.explanation or "",
        "raw_response": (prediction.raw_response or "")[:8000],
    }


def run_detection(
    service: DetectionService,
    items: Sequence[tuple[Candidate, TaskSpec, ReferenceOutcome]],
    session,
    *,
    output_path: str | Path,
    responses_per_candidate: int = 1,
    feedback_for=None,
    resume: bool = True,
    only_errors: bool = False,
) -> dict:
    """One call per (candidate, response index, condition); completed keys are reused."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if resume:
        repair_interrupted_tail(path)
    done = completed_keys(path, row_key) if resume and path.exists() else set()
    counts = {"rows": 0, "skipped": 0, "failures": 0, "scored": 0}
    writer = JsonlWriter(path)
    try:
        for candidate, task, reference in items:
            if only_errors and not reference.has_error:
                continue
            feedback = feedback_for(candidate, task) if feedback_for else None
            for index in range(responses_per_candidate):
                key = (service.detector_id, candidate.candidate_id, index, condition_name(feedback))
                if key in done:
                    counts["skipped"] += 1
                    continue
                prediction = service.predict(task, candidate, feedback, response_index=index)
                writer.write(to_row(prediction, reference))
                counts["rows"] += 1
                counts["scored"] += 1
                if prediction.status != "ok":
                    counts["failures"] += 1
                    session.emit("sample_failed", detector=service.detector_id,
                                 candidate_id=candidate.candidate_id, kind=prediction.status)
                else:
                    session.emit("record_saved", detector=service.detector_id,
                                 candidate_id=candidate.candidate_id, status=prediction.status)
                session.pump()
    finally:
        writer.close()
    return counts


def summarise(path: str | Path, detector_id: str, condition: str = "plain") -> dict:
    """Metrics from the persisted rows, latest version per key, never from memory."""
    rows = [
        row
        for row in effective_records(_safe_rows(path), row_key).values()
        if row.get("detector") == detector_id and row.get("condition") == condition
    ]
    valid = [row for row in rows if row.get("status") == "ok"]
    predictions = [normalise_labels(row.get("predicted_labels", [])) for row in valid]
    references = [normalise_labels(row.get("reference_labels", [])) for row in valid]
    from hallucode.metrics.multilabel import evaluate

    report = evaluate(references, predictions) if valid else None
    return {
        "detector": detector_id,
        "condition": condition,
        "rows": len(rows),
        "scored": len(valid),
        "failed": len(rows) - len(valid),
        "exact_set_accuracy": report.exact_set_accuracy if report else None,
        "macro_f1": report.macro_f1() if report else None,
        "recalls": report.recalls() if report else {},
    }


def _safe_rows(path: str | Path) -> Iterable[dict]:
    from hallucode.storage.jsonl import read_jsonl

    file_path = Path(path)
    if not file_path.exists():
        return []
    return read_jsonl(file_path, allow_incomplete_tail=True)
