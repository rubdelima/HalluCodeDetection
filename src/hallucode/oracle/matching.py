"""Answer comparison rules shared by the oracle worker.

These helpers reproduce the comparison semantics of the frozen corpus
(``src/evaluations/classify.py`` in the origin repository): exact equality
first, then a tolerance comparison, plus the three MBPP-specific rules and the
``find_zero`` polynomial rule for HumanEval. When the benchmark's own harness
already asserts, these helpers are not the oracle; they stay available for the
differential mode and are unit tested on their own.
"""

from __future__ import annotations

from typing import Any

# Tasks whose expected value is reduced to "the candidate returned something".
OUTPUT_NOT_NONE_TASKS = frozenset({"check_str", "text_match_three", "text_starta_endb"})

# Comparison tolerance used when the expected value is a float and no atol is set.
FLOAT_FALLBACK_ATOL = 1e-6


def output_not_none(entry_point: str) -> bool:
    """Historical MBPP rule: only the presence of a return value is checked."""
    return entry_point in OUTPUT_NOT_NONE_TASKS


def is_float_sequence(value: Any) -> bool:
    """True for a float or a flat sequence of floats (the historical `_is_floats`)."""
    if isinstance(value, float):
        return True
    if isinstance(value, (list, tuple)):
        return all(isinstance(item, float) for item in value)
    return False


def poly(coeffs: Any, x: float, value: float) -> float:
    """Evaluate ``sum(c_i * x**i) - value`` for the HumanEval ``find_zero`` task."""
    total = sum(coefficient * (x ** index) for index, coefficient in enumerate(coeffs))
    return total - value


def allclose(actual: Any, expected: Any, atol: float) -> bool:
    """Recursive ``abs(a - b) <= atol``; never raises on absurd integers."""
    if isinstance(actual, (list, tuple)) and isinstance(expected, (list, tuple)):
        if len(actual) != len(expected):
            return False
        return all(allclose(left, right, atol) for left, right in zip(actual, expected))
    if isinstance(actual, float) or isinstance(expected, float):
        try:
            return abs(float(actual) - float(expected)) <= atol
        except (OverflowError, ValueError):
            return False
    if isinstance(actual, (list, tuple)) != isinstance(expected, (list, tuple)):
        return False
    return actual == expected


def match(
    actual: Any,
    expected: Any,
    args: Any,
    *,
    atol: float,
    entry_point: str,
    benchmark: str,
) -> bool:
    """Decide whether one returned value satisfies the benchmark convention."""
    exact = actual == expected
    if benchmark == "mbpp":
        if entry_point == "are_equivalent":
            exact = True
        elif entry_point == "sum_div":
            exact = exact or actual == 0
    if benchmark == "humaneval" and entry_point == "find_zero":
        try:
            coefficients, x = args
            exact = poly(coefficients, x, actual) <= atol
        except Exception:
            exact = False
    effective_atol = atol
    if atol == 0 and is_float_sequence(expected):
        effective_atol = FLOAT_FALLBACK_ATOL
    if not exact and effective_atol != 0:
        exact = allclose(actual, expected, effective_atol)
    return exact


def safe_repr(value: Any, limit: int = 200) -> str:
    """``repr`` that survives values Python refuses to stringify."""
    try:
        text = repr(value)
    except Exception:
        text = "<unrepresentable value>"
    return text if len(text) <= limit else text[:limit] + "..."
