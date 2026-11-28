"""Dual protocol: Developer writes code, Analyzer decides, histories stay separate."""

from __future__ import annotations

from hallucode.domain.revisions import EXHAUSTED, FAILED, REVISE, SUBMIT
from hallucode.domain.tasks import TaskSpec
from hallucode.providers.protocol import Message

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
from .history import ANALYZER, DEVELOPER, HistoryBudgetError, TaskHistory


def _notify(services: RevisionServices, state: RevisionState) -> None:
    if services.on_cycle is not None:
        services.on_cycle(state)


def _new_turn(turn: tuple[Message, ...], history: TaskHistory, role: str) -> tuple[Message, ...]:
    """Seed the lane's system prompt once; later turns append only their user part."""
    if not history.messages(role):
        return tuple(turn)
    return tuple(message for message in turn if message.role != "system")


def run_dual(task: TaskSpec, services: RevisionServices) -> RevisionState:
    """Developer generates; Analyzer decides every round, including the last one."""
    state = new_state(task.task_id, services.generator, protocol="dual")
    history = TaskHistory(task.task_id, max_chars=services.max_history_chars)
    try:
        seed = tuple(services.generate_builder(task))
        history.extend(DEVELOPER, seed)
        reply = services.complete(history.messages(DEVELOPER), services.generation_temperature)
        history.append(DEVELOPER, Message(role="assistant", content=reply))
        source = services.source_builder(task, reply)
        start(state, source.code, source)
        for number in range(1, services.max_rounds + 1):
            analyzed = source.code
            feedback = services.feedback_builder(source)
            critique_turn = tuple(
                services.review_builder(task, analyzed, feedback, role="analyzer")
            )
            history.extend(ANALYZER, _new_turn(critique_turn, history, ANALYZER))
            critique = services.complete(
                history.messages(ANALYZER), services.review_temperature
            )
            history.append(ANALYZER, Message(role="assistant", content=critique))
            decision, _ignored = services.parse_review(critique)
            if decision == FAILED:
                # Historical Analyzer policy: an invalid decision never submits.
                state.status = STATUS_PARSE_ERROR
                decision = REVISE
            if decision == SUBMIT:
                record_round(
                    state,
                    number=number,
                    code_analyzed=analyzed,
                    feedback_text=feedback.text,
                    decision=SUBMIT,
                    rationale=critique,
                )
                _notify(services, state)
                return finish(state, SUBMIT)
            if at_limit(number, services.max_rounds):
                record_round(
                    state,
                    number=number,
                    code_analyzed=analyzed,
                    feedback_text=feedback.text,
                    decision=REVISE,
                    rationale=critique,
                )
                _notify(services, state)
                return finish(state, EXHAUSTED)
            revision_turn = tuple(
                services.revision_builder(
                    task, analyzed, critique, feedback, role="developer"
                )
            )
            history.extend(DEVELOPER, _new_turn(revision_turn, history, DEVELOPER))
            replacement = services.complete(
                history.messages(DEVELOPER), services.generation_temperature
            )
            history.append(DEVELOPER, Message(role="assistant", content=replacement))
            changed = None
            candidate = services.source_builder(task, replacement)
            if candidate.code.strip():
                replace_candidate(state, candidate.code, candidate)
                changed = candidate.code
            record_round(
                state,
                number=number,
                code_analyzed=analyzed,
                feedback_text=feedback.text,
                decision=REVISE,
                rationale=critique,
                candidate_after=changed,
            )
            source = state.source
            _notify(services, state)
        return finish(state, EXHAUSTED)
    except HistoryBudgetError as exc:
        return fail(state, str(exc))
    except Exception as exc:  # noqa: BLE001 - the runner persists terminal failures
        return fail(state, f"{type(exc).__name__}: {exc}")
