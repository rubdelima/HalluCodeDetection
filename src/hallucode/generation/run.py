"""Resumable generation: one persisted row per (task, model) with its reference.

The model sees only the public task prompt. The oracle runs *after* the answer
is produced, never to build the prompt or repair the answer, and the detector
later reads the delivered response, not the adapted source. Progress goes
through the injected session (``emit``/``pump``/``logger``); the backend is
always closed.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from pathlib import Path

from hallucode.domain.candidates import Candidate, CandidateSource, ReferenceOutcome
from hallucode.domain.tasks import OracleTask
from hallucode.providers.protocol import BackendError, ChatRequest
from hallucode.storage.jsonl import JsonlWriter
from hallucode.storage.resume import completed_keys, repair_interrupted_tail

RECORD_STATUS_OK = "ok"
ORACLE_TIMEOUT_SECONDS = 60.0


def row_key(record: dict) -> tuple:
    """Resume identity: one row per task, generator and response index."""
    return (record.get("task_id"), record.get("generator"), int(record.get("response_index") or 0))


def reference_block(reference: ReferenceOutcome | None) -> dict | None:
    if reference is None:
        return None
    return {
        "labels": sorted(reference.labels),
        "base_passed": reference.base_passed,
        "plus_passed": reference.plus_passed,
        "tc_ok": reference.tc_ok,
        "tc_fail": reference.tc_fail,
        "exception_type": reference.exception_type,
        "failure_stage": reference.failure_stage,
        "evidences": list(reference.evidences),
    }


def to_row(
    candidate: Candidate,
    source: CandidateSource | None,
    reference: ReferenceOutcome | None,
    *,
    status: str,
    error: str | None = None,
) -> dict:
    """Compact persisted row; legacy translation stays in `storage.legacy`."""
    return {
        "candidate_id": candidate.candidate_id, "task_id": candidate.task_id,
        "benchmark": candidate.benchmark, "generator": candidate.generator,
        "response_index": candidate.response_index, "condition": candidate.condition,
        "status": status, "response": candidate.response,
        "delivered_code": candidate.response,
        "adapted_code": source.code if source is not None else "",
        "reference": reference_block(reference), "error": error or "",
    }


def _defaults() -> tuple[Callable, Callable]:
    from hallucode.oracle.runner import evaluate
    from hallucode.prompts.generation import generation_messages

    return generation_messages, evaluate


def _default_factory(config) -> Callable:
    from hallucode.providers.registry import build_backend

    project_root = config.project.root or Path.cwd()
    generation = config.generation

    def factory(model_id: str):
        return build_backend(
            model_id,
            config.models,
            project_root=project_root,
            temperature=generation.temperature,
            max_tokens=generation.max_tokens,
        )

    return factory


def run_generation(
    config, catalogue: Mapping[str, OracleTask], models: tuple[str, ...] | list[str], session,
    resume: bool = True, *, backend_factory: Callable | None = None, closer: Callable | None = None,
    prompt_builder: Callable | None = None, evaluator: Callable | None = None,
    output_path: str | Path | None = None, limit: int | None = None,
    oracle_timeout_seconds: float = ORACLE_TIMEOUT_SECONDS,
) -> dict:
    """Generate for every selected task and model; completed keys are reused."""
    from hallucode.oracle.candidate import build_candidate
    from hallucode.oracle.runner import OracleInfrastructureError

    catalogue = dict(catalogue)
    tasks = [catalogue[task_id] for task_id in catalogue]
    if limit:
        tasks = tasks[:limit]
    if not tasks:
        raise RuntimeError("no task selected for generation")
    factory = backend_factory or _default_factory(config)
    defaults = _defaults()
    build_messages = prompt_builder or defaults[0]
    evaluate_oracle = evaluator or defaults[1]
    close = closer or (lambda backend: backend.close())
    path = Path(output_path) if output_path else Path(session.output_dir) / "results.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    if resume:
        repair_interrupted_tail(path)
    done = completed_keys(path, row_key) if resume and path.exists() else set()
    counters: dict[str, int] = {"rows": 0, "skipped": 0, "failures": 0, "correct": 0}
    writer = JsonlWriter(path)
    try:
        for model_id in models:
            backend = factory(model_id)
            try:
                for task in tasks:
                    spec = task.spec
                    key = (spec.task_id, str(model_id), 0)
                    if key in done:
                        counters["skipped"] += 1
                        continue
                    session.emit("request_started", model=model_id, task_id=spec.task_id)
                    candidate = Candidate(
                        candidate_id=f"{spec.benchmark}:{spec.benchmark_id}:{model_id}",
                        task_id=spec.task_id,
                        benchmark=spec.benchmark,
                        generator=str(model_id),
                        response="",
                    )
                    status, error = RECORD_STATUS_OK, None
                    try:
                        request = ChatRequest.of(
                            build_messages(spec),
                            temperature=config.generation.temperature,
                            max_tokens=config.generation.max_tokens,
                            context_tokens=config.generation.context_tokens,
                        )
                        response = backend.generate(request)
                        raw = response.text or ""
                        candidate = Candidate(**{**candidate.__dict__, "response": raw})
                        status = RECORD_STATUS_OK if raw.strip() else "empty_response"
                    except BackendError as exc:
                        raw, status, error = "", "backend_error", str(exc)
                    source, reference = None, None
                    if status != "backend_error":
                        source = build_candidate(task.spec, raw, candidate_id=candidate.candidate_id)
                        try:
                            reference = evaluate_oracle(task, source, oracle_timeout_seconds)
                        except OracleInfrastructureError as exc:
                            status, error = "infra_error", str(exc)
                    writer.write(to_row(candidate, source, reference, status=status, error=error))
                    counters["rows"] += 1
                    if status == RECORD_STATUS_OK:
                        counters["correct"] += int(bool(reference and reference.labels == {"correct"}))
                        session.emit("record_saved", model=model_id, task_id=spec.task_id, status=status)
                    else:
                        counters["failures"] += 1
                        session.emit("sample_failed", model=model_id, task_id=spec.task_id, kind=status)
                    session.pump()
            finally:
                close(backend)
    finally:
        writer.close()
    return {**counters, "models": list(models)}


def run(config, args, session) -> int:
    """CLI entry point: resolve models/tasks, then delegate to `run_generation`."""
    from hallucode.datasets.benchmarks import load_benchmarks

    try:
        models = tuple(getattr(args, "models", ()) or getattr(args, "model", ()) or config.model_ids)
        if not models:
            raise RuntimeError("no model selected for generation")
        generation = config.generation
        catalogue = load_benchmarks(generation.benchmarks, generation.task_ids)
        limit = getattr(args, "limit", None) or generation.task_limit
        counts = run_generation(
            config,
            catalogue,
            models,
            session,
            resume=not config.run.overwrite,
            limit=limit,
        )
    except (RuntimeError, OSError) as exc:
        session.logger("generation").error("generation failed: %s", exc)
        return 1
    session.logger("generation").info("generation finished: %s", counts)
    return 0
