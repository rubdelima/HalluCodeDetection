"""Deterministic compilation of candidate source. Never executes or imports it."""

from __future__ import annotations

from hallucode.domain.candidates import CandidateSource
from hallucode.domain.diagnostics import STATUS_TOOL_OK, ToolFinding, ToolResult

TOOL = "compile"


def compile_source(source: CandidateSource, *, filename: str | None = None) -> ToolResult:
    name = filename or f"candidate_{source.task_id.replace('/', '_')}.py"
    try:
        compile(source.code, name, "exec", dont_inherit=True)
    except SyntaxError as exc:
        finding = ToolFinding(
            rule=type(exc).__name__,
            message=str(exc.msg or exc),
            line=exc.lineno,
        )
        return ToolResult(tool=TOOL, status=STATUS_TOOL_OK, findings=(finding,))
    except (ValueError, TypeError) as exc:  # e.g. source with NUL bytes
        return ToolResult(
            tool=TOOL,
            status=STATUS_TOOL_OK,
            findings=(ToolFinding(rule=type(exc).__name__, message=str(exc), line=None),),
        )
    return ToolResult(tool=TOOL, status=STATUS_TOOL_OK)
