"""Authorised detector inputs: public task, delivered response, optional static feedback."""

from __future__ import annotations

from hallucode.domain.candidates import Candidate
from hallucode.domain.diagnostics import StaticFeedback
from hallucode.domain.tasks import TaskSpec
from hallucode.prompts.detection import detection_messages
from hallucode.providers.protocol import ChatRequest


def build_request(
    task: TaskSpec,
    delivered_response: str,
    feedback: StaticFeedback | None,
    *,
    temperature: float = 0.0,
    max_tokens: int = 1024,
    context_tokens: int | None = None,
) -> ChatRequest:
    """The only way detection builds a request; no reference outcome is accepted here."""
    messages = detection_messages(task, delivered_response, feedback)
    return ChatRequest.of(
        messages,
        temperature=temperature,
        max_tokens=max_tokens,
        context_tokens=context_tokens,
    )


def condition_name(feedback: StaticFeedback | None) -> str:
    return "plain" if feedback is None else "static_feedback"
