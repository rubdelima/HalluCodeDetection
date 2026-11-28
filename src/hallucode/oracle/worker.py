"""Executable oracle worker: one process per candidate, JSON on stdin/stdout.

``oracle.runner`` launches this module in a subprocess, so candidate code is
never executed in the CLI process. Protocol in: ``code``, ``test_code``,
``entry_point``, ``benchmark``, ``inputs``, ``atol``, optional
``canonical_solution``. Protocol out: ``base_passed``, ``plus_passed``,
``tc_ok``, ``tc_fail``, ``exception_type``, ``failure_stage``, ``error`` and
short evidence lists. Inputs are typed (tuples/lists/sets/dicts and non-finite
floats are tagged) because EvalPlus arguments must survive the JSON hop, and
nothing is unpickled. ``failure_stage`` separates harness failure (``infra``),
candidate syntax (``syntax``), executed exception (``runtime``) and wrong
answer (``base``/``plus``).
"""

from __future__ import annotations

import copy
import json
import sys
from typing import Any

from hallucode.oracle.matching import match, output_not_none, safe_repr

MAX_EVIDENCES, MAX_TEXT = 3, 300
_SEQUENCE_TAGS = {"__tuple__": tuple, "__list__": list, "__set__": set}
_FLOATS = {"nan": float("nan"), "inf": float("inf"), "-inf": float("-inf")}


def encode(value: Any) -> Any:
    """Encode a benchmark value into a JSON-safe tagged tree (tuples preserved)."""
    if value is None or isinstance(value, (bool, int, str)):
        return value
    if isinstance(value, float):
        if value != value:  # noqa: PLR0124 - NaN detection
            return {"__float__": "nan"}
        return {"__float__": "inf" if value > 0 else "-inf"} if value in (float("inf"), float("-inf")) else value
    if isinstance(value, (tuple, list, set, frozenset)):
        tag = "__tuple__" if isinstance(value, tuple) else "__set__" if isinstance(value, (set, frozenset)) else "__list__"
        return {tag: [encode(item) for item in value]}
    if isinstance(value, dict):
        return {"__dict__": [[encode(key), encode(item)] for key, item in value.items()]}
    raise TypeError(f"unsupported benchmark input type: {type(value).__name__}")


def decode(value: Any) -> Any:
    """Inverse of `encode`; untagged shapes stay plain JSON values."""
    if isinstance(value, list):
        return [decode(item) for item in value]
    if not isinstance(value, dict):
        return value
    if "__float__" in value:
        return _FLOATS[str(value["__float__"])]
    for tag, factory in _SEQUENCE_TAGS.items():
        if tag in value:
            return factory(decode(item) for item in value[tag])
    if "__dict__" in value:
        return {decode(key): decode(item) for key, item in value["__dict__"]}
    return {key: decode(item) for key, item in value.items()}


def _evidence(stage: str, text: str) -> str:
    return f"[{stage}] {text}"[:MAX_TEXT]


def _stage(candidate_fn, canonical_fn, inputs: list, stage: str, *, entry_point: str, benchmark: str, atol: float) -> dict:
    passed = 0
    runtime_evidences: list[str] = []
    functional_evidences: list[str] = []
    runtime: str | None = None
    reduce_to_none = output_not_none(entry_point)
    for item in inputs:
        args = item if isinstance(item, (list, tuple)) else [item]
        try:
            expected = canonical_fn(*copy.deepcopy(args))
            if reduce_to_none:
                expected = expected is not None
        except BaseException:
            expected = None
        try:
            actual = candidate_fn(*copy.deepcopy(args))
        except BaseException as exc:
            runtime = runtime or type(exc).__name__
            if len(runtime_evidences) < MAX_EVIDENCES:
                runtime_evidences.append(_evidence(stage, f"{type(exc).__name__}: {exc}"))
            continue
        if reduce_to_none:
            actual = actual is not None
        if match(actual, expected, args, atol=atol, entry_point=entry_point, benchmark=benchmark):
            passed += 1
        elif len(functional_evidences) < MAX_EVIDENCES:
            functional_evidences.append(
                _evidence(stage, f"input={safe_repr(args)} expected {safe_repr(expected)} got {safe_repr(actual)}")
            )
    return {"passed": passed, "total": len(inputs), "runtime": runtime,
            "runtime_evidences": runtime_evidences, "functional_evidences": functional_evidences}


def _harness_result(candidate_namespace: dict, test_code: str, entry_point: str) -> dict:
    """Fallback for tasks without a canonical solution: run the benchmark harness."""
    namespace = dict(candidate_namespace)
    namespace["__name__"] = "harness"
    failure = {"passed": 0, "total": 1, "functional_evidences": [], "runtime_evidences": [], "runtime": None}
    try:
        exec(compile(test_code, "<benchmark>", "exec"), namespace)
    except AssertionError as exc:
        failure["functional_evidences"] = [_evidence("harness", str(exc) or "assertion failed")]
        return failure
    except BaseException as exc:
        failure.update(runtime_evidences=[_evidence("harness", f"{type(exc).__name__}: {exc}")],
                       runtime=type(exc).__name__)
        return failure
    check = namespace.get("check")
    if callable(check):
        try:
            check(candidate_namespace[entry_point])
        except AssertionError as exc:
            failure["functional_evidences"] = [_evidence("check", str(exc) or "assertion failed")]
            return failure
        except BaseException as exc:
            failure.update(runtime_evidences=[_evidence("check", f"{type(exc).__name__}: {exc}")],
                           runtime=type(exc).__name__)
            return failure
    return {"passed": 1, "total": 1, "functional_evidences": [], "runtime_evidences": [], "runtime": None}


def _failed(stage: str, exception: str, message: str, total: int) -> dict:
    return {"base_passed": False, "plus_passed": False, "tc_ok": 0, "tc_fail": total,
            "exception_type": exception, "failure_stage": stage, "error": f"{exception}: {message}"}


def evaluate(payload: dict) -> dict:
    """Execute one candidate and report the four labelled states."""
    code = str(payload.get("code") or "")
    entry_point = str(payload.get("entry_point") or "")
    inputs = decode(payload.get("inputs") or {})
    base_inputs = list(inputs.get("base") or ())
    plus_inputs = list(inputs.get("plus") or ())
    total = len(base_inputs) + len(plus_inputs)
    atol, benchmark = float(payload.get("atol") or 0.0), str(payload.get("benchmark") or "")
    try:
        compiled = compile(code, "<candidate>", "exec")
    except SyntaxError as exc:
        return _failed("syntax", "SyntaxError", f"{exc.msg} (line {exc.lineno})", total)
    namespace: dict[str, Any] = {"__name__": "candidate"}
    try:
        exec(compiled, namespace)
        candidate_fn = namespace[entry_point]
    except BaseException as exc:
        return _failed("runtime", type(exc).__name__, str(exc), total)
    canonical = payload.get("canonical_solution")
    if canonical:
        canonical_ns: dict[str, Any] = {"__name__": "canonical"}
        try:
            exec(compile(str(canonical), "<canonical>", "exec"), canonical_ns)
            canonical_fn = canonical_ns[entry_point]
        except BaseException as exc:
            return {"failure_stage": "infra", "tc_ok": 0, "tc_fail": total,
                    "error": f"canonical solution unusable: {type(exc).__name__}: {exc}"}
        base = _stage(candidate_fn, canonical_fn, base_inputs, "base",
                      entry_point=entry_point, benchmark=benchmark, atol=atol)
        plus = _stage(candidate_fn, canonical_fn, plus_inputs, "plus",
                      entry_point=entry_point, benchmark=benchmark, atol=atol)
    else:
        harness = _harness_result(namespace, str(payload.get("test_code") or ""), entry_point)
        base = {**harness, "passed": 0, "total": 0}
        plus = harness
    tc_ok = base["passed"] + plus["passed"]
    runtime_evidences = base["runtime_evidences"] + plus["runtime_evidences"]
    functional_evidences = base["functional_evidences"] + plus["functional_evidences"]
    base_passed = base["passed"] == base["total"]
    plus_passed = plus["passed"] == plus["total"]
    if runtime_evidences:
        failure_stage, exception_type = "runtime", (base["runtime"] or plus["runtime"] or "Exception")
    elif not base_passed:
        failure_stage, exception_type = "base", None
    elif not plus_passed:
        failure_stage, exception_type = "plus", None
    else:
        failure_stage, exception_type = None, None
    evidences = runtime_evidences + functional_evidences
    return {"base_passed": base_passed, "plus_passed": plus_passed, "tc_ok": tc_ok,
            "tc_fail": max((base["total"] + plus["total"]) - tc_ok, 0),
            "exception_type": exception_type, "failure_stage": failure_stage,
            "error": evidences[0] if evidences else "", "runtime_evidences": runtime_evidences,
            "functional_evidences": functional_evidences}


def main() -> int:
    try:
        result = evaluate(json.load(sys.stdin))
    except BaseException as exc:  # a harness failure, never a candidate label
        result = {"failure_stage": "infra", "error": f"worker crash: {type(exc).__name__}: {exc}"}
    sys.stdout.write(json.dumps(result) + "\n")
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
