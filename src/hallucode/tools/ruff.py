"""Optional Ruff adapter: findings are reported with non-zero exit codes."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from hallucode.domain.candidates import CandidateSource
from hallucode.domain.diagnostics import STATUS_INFRA_ERROR, STATUS_TOOL_OK, ToolFinding, ToolResult
from hallucode.tools.process import find_executable, run_process
from hallucode.tools.protocol import RUFF_RUNTIME_CODES

TOOL = "ruff"


def parse_ruff_json(stdout: str) -> tuple[ToolFinding, ...]:
    messages = json.loads(stdout or "[]")
    findings: list[ToolFinding] = []
    for message in messages:
        code = str(message.get("code") or "")
        text = str(message.get("message") or code)
        syntax = code in {"E999", "invalid-syntax"} or "syntax error" in text.lower()
        if not (syntax or code in RUFF_RUNTIME_CODES):
            continue
        location = message.get("location") or {}
        line = location.get("row")
        findings.append(ToolFinding(rule=code or "syntax", message=f"{code}: {text}".strip(": "), line=line))
    return tuple(findings)


def run_ruff(source: CandidateSource, *, timeout_seconds: float = 30.0, executable: str | None = None) -> ToolResult:
    binary = executable or find_executable("ruff", "HALLUCODE_RUFF")
    if not binary:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw="ruff executable not found")
    with tempfile.TemporaryDirectory(prefix="hallucode-ruff-") as folder:
        path = Path(folder) / "candidate.py"
        path.write_text(source.code, encoding="utf-8")
        result = run_process([binary, "check", "--output-format", "json", str(path)], timeout_seconds=timeout_seconds)
    if result.timed_out:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw="ruff timed out", duration_s=result.duration_s)
    if result.exit_code not in {0, 1}:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw=result.stderr[-500:], duration_s=result.duration_s)
    try:
        findings = parse_ruff_json(result.stdout)
    except json.JSONDecodeError as exc:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw=f"invalid ruff JSON: {exc}", duration_s=result.duration_s)
    return ToolResult(tool=TOOL, status=STATUS_TOOL_OK, findings=findings, exit_code=result.exit_code, duration_s=result.duration_s)
