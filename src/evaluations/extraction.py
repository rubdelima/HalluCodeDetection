"""Robust extraction of generated Python from a model response.

Why this module exists
----------------------
The original extractor in ``src/evaluations/classify.py`` only removed a fence
when it was the very first and very last line of the response. That discarded
two shapes that occur constantly:

* a short preamble ("Here is the implementation:") followed by a ```python
  block, where the fence is not the first line;
* a block followed by commentary ("Wait, the assertion says ..."), where the
  closing fence is not the last line.

In both cases the prose stayed in the source handed to ``compile()`` and to
EvalPlus, and a perfectly good program was recorded as a ``syntax`` failure.
The same defect inflates ``runtime``: prose lines that happen to parse become
module-level statements that raise.

The extractor below is deterministic and never invents code. It is a *parser*,
not a repairer: when a response contains no parsable program it returns the
text unchanged so the failure remains attributable to the model.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# A fenced block: an opening fence with an optional language tag, a newline,
# the body, and a closing fence. The tag is matched case-insensitively and may
# be ``python``, ``py``, ``python3`` or absent.
_FENCE_RE = re.compile(
    r"```[ \t]*([A-Za-z0-9_+.#-]*)[ \t]*\r?\n(.*?)```",
    re.DOTALL,
)

_CODE_START_RE = re.compile(
    r"^(?:"
    r"@\w"                       # decorator
    r"|def\s+\w+\s*\("
    r"|class\s+\w+"
    r"|import\s+\w"
    r"|from\s+\w+\s+import\b"
    r"|async\s+def\s+\w+"
    r")"
)

_ASSIGNMENT_RE = re.compile(r"^[A-Za-z_]\w*\s*(?::[^=]+)?=(?!=)")

_STATEMENT_RE = re.compile(
    r"^(?:return|if|for|while|try|with|raise|yield|assert|print|elif|else|except|finally)\b"
)


@dataclass(frozen=True)
class Extracted:
    code: str
    strategy: str
    had_preamble: bool
    had_trailing_prose: bool
    blocks_found: int


def _blocks(text: str) -> list[tuple[str, str]]:
    """Return ``(tag, body)`` for every fenced block, in document order."""
    return [(m.group(1).lower(), m.group(2)) for m in _FENCE_RE.finditer(text)]


_STRAY_FENCE_RE = re.compile(r"^\s*```[A-Za-z0-9_+.#-]*\s*$", re.MULTILINE)


def _strip_stray_fences(code: str) -> str:
    """Remove fence lines that survived block extraction.

    A response can open a block, close it, and then emit a second closing fence
    (or lose the opening one). A line consisting only of ``` is never valid
    Python, so removing it cannot mask a real model error.
    """
    return _STRAY_FENCE_RE.sub("", code)


def _looks_like_code(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return True
    if stripped.startswith("#"):
        return True
    return bool(
        _CODE_START_RE.match(stripped)
        or _ASSIGNMENT_RE.match(stripped)
        or _STATEMENT_RE.match(stripped)
        or stripped.startswith((")", "]", "}", '"', "'"))
    )


def _trim_leading_prose(code: str) -> tuple[str, bool]:
    """Drop whole prose lines that precede the code.

    Only the *leading* region is trimmed. Trailing lines are never removed:
    a continuation such as ``            all(...))`` does not start with a
    statement keyword, so a trailing-line heuristic deletes valid code and
    invents syntax errors. Removing lines until the result compiles would be
    worse still, because it would repair genuine model mistakes and inflate the
    correctness rate.
    """
    lines = code.splitlines()
    first = None
    for index, line in enumerate(lines):
        if line.strip() and _looks_like_code(line):
            first = index
            break
    if first is None:
        return code.strip("\n"), False
    # ``strip("\n")`` only removes blank lines: stripping spaces would destroy
    # the indentation of the first line of a completion fragment.
    return "\n".join(lines[first:]).strip("\n"), first > 0


def extract(
    generated: str,
    entry_point: str | None = None,
    *,
    trim_prose: bool = True,
) -> Extracted:
    """Extract the candidate program from a raw model response.

    ``trim_prose`` must be false for completion tasks. Their answer is a
    function *body*, so an indented tuple assignment like
    ``    a, b = lst[0], lst[1]`` is code, not a preamble. Trimming there
    deleted the first statements of valid programs and turned ``correct``
    samples into ``runtime`` errors.
    """
    text = (generated or "").replace("\r\n", "\n").replace("\r", "\n")
    if not text.strip():
        return Extracted("", "empty", False, False, 0)

    blocks = _blocks(text)
    if blocks:
        def _score(block: tuple[str, str]) -> tuple[int, int, int]:
            tag, body = block
            has_entry = (
                1 if entry_point and re.search(rf"^\s*def\s+{re.escape(entry_point)}\s*\(", body, re.MULTILINE) else 0
            )
            is_python = 1 if tag in {"", "python", "py", "python3"} else 0
            return (has_entry, is_python, len(body))

        tag, body = max(blocks, key=_score)
        stripped = _strip_stray_fences(body)
        code, pre = _trim_leading_prose(stripped) if trim_prose else (stripped.strip("\n"), False)
        # Anything outside the chosen fence is prose by construction.
        post = bool(text[text.index(body, text.find(body)) + len(body) :].strip())
        return Extracted(code, f"fence:{tag or 'plain'}", pre, post, len(blocks))

    # No fence: the response may still contain a program embedded in prose.
    stripped = _strip_stray_fences(text)
    trimmed, pre = _trim_leading_prose(stripped) if trim_prose else (stripped.strip("\n"), False)
    if entry_point and re.search(
        rf"^\s*def\s+{re.escape(entry_point)}\s*\(", trimmed, re.MULTILINE
    ):
        return Extracted(trimmed, "prose_entry_point", pre, False, 0)
    return Extracted(trimmed, "prose", pre, False, 0)
