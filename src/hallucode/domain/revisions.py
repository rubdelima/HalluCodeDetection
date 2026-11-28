"""Revision state machine values shared by both experimental protocols."""

from __future__ import annotations

from dataclasses import dataclass, field

SUBMIT = "submit"
REVISE = "revise"
FAILED = "failed"
EXHAUSTED = "exhausted"

SINGLE = "single"
DUAL = "dual"


@dataclass(frozen=True)
class RevisionRound:
    number: int
    code_analyzed: str
    feedback_text: str = ""
    decision: str = SUBMIT
    rationale: str | None = None
    candidate_after: str | None = None


@dataclass(frozen=True)
class RevisionResult:
    task_id: str
    generator: str
    protocol: str
    initial_code: str
    final_code: str
    rounds: tuple[RevisionRound, ...] = field(default_factory=tuple)
    decision: str = SUBMIT
    status: str = "ok"

    @property
    def cycles(self) -> int:
        return len(self.rounds)
