"""State machine for one revision task: candidate, rounds, decision and status."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from hallucode.domain.candidates import CandidateSource, ReferenceOutcome
from hallucode.domain.diagnostics import StaticFeedback
from hallucode.domain.revisions import EXHAUSTED, FAILED, RevisionResult, RevisionRound
from hallucode.domain.tasks import TaskSpec
from hallucode.providers.protocol import Message

STATUS_OK = "ok"
STATUS_PARSE_ERROR = "parse_error"
STATUS_FAIL = "fail"


@dataclass
class RevisionState:
    """Mutable state of one task under one protocol; never shared across tasks."""

    task_id: str
    generator: str
    protocol: str
    initial_code: str = ""
    current_code: str = ""
    source: CandidateSource | None = None
    rounds: list[RevisionRound] = field(default_factory=list)
    decision: str | None = None
    status: str = STATUS_OK
    error: str | None = None

    @property
    def cycles(self) -> int:
        return len(self.rounds)

    @property
    def evaluable(self) -> bool:
        """A frozen candidate exists; parse errors still reach the oracle."""
        return self.source is not None and self.status != STATUS_FAIL

    @property
    def candidate(self) -> CandidateSource:
        """The frozen candidate; protocols read it only after ``start()``/``replace_candidate()``."""
        if self.source is None:
            raise RuntimeError("no candidate frozen in this revision state")
        return self.source


@dataclass(frozen=True)
class RevisionServices:
    """Injected interactions: protocols own their order, the runner owns wiring."""

    generator: str
    complete: Callable[[tuple[Message, ...], float], str]
    generate_builder: Callable[[TaskSpec], tuple[Message, ...]]
    review_builder: Callable[..., tuple[Message, ...]]
    revision_builder: Callable[..., tuple[Message, ...]]
    parse_review: Callable[[str], tuple[str, str | None]]
    source_builder: Callable[[TaskSpec, str], CandidateSource]
    feedback_builder: Callable[[CandidateSource], StaticFeedback]
    max_rounds: int
    generation_temperature: float = 0.0
    review_temperature: float = 0.0
    max_history_chars: int | None = None
    on_cycle: Callable[[RevisionState], None] | None = None


def new_state(task_id: str, generator: str, protocol: str) -> RevisionState:
    return RevisionState(task_id=task_id, generator=generator, protocol=protocol)


def start(state: RevisionState, code: str, source: CandidateSource) -> RevisionState:
    state.initial_code = code
    state.current_code = code
    state.source = source
    return state


def replace_candidate(state: RevisionState, code: str, source: CandidateSource) -> None:
    state.current_code = code
    state.source = source


def record_round(
    state: RevisionState,
    *,
    number: int,
    code_analyzed: str,
    feedback_text: str,
    decision: str,
    rationale: str | None = None,
    candidate_after: str | None = None,
) -> RevisionRound:
    entry = RevisionRound(
        number=number,
        code_analyzed=code_analyzed,
        feedback_text=feedback_text,
        decision=decision,
        rationale=rationale,
        candidate_after=candidate_after,
    )
    state.rounds.append(entry)
    return entry


def at_limit(number: int, max_rounds: int) -> bool:
    """True on the last allowed round; tools run, no new review/development turn."""
    return number >= max_rounds


def finish(state: RevisionState, decision: str) -> RevisionState:
    state.decision = decision
    return state


def fail(state: RevisionState, error: str, status: str = STATUS_FAIL) -> RevisionState:
    state.status = status
    state.error = error
    state.decision = FAILED
    return state


def freeze(state: RevisionState) -> RevisionResult:
    """Freeze the current candidate as the single submitted program."""
    decision = state.decision or (FAILED if state.status == STATUS_FAIL else EXHAUSTED)
    return RevisionResult(
        task_id=state.task_id,
        generator=state.generator,
        protocol=state.protocol,
        initial_code=state.initial_code,
        final_code=state.current_code,
        rounds=tuple(state.rounds),
        decision=decision,
        status=state.status,
    )


def row_key(record: dict) -> tuple:
    return (
        record.get("task_id"),
        record.get("generator"),
        record.get("protocol"),
        record.get("generation_index", 0),
    )


def _round_row(entry) -> dict:
    return {
        "number": entry.number,
        "code_analyzed": entry.code_analyzed,
        "feedback": entry.feedback_text,
        "decision": entry.decision,
        "rationale": (entry.rationale or "")[:8000],
        "candidate_after": entry.candidate_after,
    }


def to_row(result, outcome: ReferenceOutcome | None, *, generation_index: int = 0,
           error: str | None = None) -> dict:
    row = {
        "task_id": result.task_id,
        "generator": result.generator,
        "protocol": result.protocol,
        "generation_index": generation_index,
        "initial_code": result.initial_code,
        "final_code": result.final_code,
        "cycles": result.cycles,
        "decision": result.decision,
        "status": result.status,
        "error": error,
        "rounds": [_round_row(entry) for entry in result.rounds],
        "labels": sorted(outcome.labels) if outcome is not None else [],
    }
    for name, default in (
        ("base_passed", None), ("plus_passed", None), ("tc_ok", 0),
        ("tc_fail", 0), ("exception_type", None), ("failure_stage", None),
    ):
        row[name] = getattr(outcome, name, default) if outcome is not None else default
    return row
