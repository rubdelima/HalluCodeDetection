"""Optional CrossHair adapter with an explicit per-sample time limit."""

from __future__ import annotations

import re
import tempfile
from pathlib import Path

from hallucode.domain.candidates import CandidateSource
from hallucode.domain.diagnostics import STATUS_INFRA_ERROR, STATUS_TOOL_OK, ToolFinding, ToolResult
from hallucode.tools.process import find_executable, run_process

TOOL = "crosshair"
LINE = re.compile(r"^(.*\.py):(\d+):\s+error:\s+(.*)$")


def parse_crosshair_output(stdout: str) -> tuple[ToolFinding, ...]:
    findings: list[ToolFinding] = []
    for raw in stdout.splitlines():
        match = LINE.match(raw.strip())
        if not match:
            continue
        _, line, message = match.groups()
        findings.append(ToolFinding(rule="crosshair", message=message, line=int(line)))
    return tuple(findings)


def run_crosshair(source: CandidateSource, *, timeout_seconds: float = 30.0, executable: str | None = None) -> ToolResult:
    binary = executable or find_executable("crosshair", "HALLUCODE_CROSSHAIR")
    if not binary:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw="crosshair executable not found")
    with tempfile.TemporaryDirectory(prefix="hallucode-crosshair-") as folder:
        path = Path(folder) / "candidate.py"
        path.write_text(source.code, encoding="utf-8")
        result = run_process([binary, "check", str(path)], timeout_seconds=timeout_seconds, cwd=folder)
    if result.timed_out:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw="crosshair timed out", duration_s=result.duration_s)
    if result.exit_code not in {0, 1}:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw=result.stderr[-500:], duration_s=result.duration_s)
    return ToolResult(
        tool=TOOL,
        status=STATUS_TOOL_OK,
        findings=parse_crosshair_output(result.stdout + "\n" + result.stderr),
        exit_code=result.exit_code,
        duration_s=result.duration_s,
    )
