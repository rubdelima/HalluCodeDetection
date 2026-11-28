"""Tolerant JSON recovery and label extraction shared by all response parsers.

The ladder is characterised from ``src/models/base.py``
(``_extract_json_payload`` and friends), in increasing cost order:

1. every fenced block, last fence first, then the whole text;
2. repair of invalid backslash escapes (LaTeX, Windows paths);
3. closing brackets left open by a truncated answer;
4. the first balanced object found after a prose preamble;
5. as a last resort, the ``"level": "<name>"`` patterns of malformed JSON.

Accepted shapes: a full ``{"levels": [...]}`` object, a bare level entry and a
bare list of level entries.
"""

from __future__ import annotations

import json
import re

_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)
_INVALID_ESCAPE_RE = re.compile(r'\\(?!["\\/bfnrtu])')
_SALVAGED_LEVEL_RE = re.compile(r'"level"\s*:\s*"([A-Za-z_]+)"')


def _repair_json_escapes(text: str) -> str:
    """Double backslash sequences that are not valid JSON escapes."""
    return _INVALID_ESCAPE_RE.sub(r"\\\\", text)


def _close_truncated_json(text: str) -> str | None:
    """Append the closers of the brackets a truncated answer left open."""
    stack: list[str] = []
    in_string = False
    escaped = False
    for char in text:
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char in "{[":
            stack.append("}" if char == "{" else "]")
        elif char in "}]":
            if stack and stack[-1] == char:
                stack.pop()
    if in_string:
        text += '"'
    if not stack:
        return None
    return text + "".join(reversed(stack))


def _wrap_levels_payload(payload: object) -> dict[str, object] | None:
    """Normalise the shapes a judge answer can take into ``{"levels": [...]}``."""
    if isinstance(payload, dict):
        if "levels" in payload:
            return payload
        if "level" in payload:
            return {"levels": [payload]}
        return payload
    if (
        isinstance(payload, list)
        and payload
        and all(isinstance(item, dict) and "level" in item for item in payload)
    ):
        return {"levels": payload}
    return None


def _parse_candidate(candidate: str) -> dict[str, object] | None:
    repaired = _repair_json_escapes(candidate)
    attempts = [candidate, repaired]
    closed = _close_truncated_json(repaired)
    if closed is not None:
        attempts.append(closed)
    for attempt in attempts:
        try:
            # strict=False accepts the literal control characters that models
            # emit inside multi-line explanations.
            payload = json.loads(attempt, strict=False)
        except json.JSONDecodeError:
            continue
        wrapped = _wrap_levels_payload(payload)
        if wrapped is not None:
            return wrapped
    return None


def json_payload(text: str) -> dict[str, object] | None:
    """Return the first JSON payload in ``text``, or ``None`` when there is none."""
    cleaned = (text or "").strip()
    if not cleaned:
        return None
    candidates = [match.group(1).strip() for match in _FENCE_RE.finditer(cleaned)]
    candidates.reverse()
    candidates.append(cleaned)
    for candidate in candidates:
        payload = _parse_candidate(candidate)
        if payload is not None:
            return payload

    decoder = json.JSONDecoder()
    for index, char in enumerate(cleaned):
        if char != "{":
            continue
        for attempt in (cleaned[index:], _repair_json_escapes(cleaned[index:])):
            try:
                payload, _ = decoder.raw_decode(attempt)
            except json.JSONDecodeError:
                continue
            wrapped = _wrap_levels_payload(payload)
            if wrapped is not None:
                return wrapped

    salvaged = _SALVAGED_LEVEL_RE.findall(cleaned)
    if salvaged:
        return {
            "levels": [
                {"level": name.lower(), "explanation": ""} for name in salvaged
            ]
        }
    return None


def level_entries(levels: list) -> list[tuple[str, str]]:
    """Return ``(lower-case level, explanation)`` for every readable entry."""
    entries: list[tuple[str, str]] = []
    for item in levels:
        if not isinstance(item, dict):
            continue
        level = item.get("level")
        if not isinstance(level, str) or not level.strip():
            continue
        explanation = item.get("explanation")
        entries.append(
            (level.strip().lower(), explanation if isinstance(explanation, str) else "")
        )
    return entries


def join_explanations(entries: list[tuple[str, str]]) -> str | None:
    """Join the non-empty explanations, or return ``None`` when all are empty."""
    explanation = "\n".join(text for _, text in entries if text)
    return explanation or None
