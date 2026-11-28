"""Shared fixtures. Integration tests require an explicit --live opt-in."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


def pytest_addoption(parser):
    parser.addoption("--live", action="store_true", default=False,
                     help="run integration tests against real local backends/tools/models")


def pytest_collection_modifyitems(config, items):
    if config.getoption("--live"):
        return
    skip = pytest.mark.skip(reason="integration test: pass --live to run")
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip)


@pytest.fixture()
def fixture_tasks() -> list[dict]:
    return [json.loads(line) for line in (FIXTURES / "tasks.jsonl").read_text().splitlines() if line.strip()]


@pytest.fixture()
def fixture_judgments() -> list[dict]:
    return [json.loads(line) for line in (FIXTURES / "judgments.jsonl").read_text().splitlines() if line.strip()]


@pytest.fixture()
def fixture_training() -> list[dict]:
    return [json.loads(line) for line in (FIXTURES / "training.jsonl").read_text().splitlines() if line.strip()]


@pytest.fixture()
def isolated_process_env(monkeypatch):
    """Guarantee tests cannot reach a real hosted provider."""
    for name in ("OPENCODE_GO_API_KEY", "HF_TOKEN"):
        monkeypatch.setenv(name, "")
    yield
