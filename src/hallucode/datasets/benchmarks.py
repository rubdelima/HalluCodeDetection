"""Benchmark loading: the public task view plus the oracle-only execution data.

EvalPlus is imported lazily inside `load_benchmarks` so importing this module
never loads the benchmark package. HumanEval+ entries expose their test code
under ``test``; MBPP+ entries expose it under ``assertion`` (verified locally).
HumanEval is a completion task (the prompt ends inside the signature/docstring,
so the model writes the body); MBPP is a full-function task.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any

from hallucode.domain.tasks import BODY, FULL, HUMANEVAL, MBPP, OracleTask, TaskSpec

# A single-line ``def name(...) -> T:`` declaration inside the prompt.
_SIGNATURE_RE = re.compile(r"^(?P<signature>\s*def\s+\w+\s*\(.*\)\s*(?:->\s*[^:]+)?\s*:)\s*$", re.MULTILINE)

_COMPLETION_MODE = {HUMANEVAL: BODY, MBPP: FULL}


def signature_from_prompt(prompt: str) -> str:
    """Return the first ``def ...:`` line of a prompt, whitespace-normalised."""
    match = _SIGNATURE_RE.search(prompt or "")
    return " ".join(match.group("signature").split()) if match else ""


def _loader(name: str):
    from evalplus.data import get_human_eval_plus, get_mbpp_plus

    loaders = {HUMANEVAL: get_human_eval_plus, MBPP: get_mbpp_plus}
    try:
        return loaders[name]
    except KeyError as exc:
        raise ValueError(f"unknown benchmark {name!r}; expected {sorted(loaders)}") from exc


def _test_code(problem: Mapping[str, Any]) -> str:
    """The benchmark's own harness: ``test`` for HumanEval+, ``assertion`` for MBPP+."""
    for key in ("test", "assertion"):
        value = problem.get(key)
        if value:
            return str(value)
    raise ValueError(f"benchmark entry has no test code: {sorted(problem)}")


def oracle_task(benchmark: str, task_id: str, problem: Mapping[str, Any]) -> OracleTask:
    """Build one oracle task from an EvalPlus problem dictionary."""
    prompt = str(problem.get("prompt") or "")
    spec = TaskSpec(
        task_id=str(task_id),
        benchmark=benchmark,
        prompt=prompt,
        entry_point=str(problem.get("entry_point") or ""),
        signature=signature_from_prompt(prompt),
        completion_mode=_COMPLETION_MODE[benchmark],
    )
    canonical = problem.get("canonical_solution")
    return OracleTask(
        spec=spec,
        test_code=_test_code(problem),
        base_input=tuple(problem.get("base_input") or ()),
        plus_input=tuple(problem.get("plus_input") or ()),
        atol=float(problem.get("atol") or 0.0),
        canonical_solution=None if canonical is None else prompt + str(canonical),
    )


def load_benchmarks(names: Sequence[str], task_ids: Sequence[str] = ()) -> dict[str, OracleTask]:
    """Load the requested benchmarks, keeping EvalPlus task order."""
    wanted = tuple(task_ids)
    selected: dict[str, OracleTask] = {}
    for name in names:
        problems = _loader(name)()
        for task_id, problem in problems.items():
            if wanted and task_id not in wanted:
                continue
            selected[str(task_id)] = oracle_task(name, str(task_id), problem)
    return selected


def public_tasks(tasks: Mapping[str, OracleTask]) -> dict[str, TaskSpec]:
    """Strip execution data, leaving only what a prompt builder may receive."""
    return {task_id: task.spec for task_id, task in tasks.items()}


def select_task_ids(tasks: Mapping[str, OracleTask], task_ids: Sequence[str], limit: int | None = None) -> list[str]:
    """Explicit task selection (unknown ids are an error) with an optional limit."""
    if task_ids:
        missing = [task_id for task_id in task_ids if task_id not in tasks]
        if missing:
            raise KeyError(f"unknown task ids: {missing[:10]}")
        ordered = list(task_ids)
    else:
        ordered = list(tasks)
    return ordered[:limit] if limit else ordered
