"""Independent Developer/Analyzer histories, one instance per revision task."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field

from hallucode.providers.protocol import Message

DEVELOPER = "developer"
ANALYZER = "analyzer"
ROLES = (DEVELOPER, ANALYZER)


class HistoryBudgetError(RuntimeError):
    """A lane would exceed the explicit context budget; histories are never truncated."""

    def __init__(self, task_id: str, role: str, chars: int, budget: int):
        super().__init__(
            f"history budget exceeded for {task_id}/{role}: {chars} chars > {budget} budget"
        )
        self.task_id = task_id
        self.role = role
        self.chars = chars
        self.budget = budget


@dataclass
class TaskHistory:
    """Two separate lanes for one task. A fresh instance is required per task."""

    task_id: str
    max_chars: int | None = None
    lanes: dict[str, list[Message]] = field(
        default_factory=lambda: {role: [] for role in ROLES}
    )

    def messages(self, role: str) -> tuple[Message, ...]:
        return tuple(self._lane(role))

    def chars(self, role: str) -> int:
        return sum(len(message.content) for message in self._lane(role))

    def append(self, role: str, message: Message) -> None:
        self.extend(role, (message,))

    def extend(self, role: str, messages: Iterable[Message]) -> None:
        lane = self._lane(role)
        pending = tuple(messages)
        total = sum(len(m.content) for m in lane) + sum(len(m.content) for m in pending)
        if self.max_chars is not None and total > self.max_chars:
            raise HistoryBudgetError(self.task_id, role, total, self.max_chars)
        lane.extend(pending)

    def reset(self) -> None:
        for role in ROLES:
            self.lanes[role] = []

    def _lane(self, role: str) -> list[Message]:
        try:
            return self.lanes[role]
        except KeyError as exc:
            raise KeyError(f"unknown revision role {role!r}; expected {ROLES}") from exc
