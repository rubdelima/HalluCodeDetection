"""Prompt contracts: pure tuples, implemented wording, no oracle leakage."""

from __future__ import annotations

import pytest

from hallucode.domain.candidates import (
    FUNCTIONAL,
    ReferenceOutcome,
    RUNTIME,
    SYNTAX,
)
from hallucode.domain.diagnostics import STATUS_TOOL_OK, StaticFeedback, ToolFinding, ToolResult
from hallucode.domain.tasks import BODY, FULL, HUMANEVAL, TaskSpec
from hallucode.prompts.detection import detection_messages
from hallucode.prompts.generation import generation_messages
from hallucode.prompts.rationales import rationale_messages
from hallucode.prompts.revision import revision_messages, review_messages
from hallucode.providers.protocol import Message

SENTINEL_LABEL = "SENTINEL_LABEL"
SENTINEL_TEST_CODE = "SENTINEL_TEST_CODE"
SENTINEL_REFERENCE = "SENTINEL_REFERENCE"

TASK = TaskSpec(
    task_id="HumanEval/0",
    benchmark=HUMANEVAL,
    prompt="Write a function that returns the sum of two integers.",
    entry_point="add",
    signature="def add(a: int, b: int) -> int",
    completion_mode=FULL,
)
BODY_TASK = TaskSpec(
    task_id="HumanEval/1",
    benchmark=HUMANEVAL,
    prompt="def add(a, b):\n    \"\"\"Return a + b.\"\"\"",
    entry_point="add",
    completion_mode=BODY,
)
REFERENCE = ReferenceOutcome(
    labels=frozenset({SYNTAX, RUNTIME}),
    tc_ok=1,
    tc_fail=2,
    exception_type=SENTINEL_LABEL,
    failure_stage=SENTINEL_REFERENCE,
    evidences=(SENTINEL_TEST_CODE,),
)
FEEDBACK = StaticFeedback(
    text="line 2: SyntaxError: expected ':'",
    compiled=False,
    results=(
        ToolResult(
            tool="compile",
            status=STATUS_TOOL_OK,
            findings=(ToolFinding(rule="syntax", message="expected ':'", line=2),),
        ),
    ),
)
CODE = "def add(a, b):\n    return a - b"


def _joined(messages) -> str:
    return "\n".join(message.content for message in messages)


def test_generation_preserves_implemented_wording():
    body = generation_messages(BODY_TASK)
    full = generation_messages(TASK)
    assert isinstance(body, tuple) and isinstance(full, tuple)
    assert body[0].role == "system" and full[0].role == "system"
    assert "You are a helpful Python assistant that solves coding problems." in body[0].content
    assert "Return only the function body" in body[1].content
    assert "Required signature: def add(a: int, b: int) -> int" in full[1].content


def test_detection_without_feedback_sends_the_delivered_response_verbatim():
    messages = detection_messages(TASK, CODE)
    assert messages[1] == Message("user", CODE)
    assert "Problem Description" in messages[0].content
    assert TASK.prompt in messages[0].content
    for sentinel in (SENTINEL_LABEL, SENTINEL_TEST_CODE, SENTINEL_REFERENCE):
        assert sentinel not in _joined(messages)


def test_detection_with_feedback_uses_the_same_core_plus_static_block():
    plain = detection_messages(TASK, CODE)
    assisted = detection_messages(TASK, CODE, FEEDBACK)
    assert plain[0] == assisted[0]
    assert "Static-analysis feedback" in assisted[1].content
    assert FEEDBACK.text in assisted[1].content
    assert CODE in assisted[1].content
    for sentinel in (SENTINEL_LABEL, SENTINEL_TEST_CODE, SENTINEL_REFERENCE):
        assert sentinel not in _joined(assisted)


def test_detection_never_mentions_reference_passed_elsewhere():
    # `references` is deliberately available in this module: the sentinels above
    # live in it, and detection has no parameter through which it could arrive.
    assert SENTINEL_TEST_CODE in REFERENCE.evidences
    assert SENTINEL_REFERENCE in (REFERENCE.failure_stage or "")
    assert SENTINEL_TEST_CODE not in _joined(detection_messages(TASK, CODE, FEEDBACK))


@pytest.mark.parametrize("role", ["single", "developer", "analyzer"])
def test_review_and_revision_prompts_are_pure_and_leak_nothing(role):
    review = review_messages(TASK, CODE, FEEDBACK, role=role)
    revision = revision_messages(TASK, CODE, "revise the loop", FEEDBACK, role=role)
    assert isinstance(review, tuple) and isinstance(revision, tuple)
    assert review_messages(TASK, CODE, FEEDBACK, role=role) == review
    assert revision_messages(TASK, CODE, "revise the loop", FEEDBACK, role=role) == revision
    for messages in (review, revision):
        text = _joined(messages)
        assert FEEDBACK.text in text
        assert TASK.prompt in text
        for sentinel in (SENTINEL_LABEL, SENTINEL_TEST_CODE, SENTINEL_REFERENCE):
            assert sentinel not in text


@pytest.mark.parametrize("role", ["single", "developer", "analyzer"])
def test_revision_messages_carry_the_previous_review_text(role):
    messages = revision_messages(TASK, CODE, "the loop misses the last item", FEEDBACK, role=role)
    assert "the loop misses the last item" in messages[1].content


def test_unknown_revision_role_is_rejected():
    with pytest.raises(ValueError):
        review_messages(TASK, CODE, FEEDBACK, role="oracle")
    with pytest.raises(ValueError):
        revision_messages(TASK, CODE, "x", FEEDBACK, role="oracle")


def test_rationale_prompt_names_the_supervised_labels_on_purpose():
    messages = rationale_messages(TASK, CODE, REFERENCE)
    assert "strict code reviewer" in messages[0].content
    assert "The code was classified with the following error types:" in messages[1].content
    assert "runtime, syntax" in messages[1].content
    assert "Functional" not in messages[1].content
    assert REFERENCE.labels and FUNCTIONAL not in REFERENCE.labels
