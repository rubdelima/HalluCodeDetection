"""Subprocess execution with timeout, capture and no shell."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProcessResult:
    argv: tuple[str, ...]
    exit_code: int | None
    stdout: str
    stderr: str
    duration_s: float
    timed_out: bool = False

    @property
    def ok(self) -> bool:
        return not self.timed_out and self.exit_code is not None


def find_executable(name: str, env_var: str | None = None) -> str | None:
    """Environment override, then PATH, then the interpreter's own bin directory."""
    if env_var:
        override = os.environ.get(env_var)
        if override:
            return override
    found = shutil.which(name)
    if found:
        return found
    neighbour = Path(sys.executable).with_name(name)
    return str(neighbour) if neighbour.is_file() else None


def run_process(
    argv: list[str] | tuple[str, ...],
    *,
    timeout_seconds: float,
    cwd: str | None = None,
    env: dict[str, str] | None = None,
) -> ProcessResult:
    started = time.monotonic()
    try:
        completed = subprocess.run(
            list(argv),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            cwd=cwd,
            env=env,
            check=False,
        )
        return ProcessResult(
            argv=tuple(argv),
            exit_code=completed.returncode,
            stdout=completed.stdout or "",
            stderr=completed.stderr or "",
            duration_s=time.monotonic() - started,
        )
    except subprocess.TimeoutExpired as exc:
        return ProcessResult(
            argv=tuple(argv),
            exit_code=None,
            stdout=(exc.stdout or "") if isinstance(exc.stdout, str) else "",
            stderr=(exc.stderr or "") if isinstance(exc.stderr, str) else "",
            duration_s=time.monotonic() - started,
            timed_out=True,
        )
    except OSError as exc:
        return ProcessResult(
            argv=tuple(argv),
            exit_code=None,
            stdout="",
            stderr=str(exc),
            duration_s=time.monotonic() - started,
        )
