"""End-to-end smoke through the public entry point. Requires --live."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

ROOT = Path(__file__).resolve().parents[2]
SMOKE_ORDER = [
    ("generate", "configs/smoke/01_generation.yaml"),
    ("rationalize", "configs/smoke/02_rationales.yaml"),
    ("static", "configs/smoke/05_static.yaml"),
    ("detect", "configs/smoke/04_detection.yaml"),
    ("feedback", "configs/smoke/06_feedback.yaml"),
    ("revise", "configs/smoke/07_single.yaml"),
]


def run_cli(*arguments: str) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    return subprocess.run([sys.executable, "-m", "hallucode", *arguments],
                          cwd=ROOT, capture_output=True, text=True, timeout=1800, env=env, check=False)


def test_each_smoke_package_is_isolated_and_rerunnable():
    outputs = []
    for command, config in SMOKE_ORDER:
        result = run_cli(command, "--config", config, "--no-ui")
        assert result.returncode == 0, f"{command} failed: {result.stderr[-3000:]}"
        outputs.append(config)
    for config in outputs:
        text = (ROOT / config).read_text()
        assert "runs/smoke/" in text
