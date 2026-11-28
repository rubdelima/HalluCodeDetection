"""Optional Semgrep adapter using the bundled rule file."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from hallucode.domain.candidates import CandidateSource
from hallucode.domain.diagnostics import STATUS_INFRA_ERROR, STATUS_TOOL_OK, ToolFinding, ToolResult
from hallucode.tools.process import find_executable, run_process

TOOL = "semgrep"
RULES = Path(__file__).with_name("semgrep.yml")


def parse_semgrep_json(stdout: str) -> tuple[ToolFinding, ...]:
    payload = json.loads(stdout or "{}")
    findings: list[ToolFinding] = []
    for result in payload.get("results", []):
        check = str(result.get("check_id") or "")
        line = (result.get("start") or {}).get("line")
        findings.append(ToolFinding(rule=check, message=check, line=line))
    return tuple(findings)


def run_semgrep(source: CandidateSource, *, timeout_seconds: float = 30.0, executable: str | None = None) -> ToolResult:
    binary = executable or find_executable("semgrep", "HALLUCODE_SEMGREP")
    if not binary:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw="semgrep executable not found")
    with tempfile.TemporaryDirectory(prefix="hallucode-semgrep-") as folder:
        path = Path(folder) / "candidate.py"
        path.write_text(source.code, encoding="utf-8")
        result = run_process(
            [binary, "--json", "--quiet", "--no-git-ignore", f"--config={RULES}", str(path)],
            timeout_seconds=timeout_seconds,
            cwd=folder,
        )
    if result.timed_out:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw="semgrep timed out", duration_s=result.duration_s)
    if result.exit_code not in {0, 1}:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw=result.stderr[-500:], duration_s=result.duration_s)
    try:
        findings = parse_semgrep_json(result.stdout)
    except json.JSONDecodeError as exc:
        return ToolResult(tool=TOOL, status=STATUS_INFRA_ERROR, raw=f"invalid semgrep JSON: {exc}", duration_s=result.duration_s)
    return ToolResult(tool=TOOL, status=STATUS_TOOL_OK, findings=findings, exit_code=result.exit_code, duration_s=result.duration_s)
