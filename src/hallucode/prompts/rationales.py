"""Teacher rationale prompts.

Deliberate historical behaviour (``src/models/prompts.py``): the implemented
rationale prompt **names the supervised labels** ("The code was classified with
the following error types: ...") and asks for a general explanation of each.
That is preserved on purpose: the rationale is supervision for training, not a
prediction, and the teacher is told what the execution oracle decided. The
generator-name line of the origin prompt is omitted because ``TaskSpec``
carries no generator identity; nothing else was reworded.
"""

from __future__ import annotations

from ..domain.candidates import ALL_LABELS, CORRECT, ReferenceOutcome
from ..domain.tasks import TaskSpec
from ..providers.protocol import Message

JUDGE_SYSTEM = (
    "You are a strict code reviewer for a hallucination detection dataset. "
    "Return ONLY a valid JSON object with the key 'levels', where 'levels' is a list of objects, "
    "each with the keys 'level' and 'explanation'. "
    "For every error type present in the code, write a GENERAL explanation of why the code can fail that way "
    "(do NOT mention specific test cases or specific input values). "
    "If the code is correct, return a single entry with level 'correct'."
)

_EXPLANATION_RULE = (
    "For EACH error type above, write a GENERAL explanation of why the code can fail that way. "
    "Do not describe specific test cases or specific inputs. "
    "Generalize the failure condition (the kind of input or situation that triggers the error and why)."
)

_OUTPUT_FORMAT = (
    "Return ONLY a JSON object with the following format: "
    '{"levels": [{"level": "<type>", "explanation": "<general reason>"}, ...]}.'
)


def ordered_labels(labels: frozenset[str]) -> tuple[str, ...]:
    """Return the reference labels in the canonical vocabulary order."""
    ordered = tuple(label for label in ALL_LABELS if label in labels)
    return ordered or (CORRECT,)


def build_rationale_prompt(
    problem: str, code: str, labels: tuple[str, ...]
) -> str:
    """Return the user message asking for one explanation per label."""
    parts = [
        "Analyze the candidate implementation.",
        "",
        f"Problem:\n{problem}",
        "",
        f"Candidate function:\n{code}",
        "",
        "The code was classified with the following error types:",
        ", ".join(labels),
        "",
        _EXPLANATION_RULE,
        "",
        _OUTPUT_FORMAT,
    ]
    return "\n".join(parts)


def rationale_messages(
    task: TaskSpec, code: str, reference: ReferenceOutcome
) -> tuple[Message, ...]:
    """Return the rationale conversation for one judged candidate."""
    user = build_rationale_prompt(task.prompt, code, ordered_labels(reference.labels))
    return (Message("system", JUDGE_SYSTEM), Message("user", user))
