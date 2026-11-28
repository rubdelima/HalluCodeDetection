"""Individual protocol: one model generates, self-reviews with tools, submits or revises."""

from __future__ import annotations

from hallucode.domain.revisions import EXHAUSTED, FAILED, REVISE, SUBMIT
from hallucode.domain.tasks import TaskSpec

from .engine import (
    STATUS_PARSE_ERROR,
    RevisionServices,
    RevisionState,
    at_limit,
    fail,
    finish,
    new_state,
    record_round,
    replace_candidate,
    start,
)


def _notify(services: RevisionServices, state: RevisionState) -> None:
    if services.on_cycle is not None:
        services.on_cycle(state)


def _adopt(services: RevisionServices, task: TaskSpec, state: RevisionState, text: str) -> bool:
    """Replace the candidate when the revision text yields non-empty code."""
    if not text.strip():
        return False
    source = services.source_builder(task, text)
    if not source.code.strip():
        return False
    replace_candidate(state, source.code, source)
    return True


def run_single(task: TaskSpec, services: RevisionServices) -> RevisionState:
    """At most ``services.max_rounds`` tool cycles; review is skipped on the last one."""
    state = new_state(task.task_id, services.generator, protocol="single")
    try:
        initial = services.complete(
            services.generate_builder(task), services.generation_temperature
        )
        source = services.source_builder(task, initial)
        start(state, source.code, source)
        for number in range(1, services.max_rounds + 1):
            feedback = services.feedback_builder(source)
            if at_limit(number, services.max_rounds):
                record_round(
                    state,
                    number=number,
                    code_analyzed=source.code,
                    feedback_text=feedback.text,
                    decision=EXHAUSTED,
                )
                _notify(services, state)
                return finish(state, EXHAUSTED)
            review = services.review_builder(
                task, source.code, feedback, role="single"
            )
            text = services.complete(review, services.review_temperature)
            decision, replacement = services.parse_review(text)
            if decision == FAILED:
                # Historical single policy: a code-only answer is a revision;
                # an answer without usable code submits the current candidate.
                # The fallback status is persisted and remains retryable.
                state.status = STATUS_PARSE_ERROR
                decision = REVISE if (replacement or "").strip() else SUBMIT
            if decision == SUBMIT:
                record_round(
                    state,
                    number=number,
                    code_analyzed=source.code,
                    feedback_text=feedback.text,
                    decision=SUBMIT,
                    rationale=text,
                )
                _notify(services, state)
                return finish(state, SUBMIT)
            changed = _adopt(services, task, state, replacement or "")
            record_round(
                state,
                number=number,
                code_analyzed=source.code,
                feedback_text=feedback.text,
                decision=REVISE,
                rationale=text,
                candidate_after=state.current_code if changed else None,
            )
            source = state.candidate
            _notify(services, state)
        return finish(state, EXHAUSTED)
    except Exception as exc:
        return fail(state, f"{type(exc).__name__}: {exc}")
