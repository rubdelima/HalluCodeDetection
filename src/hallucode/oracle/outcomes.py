"""Map a worker payload onto the four frozen execution labels.

``correct`` is the only positive outcome and never co-occurs with an error.
``syntax`` is exclusive of execution evidence because an unparsable program is
never executed. ``runtime`` and ``functional`` may co-occur: some inputs raise
and others return a wrong value. Timeout is folded into ``runtime`` (historical
convention, ``exception_type="Timeout"``). A harness failure is *not* a label;
the runner raises instead, so an infrastructure problem is never charged to the
model.
"""

from __future__ import annotations

from typing import Any

from hallucode.domain.candidates import CORRECT, FUNCTIONAL, RUNTIME, SYNTAX, ReferenceOutcome

MAX_EVIDENCES = 3
MAX_EVIDENCE_CHARS = 300


def _texts(payload: dict, key: str) -> list[str]:
    values = payload.get(key) or []
    return [str(value)[:MAX_EVIDENCE_CHARS] for value in values if str(value).strip()]


def _evidences(payload: dict) -> tuple[str, ...]:
    collected: list[str] = []
    error = str(payload.get("error") or "").strip()
    if error:
        collected.append(error[:MAX_EVIDENCE_CHARS])
    collected.extend(_texts(payload, "runtime_evidences"))
    collected.extend(_texts(payload, "functional_evidences"))
    return tuple(dict.fromkeys(collected))[:MAX_EVIDENCES]


def labels_from_payload(payload: dict) -> frozenset[str]:
    """Derive the label set from the worker's stage/evidence fields."""
    stage = str(payload.get("failure_stage") or "")
    runtime = bool(_texts(payload, "runtime_evidences")) or stage == "runtime"
    functional = bool(_texts(payload, "functional_evidences"))
    if stage == "syntax":
        return frozenset({SYNTAX})
    if runtime:
        return frozenset({RUNTIME, FUNCTIONAL}) if functional else frozenset({RUNTIME})
    if functional or not (payload.get("base_passed") and payload.get("plus_passed")):
        return frozenset({FUNCTIONAL})
    return frozenset({CORRECT})


def outcome_from_payload(payload: dict, *, total_tests: int | None = None) -> ReferenceOutcome:
    """Translate one worker payload into a `ReferenceOutcome`."""
    labels = labels_from_payload(payload)
    tc_ok = int(payload.get("tc_ok") or 0)
    tc_fail = payload.get("tc_fail")
    if tc_fail is None:
        tc_fail = max((total_tests or 0) - tc_ok, 0)
    return ReferenceOutcome(
        labels=labels,
        base_passed=bool(payload.get("base_passed")),
        plus_passed=bool(payload.get("plus_passed")),
        tc_ok=tc_ok,
        tc_fail=int(tc_fail),
        exception_type=payload.get("exception_type"),
        failure_stage=payload.get("failure_stage"),
        evidences=_evidences(payload),
    )


def timeout_outcome(*, tc_fail: int = 0, timeout_seconds: float | None = None) -> ReferenceOutcome:
    """A per-process timeout: compiles and runs, but never finishes."""
    detail = "Timeout"
    if timeout_seconds is not None:
        detail = f"Timeout after {timeout_seconds:g}s"
    return ReferenceOutcome(
        labels=frozenset({RUNTIME}),
        base_passed=False,
        plus_passed=False,
        tc_ok=0,
        tc_fail=max(tc_fail, 0),
        exception_type="Timeout",
        failure_stage="runtime",
        evidences=(detail,),
    )


def payload_summary(payload: dict) -> dict[str, Any]:
    """Small, persistable evidence block (no inputs, no candidate source)."""
    return {
        "labels": sorted(labels_from_payload(payload)),
        "base_passed": bool(payload.get("base_passed")),
        "plus_passed": bool(payload.get("plus_passed")),
        "tc_ok": int(payload.get("tc_ok") or 0),
        "tc_fail": int(payload.get("tc_fail") or 0),
        "exception_type": payload.get("exception_type"),
        "failure_stage": payload.get("failure_stage"),
        "evidences": list(_evidences(payload)),
    }
