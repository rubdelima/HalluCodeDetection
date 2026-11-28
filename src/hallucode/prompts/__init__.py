"""Pure prompt builders; every function returns a tuple of ``Message`` values."""

from __future__ import annotations

from .detection import build_feedback_prompt, detection_messages
from .generation import build_generation_prompt, generation_messages
from .rationales import build_rationale_prompt, rationale_messages
from .revision import review_messages, revision_messages

__all__ = [
    "build_feedback_prompt",
    "build_generation_prompt",
    "build_rationale_prompt",
    "detection_messages",
    "generation_messages",
    "rationale_messages",
    "review_messages",
    "revision_messages",
]
