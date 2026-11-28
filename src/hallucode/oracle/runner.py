"""Per-candidate oracle evaluation in a subprocess; the CLI process never execs code.

One worker process is launched per candidate, in its own temporary directory,
with the worker's JSON protocol on stdin/stdout. The timeout applies to that
launched process, so a candidate that hangs cannot stall or crash the caller.
A worker crash, a missing interpreter or an unusable canonical solution is an
`OracleInfrastructureError`; candidate syntax errors, executed exceptions and
wrong answers are `ReferenceOutcome` values.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from hallucode.domain.candidates import CandidateSource, ReferenceOutcome
from hallucode.domain.tasks import OracleTask
from hallucode.oracle.outcomes import outcome_from_payload, timeout_outcome
from hallucode.oracle.worker import encode


class OracleInfrastructureError(RuntimeError):
    """The harness, not the candidate, failed; persist the row as `infra_error`."""


def _environment() -> dict[str, str]:
    import hallucode

    source_root = str(Path(hallucode.__file__).resolve().parents[1])
    env = dict(os.environ)
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = source_root if not existing else source_root + os.pathsep + existing
    env.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    return env


def build_payload(task: OracleTask, source: CandidateSource) -> dict:
    """The exact worker input; inputs are tagged so benchmark tuples survive JSON."""
    return {
        "code": source.code,
        "test_code": task.test_code,
        "entry_point": source.entry_point or task.spec.entry_point,
        "benchmark": task.spec.benchmark,
        "inputs": {"base": encode(list(task.base_input or ())), "plus": encode(list(task.plus_input or ()))},
        "atol": float(task.atol or 0.0),
        "canonical_solution": task.canonical_solution,
    }


def _last_json_line(stdout: str) -> dict | None:
    for line in reversed((stdout or "").strip().splitlines()):
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    return None


def _interpret(returncode: int, stdout: str, stderr: str, total_tests: int) -> ReferenceOutcome:
    payload = _last_json_line(stdout)
    if payload is None:
        detail = (stderr or stdout or "").strip()[:800] or f"exit code {returncode}"
        raise OracleInfrastructureError(f"oracle worker produced no result: {detail}")
    if str(payload.get("failure_stage") or "") == "infra":
        raise OracleInfrastructureError(str(payload.get("error") or "oracle worker reported an infrastructure failure"))
    if returncode != 0 and not payload.get("failure_stage"):
        raise OracleInfrastructureError(f"oracle worker exited with code {returncode}: {(stderr or '').strip()[:800]}")
    return outcome_from_payload(payload, total_tests=total_tests)


def evaluate(task: OracleTask, source: CandidateSource, timeout_seconds: float = 30.0) -> ReferenceOutcome:
    """Run one candidate through the benchmark comparison in a fresh process."""
    total_tests = len(task.base_input) + len(task.plus_input)
    payload = json.dumps(build_payload(task, source))
    workdir = tempfile.mkdtemp(prefix="hallucode-oracle-")
    try:
        try:
            completed = subprocess.run(
                [sys.executable, "-m", "hallucode.oracle.worker"],
                input=payload,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                cwd=workdir,
                env=_environment(),
                check=False,
            )
        except subprocess.TimeoutExpired:
            return timeout_outcome(tc_fail=total_tests, timeout_seconds=timeout_seconds)
        except OSError as exc:
            raise OracleInfrastructureError(f"could not launch the oracle worker: {exc}") from exc
        return _interpret(completed.returncode, completed.stdout, completed.stderr, total_tests)
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
