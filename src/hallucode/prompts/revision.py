"""Revision prompts for the single and Developer/Analyzer protocols.

Wording follows ``src/models/prompts.py`` (tool-review, Developer and Analyzer
system prompts and their user blocks). Round counters are omitted because the
pure builders here do not own the cycle state; the origin only used them as
prose ("round N of M"). These builders accept a ``TaskSpec`` and
``StaticFeedback`` and nothing else, so tests, canonical solutions, execution
results and labels cannot reach the prompt.
"""

from __future__ import annotations

from ..domain.diagnostics import StaticFeedback
from ..domain.tasks import BODY, TaskSpec
from ..providers.protocol import Message

ROLES = ("single", "developer", "analyzer")

TOOL_REVIEW_SYSTEM = """
You are reviewing your own Python solution with feedback from static-analysis tools.
Decide whether to submit the current solution or revise it. The tools can miss logical
and input-dependent errors, so also inspect the implementation against the problem.
Return only valid JSON, without Markdown fences, using this schema:
{"decision":"submit|revise","assessment":"short explanation","code":"complete replacement code"}
When decision is submit, copy the current code unchanged into `code`. When revising,
return the complete replacement implementation. Do not include tests or example usage.
""".strip()

DEVELOPER_SYSTEM = """
You are the Developer agent in a software-development workflow. Produce only a
complete Python implementation for the requested task. Do not provide analysis,
JSON, Markdown fences, tests, or example usage. When the user gives evaluator and
tool feedback, revise the previous implementation accordingly.
""".strip()

ANALYZER_SYSTEM = """
You are the Analyzer agent in a software-development workflow. You never write
or modify code. Examine the candidate code against the task and static-tool
feedback, then decide whether it should be submitted or revised. Return only
valid JSON without Markdown fences:
{"decision":"submit|revise","assessment":"concise justification"}
""".strip()

def _checked(role: str) -> str:
    if role not in ROLES:
        raise ValueError(f"unknown revision role {role!r}; expected one of {list(ROLES)}")
    return role


def _expected_form(task: TaskSpec) -> str:
    if task.completion_mode == BODY:
        return "The code may be a function body or the complete function implementation."
    signature = task.signature or "specified in the problem"
    return f"The required function signature is: {signature}"


def _task_block(task: TaskSpec) -> str:
    return f"Problem:\n{task.prompt}\n\n{_expected_form(task)}"


def _feedback_block(feedback: StaticFeedback | None) -> str:
    text = feedback.text if feedback is not None else ""
    if not text.strip():
        return "Static-analysis feedback: none reported."
    return f"Static-analysis feedback:\n{text}"


def review_messages(
    task: TaskSpec, code: str, feedback: StaticFeedback | None, *, role: str
) -> tuple[Message, ...]:
    """Return the first review turn for ``role`` on the current candidate."""
    role = _checked(role)
    if role == "single":
        user = (
            f"{_task_block(task)}\n\nCurrent candidate:\n{code}\n\n"
            f"{_feedback_block(feedback)}\n\n"
            "Perform a self-assessment and return the required JSON."
        )
        return (Message("system", TOOL_REVIEW_SYSTEM), Message("user", user))
    if role == "analyzer":
        user = (
            f"Task:\n{task.prompt}\n\n{_expected_form(task)}\n\n"
            f"Candidate code:\n{code}\n\n{_feedback_block(feedback)}\n\n"
            "Analyze this candidate and return the required decision JSON."
        )
        return (Message("system", ANALYZER_SYSTEM), Message("user", user))
    user = (
        f"Task:\n{task.prompt}\n\n{_expected_form(task)}\n\n"
        f"Current candidate:\n{code}\n\n{_feedback_block(feedback)}\n\n"
        "Revise the candidate and return only the complete Python implementation."
    )
    return (Message("system", DEVELOPER_SYSTEM), Message("user", user))


def revision_messages(
    task: TaskSpec,
    previous_code: str,
    review_text: str,
    feedback: StaticFeedback | None,
    *,
    role: str,
) -> tuple[Message, ...]:
    """Return the turn that follows ``review_text`` for ``role``."""
    role = _checked(role)
    if role == "single":
        user = (
            f"{_task_block(task)}\n\nCurrent candidate:\n{previous_code}\n\n"
            f"Your previous assessment:\n{review_text}\n\n"
            f"{_feedback_block(feedback)}\n\n"
            "Revise the candidate and return the required JSON."
        )
        return (Message("system", TOOL_REVIEW_SYSTEM), Message("user", user))
    if role == "developer":
        user = (
            f"Task:\n{task.prompt}\n\n{_expected_form(task)}\n\n"
            f"The Analyzer requested a revision.\nAnalyzer feedback:\n{review_text}\n\n"
            f"{_feedback_block(feedback)}\n\n"
            f"Previous candidate:\n{previous_code}\n\n"
            "Revise the previous candidate. Return only the complete Python implementation."
        )
        return (Message("system", DEVELOPER_SYSTEM), Message("user", user))
    user = (
        f"Task:\n{task.prompt}\n\n{_expected_form(task)}\n\n"
        f"New candidate code:\n{previous_code}\n\n{_feedback_block(feedback)}\n\n"
        f"Previous Analyzer assessment:\n{review_text}\n\n"
        "Using the task and previous discussion, analyze this new candidate and return "
        "the required decision JSON."
    )
    return (Message("system", ANALYZER_SYSTEM), Message("user", user))
