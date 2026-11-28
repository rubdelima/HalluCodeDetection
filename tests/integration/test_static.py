"""Real compile/Pyright on real executables. Requires --live."""

from __future__ import annotations

import pytest

from hallucode.config.experiments import ToolsConfig
from hallucode.domain.candidates import CandidateSource
from hallucode.domain.diagnostics import STATUS_INFRA_ERROR, STATUS_NOT_RUN, STATUS_TOOL_OK
from hallucode.tools.compile import compile_source
from hallucode.tools.feedback import build_feedback
from hallucode.tools.pyright import run_pyright

pytestmark = pytest.mark.integration


def source(code: str) -> CandidateSource:
    return CandidateSource(candidate_id="live-1", task_id="HumanEval/0", entry_point="add", code=code)


def test_real_compile_and_pyright_chain():
    good = source("def add(a, b):\n    return missing_name + a\n")
    result = run_pyright(good)
    assert result.status != STATUS_INFRA_ERROR, result.raw
    assert {finding.rule for finding in result.findings} == {"reportUndefinedVariable"}
    broken = source("def add(a, b)\n    return a + b\n")
    feedback = build_feedback(broken, ToolsConfig())
    assert feedback.compiled is False
    assert feedback.result_for("pyright").status == STATUS_NOT_RUN
    clean = build_feedback(source("def add(a, b):\n    return a + b\n"), ToolsConfig())
    assert clean.compiled is True
    assert clean.result_for("pyright").status == STATUS_TOOL_OK
    assert compile_source(source("x = 1\n")).status == STATUS_TOOL_OK
