"""Resumable revision runner shared by the single and dual protocols."""

from __future__ import annotations

import importlib
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from hallucode.domain.candidates import CandidateSource, ReferenceOutcome
from hallucode.domain.diagnostics import StaticFeedback
from hallucode.domain.revisions import DUAL, SINGLE
from hallucode.domain.tasks import OracleTask, TaskSpec
from hallucode.providers.protocol import ChatRequest, Message
from hallucode.runtime.retry import call_with_retry
from hallucode.storage.jsonl import JsonlWriter
from hallucode.storage.resume import completed_keys, repair_interrupted_tail

from .dual import run_dual
from .engine import (
    STATUS_OK,
    RevisionServices,
    RevisionState,
    fail,
    freeze,
    row_key,
    to_row,
)
from .single import run_single


def _resolve(module_path: str, *names: str) -> Callable[..., Any]:
    module = importlib.import_module(module_path)
    for name in names:
        if hasattr(module, name):
            return getattr(module, name)
    raise ImportError(f"{module_path} does not define any of {names}")

def _forbidden(*_args: Any, **_kwargs: Any) -> tuple[Message, ...]:
    raise RuntimeError("single protocol never writes a developer replacement")

def _complete(backend, attempts: int, backoff: float, max_tokens: int,
              context_tokens: int | None) -> Callable[[tuple[Message, ...], float], str]:
    def generate(messages: tuple[Message, ...], temperature: float) -> str:
        request = ChatRequest.of(tuple(messages), temperature=temperature,
                                 max_tokens=max_tokens, context_tokens=context_tokens)
        response = call_with_retry(lambda: backend.generate(request),
                                   attempts=attempts, backoff_seconds=backoff)
        return response.text

    return generate


def _load_tasks(config, task_limit: int | None) -> list[OracleTask]:
    from hallucode.datasets.benchmarks import load_benchmarks

    names = tuple(config.revision.benchmarks)
    wanted = set(names)
    tasks = [task for task in load_benchmarks(names).values() if task.spec.benchmark in wanted]
    return tasks[:task_limit] if task_limit else tasks


def run_revision(
    config,
    models: Sequence[str],
    session,
    *,
    protocol: str,
    task_limit: int | None = None,
    oracle: Callable[[OracleTask, CandidateSource, float], ReferenceOutcome] | None = None,
    resume: bool = True,
    backend_factory: Callable[[str], Any] | None = None,
    source_builder: Callable[[TaskSpec, str], CandidateSource] | None = None,
    feedback_builder: Callable[[CandidateSource], StaticFeedback] | None = None,
    tasks: Sequence[OracleTask] | None = None,
    generation_builder: Callable[[TaskSpec], tuple[Message, ...]] | None = None,
    review_builder: Callable[..., tuple[Message, ...]] | None = None,
    revision_builder: Callable[..., tuple[Message, ...]] | None = None,
    parse_review: Callable[[str], tuple[str, str | None]] | None = None,
    generation_index: int = 0,
    max_history_chars: int | None = None,
) -> dict:
    """Run one protocol over tasks/models, appending one row per frozen candidate."""
    if protocol not in {SINGLE, DUAL}:
        raise ValueError(f"unknown revision protocol {protocol!r}; expected single or dual")
    if source_builder is None:
        source_builder = _resolve("hallucode.oracle.candidate", "build_candidate")
    if feedback_builder is None:
        build_feedback = _resolve("hallucode.tools.feedback", "build_feedback")
        feedback_builder = lambda source: build_feedback(source, config.tools)
    if oracle is None:
        oracle = _resolve("hallucode.oracle.runner", "evaluate")
    if generation_builder is None:
        generation_builder = _resolve("hallucode.prompts.generation", "generation_messages")
    if review_builder is None:
        review_builder = _resolve("hallucode.prompts.revision", "review_messages")
    if revision_builder is None:
        revision_builder = (
            _resolve("hallucode.prompts.revision", "revision_messages")
            if protocol == DUAL else _forbidden
        )
    if parse_review is None:
        parse_review = _resolve("hallucode.parsing.reviews", "parse_review")
    if max_history_chars is None:
        max_history_chars = getattr(config.revision, "max_history_chars", None)
    selected = list(tasks) if tasks is not None else _load_tasks(config, task_limit)
    if task_limit:
        selected = selected[:task_limit]
    path = Path(session.output_dir) / "results.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    if resume:
        repair_interrupted_tail(path)
    done = completed_keys(path, row_key) if resume and path.exists() else set()
    counters: dict[str, int] = {"rows": 0, "skipped": 0, "failed": 0, "parse_fallbacks": 0, "oracle_calls": 0}
    if backend_factory is None:
        from hallucode.providers.registry import build_backend, close_backend

        root = config.project.root or Path.cwd()

        def backend_factory(model_id):
            return build_backend(model_id, config.models, project_root=root,
                                 temperature=config.revision.generation_temperature,
                                 max_tokens=config.generation.max_tokens)

        def closer(backend) -> None:
            close_backend(backend)
    else:
        def closer(backend) -> None:
            close = getattr(backend, "close", None)
            if close is not None:
                close()

    writer = JsonlWriter(path)
    try:
        for model_id in models:
            backend = backend_factory(model_id)
            services = RevisionServices(
                generator=model_id,
                complete=_complete(backend, config.resources.retry_attempts,
                                   config.resources.retry_backoff_seconds,
                                   config.generation.max_tokens, config.generation.context_tokens),
                generate_builder=generation_builder,
                review_builder=review_builder,
                revision_builder=revision_builder,
                parse_review=parse_review,
                source_builder=source_builder,
                feedback_builder=feedback_builder,
                max_rounds=config.revision.max_rounds,
                generation_temperature=config.revision.generation_temperature,
                review_temperature=config.revision.review_temperature,
                max_history_chars=max_history_chars,
                on_cycle=lambda state: _cycle(session, state),
            )
            try:
                session.emit("model_ready", model=model_id,
                             backend=getattr(backend, "backend_name", ""))
                for task in selected:
                    key = (task.spec.task_id, model_id, protocol, generation_index)
                    if key in done:
                        counters["skipped"] += 1
                        continue
                    state = (run_single(task.spec, services) if protocol == SINGLE
                             else run_dual(task.spec, services))
                    outcome = None
                    if state.evaluable:
                        try:
                            outcome = oracle(task, state.candidate,
                                             config.revision.oracle_timeout_seconds)
                            counters["oracle_calls"] += 1
                        except Exception as exc:
                            fail(state, f"oracle: {type(exc).__name__}: {exc}")
                    result = freeze(state)
                    writer.write(to_row(result, outcome, generation_index=generation_index,
                                        error=state.error))
                    counters["rows"] += 1
                    if result.status in (STATUS_OK, "parse_error"):
                        if result.status != STATUS_OK:
                            counters["parse_fallbacks"] += 1
                        session.emit("record_saved", task_id=result.task_id, generator=model_id,
                                     protocol=protocol, cycles=result.cycles,
                                     status=result.status)
                    else:
                        counters["failed"] += 1
                        session.emit("sample_failed", task_id=result.task_id, generator=model_id, status=result.status)
                    session.pump()
                    done.add(key)
            finally:
                closer(backend)
    finally:
        writer.close()
    return {**counters, "output": str(path)}


def _cycle(session, state: RevisionState) -> None:
    entry = state.rounds[-1]
    session.emit("cycle_finished", task_id=state.task_id, generator=state.generator,
                 protocol=state.protocol, round=entry.number, decision=entry.decision)
    session.pump()
