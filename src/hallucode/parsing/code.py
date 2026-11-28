"""Recover the candidate program from a raw model response.

Characterised from the origin ``src/evaluations/extraction.py``:

* a fenced block wins over the surrounding prose, and every fenced block is a
  candidate (responses often carry a ```python block with the code and a
  ```json block with the explanation);
* the preferred block is the one whose language tag is Python-like, then the
  longest one;
* only *leading* prose is trimmed when no fence exists. Trailing lines are
  never removed, because a continuation such as ``    all(...))`` does not
  start with a statement keyword and trimming it would invent syntax errors;
* a response with no parsable program is returned as-is, or as ``""`` when it
  is blank. This module parses, it never repairs.
"""

from __future__ import annotations

import re

_FENCE_RE = re.compile(r"```[ \t]*([A-Za-z0-9_+.#-]*)[ \t]*\r?\n(.*?)```", re.DOTALL)
_PYTHON_TAGS = frozenset({"", "python", "py", "python3"})
_STRAY_FENCE_RE = re.compile(r"^\s*```[A-Za-z0-9_+.#-]*\s*$", re.MULTILINE)
_CODE_LINE_RE = re.compile(
    r"^(?:@\w|def\s+\w+\s*\(|class\s+\w+|import\s+\w|from\s+\w+\s+import\b"
    r"|async\s+def\s+\w+)"
)
_ASSIGNMENT_RE = re.compile(r"^[A-Za-z_]\w*\s*(?::[^=]+)?=(?!=)")
_STATEMENT_RE = re.compile(
    r"^(?:return|if|for|while|try|with|raise|yield|assert|print|elif|else"
    r"|except|finally)\b"
)


def _blocks(text: str) -> list[tuple[str, str]]:
    return [
        (match.group(1).lower(), match.group(2))
        for match in _FENCE_RE.finditer(text)
    ]


def _strip_stray_fences(code: str) -> str:
    return _STRAY_FENCE_RE.sub("", code)


def _looks_like_code(line: str) -> bool:
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return True
    return bool(
        _CODE_LINE_RE.match(stripped)
        or _ASSIGNMENT_RE.match(stripped)
        or _STATEMENT_RE.match(stripped)
        or stripped.startswith((")", "]", "}", '"', "'"))
    )


def _select_block(blocks: list[tuple[str, str]]) -> str:
    def score(block: tuple[str, str]) -> tuple[int, int]:
        tag, body = block
        return (1 if tag in _PYTHON_TAGS else 0, len(body))

    return max(blocks, key=score)[1]


def _trim_leading_prose(text: str) -> str:
    """Drop preamble lines before the first top-level code line.

    Indented text is returned unchanged: it is a function body, not prose.
    """
    lines = text.splitlines()
    first = next((i for i, line in enumerate(lines) if line.strip()), None)
    if first is None or lines[first][:1].isspace():
        return text.strip("\n")
    if _looks_like_code(lines[first]):
        return text.strip("\n")
    code_start = next(
        (i for i in range(first + 1, len(lines)) if _looks_like_code(lines[i])),
        None,
    )
    if code_start is None:
        return text.strip("\n")
    return "\n".join(lines[code_start:]).strip("\n")


def extract_code(response: str) -> str:
    """Return the candidate program contained in ``response`` (``""`` if none)."""
    if not response or not response.strip():
        return ""
    text = response.replace("\r\n", "\n").replace("\r", "\n")
    blocks = _blocks(text)
    if blocks:
        body = _strip_stray_fences(_select_block(blocks))
        return body.strip("\n")
    return _trim_leading_prose(_strip_stray_fences(text))
