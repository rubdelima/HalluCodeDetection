"""Optional Pylint adapter. Exit status is a bit mask, not a boolean."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from hallucode.domain.candidates import CandidateSource
from hallucode.domain.diagnostics import STATUS_INFRA_ERROR, STATUS_TOOL_OK, ToolFinding, ToolResult
from hallucode.tools.process import find_executable, run_process
from hallucode.tools.protocol import PYLINT_ACCEPTED_CODES

TOOL = "pylint"


def parse_pylint_json(stdout: str) -> tuple[ToolFinding, ...]:
    messages = json.loads(stdout or "[]")
    findings: list[ToolFinding] = []
    for message in messages:
        code = str(message.get("message-id") or "")
        if code not in PYLINT_ACCEPTED_CODES:
            continue
        findings.append(
            ToolFinding(
                rule=code,
                message=f"{code}: {message.get('message', '')}".strip(": "),
                line=message.get("line"),
            )
        )
    return tuple(findings)


def run_pylint(source: CandidateSource, *, timeout_seconds: float = 30.0, executable: str | None = None) -> ToolResult:
    binary = executable or find_executable("pylint", "HALLUCODE_PYLINT")
    if not binary:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw="pylint executable not found")
    enabled = ",".join(sorted(PYLINT_ACCEPTED_CODES))
    with tempfile.TemporaryDirectory(prefix="hallucode-pylint-") as folder:
        path = Path(folder) / "candidate.py"
        path.write_text(source.code, encoding="utf-8")
        env = {"PATH": "/usr/bin:/bin:/usr/local/bin", "PYTHONPATH": ""}
        result = run_process(
            [binary, "--output-format=json", "--disable=all", f"--enable={enabled}", str(path)],
            timeout_seconds=timeout_seconds,
            cwd=folder,
            env=env,
        )
    if result.timed_out:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw="pylint timed out", duration_s=result.duration_s)
    bitmask = result.exit_code or 0
    if bitmask & 32 or (bitmask and bitmask not in {1, 2, 4, 8, 16}):
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw=result.stderr[-500:], exit_code=bitmask)
    try:
        findings = parse_pylint_json(result.stdout)
    except json.JSONDecodeError as exc:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw=f"invalid pylint JSON: {exc}", exit_code=bitmask)
    return ToolResult(tool=TOOL, status=STATUS_TOOL_OK, findings=findings, exit_code=bitmask, duration_s=result.duration_s)
