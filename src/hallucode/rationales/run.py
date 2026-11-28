"""Resumable teacher rationales: candidate + execution reference -> explanation.

The teacher is not the oracle: its labels never replace the execution-derived
reference, and the explanation is supervision only. Rationales are therefore
written to their own file and are never returned to a detector prompt. A
response that cannot be parsed is still persisted: `status` records the parse
outcome and `fallback` marks the historical primary-label path, where the caller
attaches the reference primary label instead of inventing a JSON judgement.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

from hallucode.domain.candidates import ERROR_LABELS, ReferenceOutcome
from hallucode.domain.judgments import STATUS_OK
from hallucode.domain.tasks import TaskSpec
from hallucode.providers.protocol import BackendError, ChatRequest
from hallucode.storage.jsonl import JsonlWriter
from hallucode.storage.resume import completed_keys, repair_interrupted_tail

PRIMARY_ORDER = ("runtime", "functional", "syntax", "correct")


def row_key(record: dict) -> tuple:
    """Resume identity: one explanation per candidate and teacher."""
    return (record.get("candidate_id"), record.get("teacher"))


def primary_label(reference: ReferenceOutcome) -> str:
    """Historical primary label: runtime before functional before syntax before correct."""
    for label in PRIMARY_ORDER:
        if label in reference.labels:
            return label
    return "correct"


def to_row(record, teacher: str, raw: str, labels, explanations, *, status: str, fallback: bool) -> dict:
    """Persist the teacher answer with its parse status and fallback flag."""
    return {
        "candidate_id": record.candidate.candidate_id,
        "task_id": record.candidate.task_id,
        "generator": record.candidate.generator,
        "teacher": teacher,
        "response_index": record.candidate.response_index,
        "status": status,
        "fallback": bool(fallback),
        "labels": sorted(labels),
        "explanations": [{"level": item.level, "explanation": item.explanation} for item in explanations],
        "raw_response": (raw or "")[:8000],
        "reference_labels": sorted(record.reference.labels),
        "has_reference_error": bool(record.reference.labels & set(ERROR_LABELS)),
    }


def _defaults() -> tuple[Callable, Callable]:
    from hallucode.parsing.judgments import parse_rationale
    from hallucode.prompts.rationales import rationale_messages

    return rationale_messages, parse_rationale


def _default_factory(config) -> Callable:
    from hallucode.providers.registry import build_backend

    project_root = config.project.root or Path.cwd()

    def factory(teacher: str):
        return build_backend(
            teacher,
            config.models,
            project_root=project_root,
            temperature=config.rationales.temperature,
            max_tokens=config.rationales.max_tokens,
        )

    return factory


def run_rationales(
    config, records: Sequence, tasks: Mapping[str, TaskSpec], teachers: Sequence[str], session,
    resume: bool = True, *, backend_factory: Callable | None = None, closer: Callable | None = None,
    prompt_builder: Callable | None = None, parser: Callable | None = None,
    output_path: str | Path | None = None, limit: int | None = None,
) -> dict:
    """Ask each teacher about each candidate; completed (candidate, teacher) keys are reused."""
    items = list(records)
    if limit:
        items = items[:limit]
    if not items:
        raise RuntimeError("no candidate selected for rationales")
    defaults = _defaults()
    build_messages = prompt_builder or defaults[0]
    parse = parser or defaults[1]
    factory = backend_factory or _default_factory(config)
    close = closer or (lambda backend: backend.close())
    path = Path(output_path) if output_path else Path(session.output_dir) / "results.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    if resume:
        repair_interrupted_tail(path)
    done = completed_keys(path, row_key) if resume and path.exists() else set()
    counters: dict[str, int] = {"rows": 0, "skipped": 0, "failures": 0, "fallbacks": 0}
    writer = JsonlWriter(path)
    try:
        for teacher in teachers:
            backend = factory(teacher)
            try:
                for record in items:
                    key = (record.candidate.candidate_id, str(teacher))
                    if key in done:
                        counters["skipped"] += 1
                        continue
                    task = tasks.get(record.candidate.task_id)
                    if task is None:
                        session.emit("sample_failed", teacher=teacher,
                                     candidate_id=record.candidate.candidate_id, reason="missing_task")
                        counters["failures"] += 1
                        continue
                    session.emit("request_started", model=teacher, candidate_id=record.candidate.candidate_id)
                    try:
                        request = ChatRequest.of(
                            build_messages(task, record.delivered_code, record.reference),
                            temperature=config.rationales.temperature,
                            max_tokens=config.rationales.max_tokens,
                        )
                        raw = backend.generate(request).text or ""
                    except BackendError as exc:
                        writer.write(to_row(record, str(teacher), str(exc), frozenset(), (),
                                            status="backend_error", fallback=False))
                        counters["failures"] += 1
                        session.emit("sample_failed", teacher=teacher,
                                     candidate_id=record.candidate.candidate_id, reason=f"backend_error: {exc}"[:120])
                        session.pump()
                        continue
                    labels, explanations, status, fallback = parse(raw)
                    if fallback:
                        labels = frozenset({primary_label(record.reference)})
                        counters["fallbacks"] += 1
                    writer.write(to_row(record, str(teacher), raw, labels, explanations,
                                        status=status, fallback=fallback))
                    counters["rows"] += 1
                    if status == STATUS_OK:
                        session.emit("record_saved", model=teacher, candidate_id=record.candidate.candidate_id,
                                     status=status)
                    else:
                        counters["failures"] += 1
                        session.emit("sample_failed", teacher=teacher,
                                     candidate_id=record.candidate.candidate_id, reason=status)
                    session.pump()
            finally:
                close(backend)
    finally:
        writer.close()
    return {**counters, "teachers": list(teachers)}


def run(config, args, session) -> int:
    """CLI entry point: load candidates/tasks, then delegate to `run_rationales`."""
    from hallucode.datasets.records import load_candidate_records, load_public_tasks

    try:
        teachers = tuple(getattr(args, "models", ()) or getattr(args, "model", ()) or config.model_ids)
        if not teachers:
            raise RuntimeError("no teacher model selected")
        tasks = load_public_tasks(config.data)
        records = load_candidate_records(config.data)
        limit = getattr(args, "limit", None) or config.rationales.candidate_limit
        counts = run_rationales(config, records, tasks, teachers, session, limit=limit)
    except (RuntimeError, OSError) as exc:
        session.logger("rationales").error("rationales failed: %s", exc)
        return 1
    session.logger("rationales").info("rationales finished: %s", counts)
    return 0
