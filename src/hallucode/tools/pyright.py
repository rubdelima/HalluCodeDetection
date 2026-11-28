"""Pyright invocation and mapping of its fixed diagnostic groups."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from hallucode.domain.candidates import CandidateSource
from hallucode.domain.diagnostics import (
    STATUS_INFRA_ERROR,
    STATUS_NOT_RUN,
    STATUS_TOOL_OK,
    ToolFinding,
    ToolResult,
)
from hallucode.tools.process import find_executable, run_process
from hallucode.tools.protocol import EXIT_OK, PYRIGHT_RUNTIME_RULES, PYRIGHT_SYNTAX_MARKERS

TOOL = "pyright"


def parse_pyright_json(stdout: str) -> tuple[ToolFinding, ...]:
    """Keep only syntax (unruled parse errors) and the fixed runtime rule groups."""
    payload = json.loads(stdout or "{}")
    findings: list[ToolFinding] = []
    for message in payload.get("generalDiagnostics", []):
        rule = str(message.get("rule") or "")
        text = str(message.get("message") or rule)
        lowered = text.lower()
        is_syntax = not rule and any(marker in lowered for marker in PYRIGHT_SYNTAX_MARKERS)
        is_runtime = rule in PYRIGHT_RUNTIME_RULES
        if not (is_syntax or is_runtime):
            continue
        findings.append(
            ToolFinding(
                rule=rule or "syntax",
                message=f"{rule}: {text}".strip(": "),
                line=(message.get("range", {}).get("start", {}) or {}).get("line"),
            )
        )
    return tuple(findings)


def run_pyright(
    source: CandidateSource,
    *,
    python_version: str = "3.12",
    timeout_seconds: float = 60.0,
    executable: str | None = None,
) -> ToolResult:
    binary = executable or find_executable("pyright", "HALLUCODE_PYRIGHT")
    if not binary:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw="pyright executable not found")
    with tempfile.TemporaryDirectory(prefix="hallucode-pyright-") as folder:
        path = Path(folder) / "candidate.py"
        path.write_text(source.code, encoding="utf-8")
        result = run_process(
            [binary, "--outputjson", "--level", "error", "--pythonversion", python_version, str(path)],
            timeout_seconds=timeout_seconds,
            cwd=folder,
        )
    if result.timed_out:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw="pyright timed out", duration_s=result.duration_s)
    if result.exit_code not in EXIT_OK:
        return ToolResult(
            tool=TOOL,
            status=STATUS_INFRA_ERROR,
            raw=(result.stderr or result.stdout)[-2000:],
            exit_code=result.exit_code,
            duration_s=result.duration_s,
        )
    try:
        findings = parse_pyright_json(result.stdout)
    except json.JSONDecodeError as exc:
        return ToolResult(
            tool=TOOL,
            status=STATUS_INFRA_ERROR,
            raw=f"invalid pyright JSON: {exc}; stderr={result.stderr[-500:]}",
            exit_code=result.exit_code,
            duration_s=result.duration_s,
        )
    return ToolResult(
        tool=TOOL,
        status=STATUS_TOOL_OK,
        findings=findings,
        exit_code=result.exit_code,
        duration_s=result.duration_s,
    )


def not_run(reason: str = "skipped after compile failure") -> ToolResult:
    return ToolResult(tool=TOOL, status=STATUS_NOT_RUN, raw=reason)
