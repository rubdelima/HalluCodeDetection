"""Shared constructors for the oracle tests (kept out of the test module for the line budget)."""

from __future__ import annotations

from hallucode.domain.tasks import BODY, OracleTask, TaskSpec

_TASK_VALUES = {"task_id": "HumanEval/0", "benchmark": "humaneval", "entry_point": "add",
               "prompt": 'def add(a, b):\n    """Return the sum."""\n',
               "signature": "def add(a, b):", "completion_mode": BODY}
_ORACLE_VALUES = {"test_code": "def check(candidate):\n    assert candidate(1, 2) == 3\n",
                  "base_input": ((1, 2),), "plus_input": ((0, 0), (3, 4)), "atol": 0.0,
                  "canonical_solution": 'def add(a, b):\n    """Return the sum."""\n    return a + b\n'}


def make_task(**overrides) -> TaskSpec:
    return TaskSpec(**{**_TASK_VALUES, **overrides})


def make_oracle_task(**overrides) -> OracleTask:
    spec = overrides.pop("spec", make_task())
    return OracleTask(spec=spec, **{**_ORACLE_VALUES, **overrides})
