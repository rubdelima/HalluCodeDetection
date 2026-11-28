"""Public task view and oracle-only benchmark data, kept as separate types."""

from __future__ import annotations

from dataclasses import dataclass, field

HUMANEVAL = "humaneval"
MBPP = "mbpp"
BODY = "body"
FULL = "full"


@dataclass(frozen=True)
class TaskSpec:
    """Everything a model may see about a programming task."""

    task_id: str
    benchmark: str
    prompt: str
    entry_point: str
    signature: str = ""
    completion_mode: str = BODY

    @property
    def benchmark_id(self) -> int:
        tail = self.task_id.rsplit("/", 1)[-1]
        return int(tail)

    def public_view(self) -> dict[str, str]:
        return {
            "task_id": self.task_id,
            "benchmark": self.benchmark,
            "prompt": self.prompt,
            "entry_point": self.entry_point,
            "signature": self.signature,
            "completion_mode": self.completion_mode,
        }


@dataclass(frozen=True)
class OracleTask:
    """Task plus execution data. Never hand this object to a provider."""

    spec: TaskSpec
    test_code: str
    base_input: tuple = field(default_factory=tuple)
    plus_input: tuple = field(default_factory=tuple)
    atol: float = 0.0
    canonical_solution: str | None = None
