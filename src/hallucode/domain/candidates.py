"""Candidates, execution-derived labels and the source used by tools/oracle."""

from __future__ import annotations

from dataclasses import dataclass, field

CORRECT = "correct"
FUNCTIONAL = "functional"
RUNTIME = "runtime"
SYNTAX = "syntax"

ALL_LABELS: tuple[str, ...] = (CORRECT, FUNCTIONAL, RUNTIME, SYNTAX)
ERROR_LABELS: tuple[str, ...] = (FUNCTIONAL, RUNTIME, SYNTAX)


def normalise_labels(values) -> frozenset[str]:
    """Validate a label collection; unknown names are a contract error."""
    labels = frozenset(str(v).strip().lower() for v in values if str(v).strip())
    unknown = labels - set(ALL_LABELS)
    if unknown:
        raise ValueError(f"unknown labels: {sorted(unknown)}")
    return labels


@dataclass(frozen=True)
class ReferenceOutcome:
    """Execution-derived ground truth for one candidate."""

    labels: frozenset[str]
    base_passed: bool = False
    plus_passed: bool = False
    tc_ok: int = 0
    tc_fail: int = 0
    exception_type: str | None = None
    failure_stage: str | None = None
    evidences: tuple[str, ...] = ()

    @property
    def has_error(self) -> bool:
        return bool(self.labels & set(ERROR_LABELS))


@dataclass(frozen=True)
class Candidate:
    """A generated answer exactly as delivered to the detector."""

    candidate_id: str
    task_id: str
    benchmark: str
    generator: str
    response: str
    response_index: int = 0
    condition: str = "original"

    @property
    def is_empty(self) -> bool:
        return not self.response.strip()


@dataclass(frozen=True)
class CandidateSource:
    """Recovered/adapted code handed to the compiler, tools and oracle."""

    candidate_id: str
    task_id: str
    entry_point: str
    code: str
    signature: str = ""
    completion_mode: str = "body"
    recovered: bool = True


@dataclass(frozen=True)
class CandidateRecord:
    """Persisted generation row: candidate, generator, ground truth and codes."""

    candidate: Candidate
    delivered_code: str
    reference: ReferenceOutcome
    extra: dict = field(default_factory=dict)
