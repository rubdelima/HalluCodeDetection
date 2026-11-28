"""Generation prompts: one function implementation, no tests or examples.

The wording is the implemented prompt from ``src/models/prompts.py``
(``solve_problem_system``, ``build_generation_prompt``), unchanged.
"""

from __future__ import annotations

from ..domain.tasks import BODY, TaskSpec
from ..providers.protocol import Message

SOLVE_SYSTEM = """
You are a helpful Python assistant that solves coding problems.
Return only a single function implementation and nothing else.
Do not include tests, asserts, or example usage.
If you need imports, place them inside the function body.
""".strip()

_COMPLETION_USER = (
    "Complete the following Python function.\n"
    "Return only the function body (properly indented), no extra text, "
    "no Markdown code fences.\n\n"
    "{problem}"
)

_FULL_USER = (
    "Solve the following problem. "
    "Return only the function implementation (no extra text).\n\n"
    "Problem:\n{problem}\n\n"
    "{signature_block}\n"
)


def build_generation_prompt(problem: str, signature: str | None) -> str:
    """Return the user message for a complete-implementation task."""
    signature_block = f"Required signature: {signature}" if signature else ""
    return _FULL_USER.format(problem=problem, signature_block=signature_block).strip()


def generation_messages(task: TaskSpec) -> tuple[Message, ...]:
    """Return the generation conversation for ``task``.

    HumanEval+ asks for a body; MBPP+ asks for the complete function, matching
    ``TaskSpec.completion_mode``.
    """
    if task.completion_mode == BODY:
        user = _COMPLETION_USER.format(problem=task.prompt).strip()
    else:
        user = build_generation_prompt(task.prompt, task.signature)
    return (Message("system", SOLVE_SYSTEM), Message("user", user))
