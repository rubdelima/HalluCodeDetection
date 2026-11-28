"""CLI composition for the plain detector and the static-feedback condition."""

from __future__ import annotations

from pathlib import Path

from hallucode.detection.run import DetectionService, run_detection, summarise
from hallucode.storage.jsonl import write_json_atomic
from hallucode.storage.resume import require_compatible


def _stamp(config, models: tuple[str, ...], responses: int, with_feedback: bool) -> dict:
    return {
        "command": "feedback" if with_feedback else "detect",
        "models": list(models),
        "split": config.detection.split,
        "responses_per_candidate": responses,
        "temperature": config.detection.temperature,
        "with_feedback": with_feedback,
        "tools": list(config.tools.enabled),
    }


def _load(config, options):
    from hallucode.datasets.records import load_candidate_records, load_public_tasks, load_task_splits, select_split

    tasks = load_public_tasks(config.data)
    records = load_candidate_records(config.data)
    splits = load_task_splits(config.data)
    selected = select_split(records, splits, config.detection.split)
    if config.detection.only_errors:
        selected = [record for record in selected if record.reference.has_error]
    if options.limit:
        selected = selected[: options.limit]
    return tasks, selected


def _run(config, options, session, *, with_feedback: bool) -> int:
    from hallucode.providers.registry import build_backend, close_backend

    tasks, records = _load(config, options)
    if not records:
        raise RuntimeError("no candidate selected; check data files, split and filters")
    output = Path(session.output_dir) / "results.jsonl"
    stamp = _stamp(config, options.models, config.detection.responses_per_candidate, with_feedback)
    state_path = Path(session.output_dir) / "run_state.json"
    if state_path.exists() and not config.run.overwrite:
        import json

        require_compatible(json.loads(state_path.read_text()), stamp, where="detection resume")
    write_json_atomic(state_path, stamp)
    feedback_for = None
    if with_feedback:
        from hallucode.tools.feedback import build_feedback
        from hallucode.oracle.candidate import build_candidate

        cache: dict[str, object] = {}

        def feedback_for(record_candidate, task):
            key = record_candidate.candidate_id
            if key not in cache:
                source = build_candidate(task, record_candidate.response)
                cache[key] = build_feedback(source, config.tools)
            return cache[key]

    summary: list[dict] = []
    for model_id in options.models:
        backend = build_backend(model_id, config.models, project_root=options.project_root,
                                temperature=config.detection.temperature,
                                max_tokens=config.detection.max_tokens)
        service = DetectionService(
            backend=backend,
            detector_id=model_id,
            temperature=config.detection.temperature,
            max_tokens=config.detection.max_tokens,
            attempts=config.resources.retry_attempts,
            backoff_seconds=config.resources.retry_backoff_seconds,
        )
        try:
            session.emit("model_ready", model=model_id, backend=backend.backend_name)
            items = [(record.candidate, tasks[record.candidate.task_id], record.reference) for record in records]
            counts = run_detection(
                service,
                items,
                session,
                output_path=output,
                responses_per_candidate=config.detection.responses_per_candidate,
                feedback_for=feedback_for,
                resume=not config.run.overwrite,
                only_errors=False,
            )
            row = summarise(output, model_id, condition="static_feedback" if with_feedback else "plain")
            row.update({"new_rows": counts["rows"], "skipped": counts["skipped"]})
            summary.append(row)
            session.emit("validation_finished", model=model_id, scored=row["scored"], metrics={
                "exact_set_accuracy": row["exact_set_accuracy"], "macro_f1": row["macro_f1"]})
        finally:
            close_backend(backend)
    session.state = type(session.state)(**{**session.state.__dict__, "message": f"detections: {len(summary)}"})
    return 0


def run(config, options, session) -> int:
    config = config.model_copy(update={"detection": config.detection.model_copy(update={"with_feedback": False})})
    return _run(config, options, session, with_feedback=False)


def run_feedback(config, options, session) -> int:
    config = config.model_copy(update={"detection": config.detection.model_copy(update={"with_feedback": True})})
    return _run(config, options, session, with_feedback=True)
