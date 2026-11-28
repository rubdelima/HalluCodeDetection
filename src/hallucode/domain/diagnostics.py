"""Static diagnostics produced by compilation and external checkers."""

from __future__ import annotations

from dataclasses import dataclass, field

STATUS_TOOL_OK = "ok"
STATUS_NOT_RUN = "not_run"
STATUS_INFRA_ERROR = "infra_error"


@dataclass(frozen=True)
class ToolFinding:
    rule: str
    message: str
    line: int | None = None


@dataclass(frozen=True)
class ToolResult:
    tool: str
    status: str = STATUS_TOOL_OK
    findings: tuple[ToolFinding, ...] = ()
    duration_s: float | None = None
    exit_code: int | None = None
    raw: str | None = None

    @property
    def clean(self) -> bool:
        return self.status == STATUS_TOOL_OK and not self.findings


@dataclass(frozen=True)
class StaticFeedback:
    """The exact textual block offered to a detector or reviewer."""

    text: str
    compiled: bool
    results: tuple[ToolResult, ...] = field(default_factory=tuple)

    def result_for(self, tool: str) -> ToolResult | None:
        for item in self.results:
            if item.tool == tool:
                return item
        return None
