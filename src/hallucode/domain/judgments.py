"""Explanations, detector predictions and parsing status."""

from __future__ import annotations

from dataclasses import dataclass, field

from .candidates import normalise_labels

STATUS_OK = "ok"
STATUS_PARSE_ERROR = "parse_error"
STATUS_INVALID_LABELS = "invalid_labels"
STATUS_BACKEND_ERROR = "backend_error"
STATUS_EMPTY_RESPONSE = "empty_response"


@dataclass(frozen=True)
class Explanation:
    level: str
    explanation: str


@dataclass(frozen=True)
class Rationale:
    """Teacher rationale attached to one candidate; never shown to a detector."""

    candidate_id: str
    teacher: str
    labels: frozenset[str]
    explanations: tuple[Explanation, ...] = ()
    status: str = STATUS_OK
    raw_response: str | None = None
    fallback: bool = False


@dataclass(frozen=True)
class Prediction:
    """One detector judgement about one candidate response."""

    detector: str
    candidate_id: str
    task_id: str
    response_index: int = 0
    labels: frozenset[str] = frozenset()
    status: str = STATUS_OK
    explanation: str | None = None
    raw_response: str | None = None
    condition: str = "plain"
    meta: dict = field(default_factory=dict)

    def validated(self) -> "Prediction":
        normalise_labels(self.labels)
        return self
