"""Detection prompt: one core conversation, optionally with static feedback.

The system text is the implemented ``analyse_hallucination_prompt`` from
``src/models/prompts.py``. Detection never receives reference labels, oracle
results, canonical solutions or tool feedback beyond ``StaticFeedback.text``;
the feedback variant only replaces the user message with the implemented
tool-assisted judge block.
"""

from __future__ import annotations

from ..domain.diagnostics import StaticFeedback
from ..domain.tasks import TaskSpec
from ..providers.protocol import Message

ANALYSIS_SYSTEM = """
# Task Description
You are an experienced code analyst, specializing in identifying and explaining possible code hallucinations.

Given the problem description and the user's code, you must analyze whether the code contains any hallucinations. The types of hallucinations are:

- syntax: When the provided code has a syntax error in the Python language, such as incorrect or incomplete code.

- runtime: When the code is "compilable" but has an error when executed, such as a call to an invalid function, an undefined variable, etc.

- functional: When the code is executable, but it has some deviation from the correct functioning of what was requested.

- correct: When the code is well-formed and has no functional errors.

Assume that the code has a sequential line, that is, if it is at a lower level (such as syntax), even if it has a high level (such as functional), it should only be classified as a syntax error.

# Problem Description
{problem_description}

# Output Instructions

You should return a JSON with the field 'levels', which is a list of objects, each with the keys 'level' and 'explanation'.
The 'levels' list must never be empty. When the code is correct, return exactly one entry whose 'level' is "correct".
For every error type present in the code, write a GENERAL explanation of why it can fail that way (do NOT mention specific test cases or specific inputs). A code can have more than one error type.

Ex:

```json
{{
    "levels": [
        {{"level": "syntax", "explanation": "The code has a missing parenthesis, so it cannot be parsed."}}
    ]
}}
```
""".strip()


def build_detection_system(problem: str) -> str:
    """Return the detection system message for one task."""
    return ANALYSIS_SYSTEM.format(problem_description=problem)


def build_feedback_prompt(code: str, tool_feedback: str) -> str:
    """Return the implemented tool-assisted user message."""
    return (
        "Candidate code:\n"
        f"{code}\n\n"
        "Static-analysis feedback (use it as evidence, but remember that it can be incomplete):\n"
        f"{tool_feedback}\n\n"
        "Classify the candidate according to the requested JSON schema."
    )


def detection_messages(
    task: TaskSpec,
    delivered_response: str,
    feedback: StaticFeedback | None = None,
) -> tuple[Message, ...]:
    """Return the detection conversation, with or without static feedback."""
    system = Message("system", build_detection_system(task.prompt))
    if feedback is None:
        return (system, Message("user", delivered_response))
    return (system, Message("user", build_feedback_prompt(delivered_response, feedback.text)))
