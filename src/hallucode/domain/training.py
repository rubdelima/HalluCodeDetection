"""Concrete training parameters, trial state and validation metrics."""

from __future__ import annotations

from dataclasses import dataclass, field

PENDING = "pending"
RUNNING = "running"
COMPLETE = "complete"
FAIL = "fail"
PRUNED = "pruned"


@dataclass(frozen=True)
class TrialResult:
    trial_id: int
    params: dict
    state: str = PENDING
    objective: float | None = None
    metrics: dict = field(default_factory=dict)
    adapter_path: str | None = None
    error: str | None = None

    def ranked_key(self) -> tuple:
        return (self.objective is None, -(self.objective or 0.0))
