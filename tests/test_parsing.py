"""Parsing contracts: programs, detector predictions, rationales and reviews."""

from __future__ import annotations

import pytest

from hallucode.domain.candidates import CORRECT, FUNCTIONAL, RUNTIME, SYNTAX
from hallucode.domain.revisions import FAILED
from hallucode.domain.judgments import (
    STATUS_EMPTY_RESPONSE,
    STATUS_INVALID_LABELS,
    STATUS_OK,
    STATUS_PARSE_ERROR,
)
from hallucode.parsing.code import extract_code
from hallucode.parsing.judgments import parse_prediction, parse_rationale
from hallucode.parsing.reviews import parse_review


def test_extract_code_prefers_python_fence_over_json_fence():
    response = (
        "Here is the implementation:\n"
        "```python\ndef add(a, b):\n    return a + b\n```\n"
        '```json\n{"levels": [{"level": "correct", "explanation": "ok"}]}\n```\n'
    )
    assert extract_code(response) == "def add(a, b):\n    return a + b"


def test_extract_code_keeps_indented_completion_body():
    response = "    total = 0\n    for value in values:\n        total += value\n    return total"
    assert extract_code(response) == response


def test_extract_code_strips_leading_prose_without_fence():
    response = "Here is the implementation:\n\ndef add(a, b):\n    return a + b"
    assert extract_code(response) == "def add(a, b):\n    return a + b"


def test_extract_code_multiple_fences_prefers_longest_python_block():
    response = "```python\nx = 1\n```\n```python\ndef f():\n    return 1\n```\n"
    assert extract_code(response) == "def f():\n    return 1"


@pytest.mark.parametrize("response", ["", "   \n\t ", None])
def test_extract_code_empty(response):
    assert extract_code(response or "") == ""


def test_parse_prediction_valid_multilabel_json():
    text = (
        '```json\n{"levels": [{"level": "runtime", "explanation": "index error"},'
        ' {"level": "Functional", "explanation": "wrong sum"}]}\n```'
    )
    labels, explanation, status = parse_prediction(text)
    assert status == STATUS_OK
    assert labels == frozenset({RUNTIME, FUNCTIONAL})
    assert explanation == "index error\nwrong sum"


def test_parse_prediction_explicit_empty_levels_normalises_to_correct():
    labels, explanation, status = parse_prediction('{"levels": []}')
    assert (labels, explanation, status) == (frozenset({CORRECT}), None, STATUS_OK)


def test_parse_prediction_distinguishes_empty_no_json_and_missing_key():
    assert parse_prediction("  ") == (frozenset(), None, STATUS_EMPTY_RESPONSE)
    assert parse_prediction("The code looks fine to me.") == (
        frozenset(),
        None,
        STATUS_PARSE_ERROR,
    )
    assert parse_prediction('{"explanation": "no levels key"}') == (
        frozenset(),
        None,
        STATUS_PARSE_ERROR,
    )


def test_parse_prediction_unknown_label_keeps_status_and_rejects_prediction():
    labels, _, status = parse_prediction('{"levels": [{"level": "hallucination"}]}')
    assert labels == frozenset()
    assert status == STATUS_INVALID_LABELS


def test_parse_prediction_salvages_labels_from_malformed_json():
    text = '{"levels": [{"level": "syntax", "explanation": "an unescaped " quote"}]}'
    labels, explanation, status = parse_prediction(text)
    assert status == STATUS_OK
    assert labels == frozenset({SYNTAX})
    assert explanation is None


def test_parse_prediction_repairs_invalid_escapes():
    text = '{"levels": [{"level": "runtime", "explanation": "$2^n \\pmod{p}$"}]}'
    labels, _, status = parse_prediction(text)
    assert status == STATUS_OK
    assert labels == frozenset({RUNTIME})


def test_parse_rationale_valid_levels_and_explanations():
    text = (
        '{"levels": [{"level": "syntax", "explanation": "unbalanced parens"},'
        ' {"level": "runtime", "explanation": "undefined name"}]}'
    )
    labels, explanations, status, fallback = parse_rationale(text)
    assert status == STATUS_OK and fallback is False
    assert labels == frozenset({SYNTAX, RUNTIME})
    assert [item.level for item in explanations] == [SYNTAX, RUNTIME]
    assert explanations[1].explanation == "undefined name"


def test_parse_rationale_explicit_empty_levels_uses_fallback_not_correct():
    labels, explanations, status, fallback = parse_rationale('{"levels": []}')
    assert labels == frozenset() and explanations == ()
    assert status == STATUS_PARSE_ERROR
    assert fallback is True


def test_parse_rationale_missing_explanation_forces_visible_fallback():
    labels, _, status, fallback = parse_rationale('{"levels": [{"level": "runtime"}]}')
    assert labels == frozenset()
    assert status == STATUS_PARSE_ERROR
    assert fallback is True


def test_parse_rationale_unknown_label_is_invalid_not_fallback():
    labels, explanations, status, fallback = parse_rationale(
        '{"levels": [{"level": "unknown", "explanation": "x"}]}'
    )
    assert (labels, explanations) == (frozenset(), ())
    assert status == STATUS_INVALID_LABELS
    assert fallback is False


def test_parse_rationale_empty_text_is_not_a_fallback():
    assert parse_rationale("") == (
        frozenset(),
        (),
        STATUS_EMPTY_RESPONSE,
        False,
    )


def test_parse_review_returns_replacement_code_submit_policy_is_callers():
    decision, code = parse_review(
        '{"decision": "submit", "assessment": "ok", "code": "def other(): pass"}'
    )
    assert decision == "submit"
    assert code == "def other(): pass"


def test_parse_review_empty_replacement_is_none_and_unknown_decision_is_revise():
    decision, code = parse_review('{"decision": "maybe", "code": "   "}')
    assert (decision, code) == ("revise", None)


def test_parse_review_signals_failed_when_no_decision_json_is_present():
    # The engine owns the role-specific fallback policy; the parser reports the
    # unparseable decision and whatever code text it could recover.
    assert parse_review("```python\ndef f():\n    return 1\n```") == (
        FAILED,
        "def f():\n    return 1",
    )
    assert parse_review("I cannot help with that.") == (FAILED, "I cannot help with that.")
    assert parse_review("") == (FAILED, None)
