"""Batch static analysis with an explicit resume key and per-tool status."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import asdict
from pathlib import Path

from hallucode.config.experiments import StaticConfig
from hallucode.domain.candidates import Candidate, CandidateSource
from hallucode.domain.diagnostics import ToolResult
from hallucode.domain.tasks import TaskSpec
from hallucode.storage.jsonl import JsonlWriter
from hallucode.storage.resume import completed_keys, repair_interrupted_tail
from hallucode.tools.compile import compile_source
from hallucode.tools.crosshair import run_crosshair
from hallucode.tools.pylint import run_pylint
from hallucode.tools.pyright import run_pyright
from hallucode.tools.ruff import run_ruff
from hallucode.tools.semgrep import run_semgrep

RUNNERS = {
    "compile": lambda source, config, executable: compile_source(source),
    "pyright": lambda source, config, executable: run_pyright(
        source, python_version=config.pyright_python_version,
        timeout_seconds=config.timeout_seconds, executable=executable,
    ),
    "ruff": lambda source, config, executable: run_ruff(source, timeout_seconds=config.timeout_seconds, executable=executable),
    "pylint": lambda source, config, executable: run_pylint(source, timeout_seconds=config.timeout_seconds, executable=executable),
    "semgrep": lambda source, config, executable: run_semgrep(source, timeout_seconds=config.timeout_seconds, executable=executable),
    "crosshair": lambda source, config, executable: run_crosshair(source, timeout_seconds=config.timeout_seconds, executable=executable),
}


def row_key(record: dict) -> tuple:
    return (record.get("candidate_id"), record.get("tool"))


def to_row(candidate: Candidate, result: ToolResult, condition: str) -> dict:
    payload = asdict(result)
    payload.pop("raw", None)
    payload.update({"candidate_id": candidate.candidate_id, "task_id": candidate.task_id, "condition": condition})
    return payload


def run_static(
    config: StaticConfig,
    items: Iterable[tuple[Candidate, TaskSpec]],
    session,
    *,
    output_path: str | Path,
    resume: bool = True,
    source_builder=None,
) -> dict:
    """Run the selected tools for each candidate; completed (candidate, tool) keys are reused."""
    if source_builder is None:
        from hallucode.oracle.candidate import build_candidate

        source_builder = build_candidate
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if resume:
        repair_interrupted_tail(path)
    done = completed_keys(path, row_key) if resume and path.exists() else set()
    counts: dict[str, int] = {"rows": 0, "skipped": 0, "failures": 0}
    writer = JsonlWriter(path)
    try:
        for candidate, task in items:
            source: CandidateSource = source_builder(task, candidate.response)
            for tool in config.tools:
                key = (candidate.candidate_id, tool)
                if key in done:
                    counts["skipped"] += 1
                    continue
                result = RUNNERS[tool](source, config, None)
                writer.write(to_row(candidate, result, condition=f"{task.benchmark}:{tool}"))
                counts["rows"] += 1
                if result.status != "ok":
                    counts["failures"] += 1
                session.emit("tools_finished", task_id=candidate.task_id, candidate_id=candidate.candidate_id,
                             tool=tool, status=result.status, findings=len(result.findings),
                             duration_s=result.duration_s)
                session.emit("record_saved", task_id=candidate.task_id, candidate_id=candidate.candidate_id,
                             tool=tool, status=result.status)
                session.pump()
    finally:
        writer.close()
    return counts
