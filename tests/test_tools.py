"""Compilation, the compile->Pyright chain and every adapter parser."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from hallucode.config.experiments import ToolsConfig
from hallucode.domain.candidates import CandidateSource
from hallucode.domain.diagnostics import STATUS_INFRA_ERROR, STATUS_NOT_RUN, STATUS_TOOL_OK
from hallucode.tools import crosshair, pylint, ruff, semgrep
from hallucode.tools.compile import compile_source
from hallucode.tools.feedback import build_feedback, render_feedback
from hallucode.tools.pyright import parse_pyright_json, run_pyright

FIXTURES = json.loads((Path(__file__).parent / "fixtures" / "tool_outputs.json").read_text())


def source(code: str) -> CandidateSource:
    return CandidateSource(candidate_id="cand-1", task_id="HumanEval/0", entry_point="add", code=code)


def test_compile_returns_finding_without_executing():
    result = compile_source(source("def add(a, b)\n    return a + b\n"))
    assert result.status == STATUS_TOOL_OK
    assert result.findings and result.findings[0].line == 1
    assert compile_source(source("def add(a, b):\n    return a + b\n")).clean


def test_pyright_is_not_run_when_compile_fails():
    feedback = build_feedback(source("def add(a, b)\n    return a + b\n"), ToolsConfig())
    assert feedback.compiled is False
    pyright_result = feedback.result_for("pyright")
    assert pyright_result is not None and pyright_result.status == STATUS_NOT_RUN
    assert "not_run" in feedback.text


def test_pyright_parser_keeps_only_runtime_rules_and_unruled_syntax():
    findings = parse_pyright_json(json.dumps(FIXTURES["pyright"]))
    rules = [item.rule for item in findings]
    assert rules == ["reportUndefinedVariable", "syntax"]
    assert findings[0].line == 0


def test_feedback_rendering_is_stable_and_mentions_both_tools():
    feedback = build_feedback(source("def add(a, b):\n    return missing(a, b)\n"), ToolsConfig())
    assert feedback.text.startswith("[compile] clean")
    assert "[pyright]" in feedback.text
    lines = render_feedback(feedback.results)
    assert lines.count("[compile]") == 1


def test_missing_pyright_executable_is_infrastructure_error():
    result = run_pyright(source("x = 1\n"), executable="/nonexistent/pyright-binary")
    assert result.status == STATUS_INFRA_ERROR


def test_real_pyright_flags_undefined_name_and_skips_imports():
    feedback = build_feedback(source("def add(a, b):\n    return missing_name + a\n"), ToolsConfig())
    pyright_result = feedback.result_for("pyright")
    assert pyright_result is not None
    if pyright_result.status == STATUS_INFRA_ERROR:
        pytest.skip(f"pyright unavailable: {pyright_result.raw}")
    rules = {item.rule for item in pyright_result.findings}
    assert rules == {"reportUndefinedVariable"}


def test_optional_adapter_parsers_filter_their_rule_sets():
    assert [item.rule for item in ruff.parse_ruff_json(json.dumps(FIXTURES["ruff"]))] == ["F821", "E999"]
    assert [item.rule for item in pylint.parse_pylint_json(json.dumps(FIXTURES["pylint"]))] == ["E0602"]
    assert [item.rule for item in semgrep.parse_semgrep_json(json.dumps(FIXTURES["semgrep"]))] == [
        "hallucode-undefined-name"
    ]
    assert [item.line for item in crosshair.parse_crosshair_output(FIXTURES["crosshair"])] == [7]
