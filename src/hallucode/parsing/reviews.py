"""Parse a revision decision into ``(decision, replacement_code)``.

Characterised from ``src/models/base.py`` (``review_generated_code`` and the
Analyzer path), with one deliberate split: when the response carries no JSON
decision this parser returns ``FAILED`` and the fenced code it could recover,
instead of applying a role-specific policy. The engine already owns that
policy: a code-only answer is a revision for the single protocol, and an
Analyzer answer without a valid decision never submits.

For a valid JSON payload the parser is authoritative: ``decision`` is
lower-cased, anything other than ``submit``/``revise`` becomes ``revise``, and
``code`` is returned only when it is a non-empty string. Keeping the current
candidate when it is absent is the caller's rule.
"""

from __future__ import annotations

from ..domain.revisions import FAILED
from .code import extract_code
from .labels import json_payload

DECISIONS = ("submit", "revise")
_DEFAULT_DECISION = "revise"


def parse_review(text: str) -> tuple[str, str | None]:
    """Return ``(decision, replacement_code)`` for a reviewer response."""
    payload = json_payload(text)
    if payload is not None:
        raw_decision = str(payload.get("decision", _DEFAULT_DECISION)).strip().lower()
        decision = raw_decision if raw_decision in DECISIONS else _DEFAULT_DECISION
        replacement = payload.get("code")
        if not isinstance(replacement, str) or not replacement.strip():
            replacement = None
        else:
            replacement = replacement.strip()
        return decision, replacement

    fallback = extract_code(text or "").strip()
    return FAILED, fallback or None
