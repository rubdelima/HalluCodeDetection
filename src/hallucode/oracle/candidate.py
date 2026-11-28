"""Recover delivered code and adapt it to the benchmark, never executing it.

Two separate steps, because they answer different questions and fail
differently:

* ``recover_code`` — text extraction only: fenced blocks, a prose preamble, a
  bare body. It never invents or repairs code, so a broken answer stays
  attributable to the model.
* ``adapt_to_signature`` — placement: a HumanEval answer is a function **body**
  that is indented under the prompt signature; an MBPP answer is the **whole
  function**. Calling it on an already adapted source is a no-op (idempotent),
  so tools, the oracle and the revision loop cannot double-wrap a program.

The detector still reads the delivered response, not this adapted source.
"""

from __future__ import annotations

import re
import textwrap

from hallucode.domain.candidates import CandidateSource
from hallucode.domain.tasks import BODY, TaskSpec

_FENCE_RE = re.compile(r"```[ \t]*([A-Za-z0-9_+.#-]*)[ \t]*\r?\n(.*?)```", re.DOTALL)
_STRAY_FENCE_RE = re.compile(r"^\s*```[A-Za-z0-9_+.#-]*\s*$", re.MULTILINE)
_CODE_START_RE = re.compile(
    r"^(?:@\w|def\s+\w+\s*\(|class\s+\w+|import\s+\w|from\s+\w+\s+import\b|async\s+def\s+\w+)"
)
_ASSIGNMENT_RE = re.compile(r"^[A-Za-z_]\w*\s*(?::[^=]+)?=(?!=)")
_STATEMENT_RE = re.compile(
    r"^(?:return|if|for|while|try|with|raise|yield|assert|print|elif|else|except|finally)\b"
)


def _looks_like_code(line: str) -> bool:
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return True
    return bool(
        _CODE_START_RE.match(stripped)
        or _ASSIGNMENT_RE.match(stripped)
        or _STATEMENT_RE.match(stripped)
        or stripped.startswith((")", "]", "}", '"', "'"))
    )


def _blocks(text: str) -> list[tuple[str, str]]:
    return [(match.group(1).lower(), match.group(2)) for match in _FENCE_RE.finditer(text)]


def _trim_leading_prose(code: str) -> str:
    """Drop whole prose lines before the program; never trim trailing lines."""
    lines = code.splitlines()
    first = next((index for index, line in enumerate(lines) if line.strip() and _looks_like_code(line)), None)
    if first is None:
        return code.strip("\n")
    return "\n".join(lines[first:]).strip("\n")


def _local_extract(response: str, entry_point: str | None, trim_prose: bool) -> str:
    text = (response or "").replace("\r\n", "\n").replace("\r", "\n")
    if not text.strip():
        return ""
    blocks = _blocks(text)

    def score(block: tuple[str, str]) -> tuple[int, int, int]:
        tag, body = block
        has_entry = 1 if entry_point and re.search(rf"^\s*def\s+{re.escape(entry_point)}\s*\(", body, re.MULTILINE) else 0
        return (has_entry, 1 if tag in {"", "python", "py", "python3"} else 0, len(body))

    code = _STRAY_FENCE_RE.sub("", max(blocks, key=score)[1]) if blocks else _STRAY_FENCE_RE.sub("", text)
    return _trim_leading_prose(code) if trim_prose else code.strip("\n")


def recover_code(response: str, entry_point: str | None = None, *, trim_prose: bool = True) -> str:
    """Return the program text contained in a delivered response (no execution)."""
    try:
        from hallucode.parsing.code import extract_code
    except ImportError:  # the shared parser is owned by the inference front
        return _local_extract(response, entry_point, trim_prose)
    try:
        # The shared parser may be the origin build, which accepts this flag.
        return extract_code(response, trim_prose=trim_prose)  # type: ignore[call-arg]
    except TypeError:  # parser without the completion-mode flag
        return extract_code(response)


def _indent_body(body: str) -> str:
    lines = body.splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines:
        return "    pass"
    dedented = textwrap.dedent("\n".join(lines))
    return "\n".join(("    " + line) if line.strip() else "" for line in dedented.splitlines())


def has_entry_point(code: str, entry_point: str) -> bool:
    """True when ``code`` already defines the benchmark entry point."""
    if not entry_point:
        return False
    return re.search(rf"^\s*def\s+{re.escape(entry_point)}\s*\(", code, re.MULTILINE) is not None


def adapt_to_signature(task: TaskSpec, code: str) -> str:
    """Place ``code`` in the task's program shape; idempotent on adapted sources."""
    prompt = task.prompt.rstrip()
    trimmed = (code or "").replace("\r\n", "\n").strip("\n")
    if has_entry_point(trimmed, task.entry_point):
        return trimmed
    if prompt and trimmed.startswith(prompt.strip("\n")):
        return trimmed
    if task.completion_mode != BODY:
        signature = task.signature.strip()
        return f"{signature}\n{_indent_body(trimmed)}" if signature else trimmed
    return f"{prompt}\n{_indent_body(trimmed)}"


def build_candidate(task: TaskSpec, delivered_response: str, *, candidate_id: str | None = None) -> CandidateSource:
    """Recover then adapt one delivered response into the oracle's source."""
    trim_prose = task.completion_mode != BODY
    recovered = recover_code(delivered_response, task.entry_point, trim_prose=trim_prose)
    adapted = adapt_to_signature(task, recovered)
    return CandidateSource(
        candidate_id=candidate_id or f"{task.benchmark}:{task.benchmark_id}",
        task_id=task.task_id,
        entry_point=task.entry_point,
        code=adapted,
        signature=task.signature,
        completion_mode=task.completion_mode,
        recovered=bool(recovered.strip()),
    )
