"""Parse detector predictions and teacher rationales.

Only an *explicit* ``{"levels": []}`` normalises to ``correct`` (the historical
abstention rule of the individual detection parser). Blank text, no JSON, a
missing ``levels`` key and unreadable entries are distinct statuses, and the
caller keeps the raw response for all of them. Unknown label names never
disappear silently: they yield ``invalid_labels`` with nothing predicted.

The tolerant JSON recovery lives in ``parsing/labels.py``; ``json_payload`` is
re-exported here so existing importers keep one entry point.
"""

from __future__ import annotations

from ..domain.candidates import ALL_LABELS, CORRECT
from ..domain.judgments import (
    STATUS_EMPTY_RESPONSE,
    STATUS_INVALID_LABELS,
    STATUS_OK,
    STATUS_PARSE_ERROR,
    Explanation,
)
from .labels import join_explanations, json_payload, level_entries

__all__ = ["json_payload", "parse_prediction", "parse_rationale"]


def parse_prediction(text: str) -> tuple[frozenset[str], str | None, str]:
    """Parse one detector answer into ``(labels, explanation, status)``."""
    if not text or not text.strip():
        return frozenset(), None, STATUS_EMPTY_RESPONSE
    payload = json_payload(text)
    if payload is None or "levels" not in payload:
        return frozenset(), None, STATUS_PARSE_ERROR
    levels = payload["levels"]
    if not isinstance(levels, list):
        return frozenset(), None, STATUS_PARSE_ERROR
    if not levels:
        # Explicit empty list: the historical abstention maps to `correct`.
        return frozenset({CORRECT}), None, STATUS_OK
    entries = level_entries(levels)
    if not entries:
        return frozenset(), None, STATUS_PARSE_ERROR
    labels = frozenset(level for level, _ in entries)
    unknown = labels - set(ALL_LABELS)
    if unknown:
        return frozenset(), join_explanations(entries), STATUS_INVALID_LABELS
    return labels, join_explanations(entries), STATUS_OK


def parse_rationale(
    text: str,
) -> tuple[frozenset[str], tuple[Explanation, ...], str, bool]:
    """Parse one teacher answer into ``(labels, explanations, status, fallback)``.

    ``fallback`` marks the historical primary-label path. The parser has no
    access to the reference primary label, so it returns no labels and no
    explanations in that case: the caller attaches the reference primary label
    and the verbatim response, exactly as the origin did, and must not record
    the row as a valid JSON judgement.
    """
    if not text or not text.strip():
        return frozenset(), (), STATUS_EMPTY_RESPONSE, False
    payload = json_payload(text)
    if payload is None:
        return frozenset(), (), STATUS_PARSE_ERROR, True
    levels = payload.get("levels")
    if isinstance(levels, list) and levels:
        explanations: list[Explanation] = []
        for item in levels:
            if not isinstance(item, dict):
                continue
            level = item.get("level")
            explanation = item.get("explanation")
            if isinstance(level, str) and level.strip() and isinstance(explanation, str):
                explanations.append(
                    Explanation(level=level.strip().lower(), explanation=explanation)
                )
        if explanations:
            labels = frozenset(item.level for item in explanations)
            if labels - set(ALL_LABELS):
                return frozenset(), (), STATUS_INVALID_LABELS, False
            return labels, tuple(explanations), STATUS_OK, False
    return frozenset(), (), STATUS_PARSE_ERROR, True
