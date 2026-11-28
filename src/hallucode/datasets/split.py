"""Task-grouped split and the historical sampling order that defines `sample_index`.

The algorithm below is a literal port of ``src/dataset/judge_dataset.py`` in the
origin repository, because both the archived partition and the legacy
``sample_index`` enumeration depend on its exact order:

1. ``select_records`` walks the rationale rows in file order, joins the base
   candidate by ``(benchmark, benchmark_id, response_model)`` and sets
   ``level`` to the base row's first level name (``correct`` when empty).
2. ``apply_sampling`` shuffles only the ``correct`` bucket, concatenates
   ``other + correct[:floor(n * correct_size)]`` and shuffles the result; that
   final permutation is the order `sample_index` counts.
3. ``grouped_split`` assigns whole tasks: shuffle tasks with the seed, stable
   sort by group size descending, then greedily append each task to the split
   that minimises squared error on both the primary-label histogram and the
   record count. Ties keep the first of ``train``/``validation``/``test``.

The objective is a greedy approximation, not exact multilabel stratification.
"""

from __future__ import annotations

import math
import random
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence

from hallucode.config.data import SplitConfig

SPLITS = ("train", "validation", "test")


def _row_id(row: dict) -> int:
    """Archived rows carry an integer benchmark id; a missing id fails like ``int(None)``."""
    value = row.get("benchmark_id")
    if value is None:
        raise TypeError("benchmark_id is missing from the archived row")
    return int(value)


def select_records(base_rows: Iterable[dict], judge_rows: Iterable[dict]) -> list[dict]:
    """Join persisted base rows to rationale rows, preserving rationale file order."""
    base_by_key: dict[tuple[str, int, str], dict] = {}
    for row in base_rows:
        base_by_key[(str(row.get("benchmark")), _row_id(row), str(row.get("model")))] = row
    records: list[dict] = []
    for row in judge_rows:
        key = (str(row.get("benchmark")), _row_id(row), str(row.get("response_model")))
        base = base_by_key.get(key)
        if base is None:
            continue
        levels = [str(item.get("level_name", item.get("level", ""))) for item in base.get("levels") or []]
        records.append(
            {
                "benchmark": base.get("benchmark"),
                "benchmark_id": base.get("benchmark_id"),
                "task_id": base.get("task_id") or f"{base.get('benchmark')}/{base.get('benchmark_id')}",
                "level": levels[0] if levels else "correct",
                "levels": levels,
                "explanations": list(row.get("explanations") or []),
                "candidate_id": f"{base.get('benchmark')}:{base.get('benchmark_id')}:{base.get('model')}",
                "judge_model": row.get("judge_model"),
            }
        )
    return records


def apply_sampling(records: Sequence[dict], *, load_size: float = 1.0, correct_size: float = 1.0, seed: int = 42) -> list[dict]:
    """Historical sampling: the returned order is the `sample_index` enumeration."""
    if not records:
        return []
    if not 0 <= correct_size <= 1:
        raise ValueError("correct_size must be in [0, 1]")
    if not 0 < load_size <= 1:
        raise ValueError("dataset_load must be in (0, 1]")
    rng = random.Random(seed)
    correct = [item for item in records if item.get("level") == "correct"]
    other = [item for item in records if item.get("level") != "correct"]
    rng.shuffle(correct)
    selected = other + correct[: math.floor(len(correct) * correct_size)]
    rng.shuffle(selected)
    return selected[: max(1, math.ceil(len(selected) * load_size))]


def _split_targets(records: Sequence[dict], config: SplitConfig) -> tuple[dict[str, int], dict[str, float], dict[str, dict[str, float]], dict[str, float]]:
    totals = Counter(str(record.get("level", "correct")) for record in records)
    labels = sorted(totals)
    fractions = {"train": 1.0 - config.validation - config.test, "validation": config.validation, "test": config.test}
    label_targets = {
        split: {label: totals[label] * fractions[split] for label in labels} for split in SPLITS
    }
    record_targets = {split: len(records) * fractions[split] for split in SPLITS}
    return totals, fractions, label_targets, record_targets


def grouped_split(records: Sequence[dict], config: SplitConfig) -> dict[str, str]:
    """Assign whole tasks to splits; returns ``task_id -> split``."""
    by_task: dict[str, list[int]] = defaultdict(list)
    for index, record in enumerate(records):
        by_task[str(record.get("task_id"))].append(index)
    total_tasks = len(by_task)
    if total_tasks == 0:
        return {}
    n_test = max(1, round(total_tasks * config.test))
    n_val = max(1, round(total_tasks * config.validation))
    if n_test + n_val >= total_tasks:
        n_test = 1
        n_val = 1 if total_tasks > 2 else 0
    task_targets = {"train": total_tasks - n_val - n_test, "validation": n_val, "test": n_test}
    totals, _, label_targets, record_targets = _split_targets(records, config)
    labels = sorted(totals)
    split_labels: dict[str, Counter[str]] = {split: Counter() for split in SPLITS}
    split_records: Counter[str] = Counter()
    split_tasks: Counter[str] = Counter()
    unique_tasks = list(by_task)
    rng = random.Random(config.seed)
    rng.shuffle(unique_tasks)
    unique_tasks.sort(key=lambda task: len(by_task[task]), reverse=True)

    def score(task: str, candidate: str) -> float:
        group_labels = Counter(str(records[index].get("level", "correct")) for index in by_task[task])
        class_score = 0.0
        for name in SPLITS:
            for label in labels:
                observed = split_labels[name][label] + (group_labels[label] if name == candidate else 0)
                class_score += ((observed - label_targets[name][label]) ** 2) / max(label_targets[name][label], 1.0)
        size_score = 0.0
        for name in SPLITS:
            observed = split_records[name] + (len(by_task[task]) if name == candidate else 0)
            size_score += ((observed - record_targets[name]) ** 2) / max(record_targets[name], 1.0)
        return class_score + size_score

    split_of: dict[str, str] = {}
    for task in unique_tasks:
        candidates = [split for split in SPLITS if split_tasks[split] < task_targets[split]]
        if not candidates:  # degraded tiny corpora: keep every task assignable
            candidates = list(SPLITS)
        chosen = min(candidates, key=lambda split: score(task, split))
        split_of[task] = chosen
        split_tasks[chosen] += 1
        split_records[chosen] += len(by_task[task])
        split_labels[chosen].update(str(records[index].get("level", "correct")) for index in by_task[task])
    return split_of


def assign_splits(records: Sequence[dict], config: SplitConfig) -> list[tuple[dict, str]]:
    """Pair each record with its split, preserving the input record order."""
    split_of = grouped_split(records, config)
    return [(record, split_of[str(record.get("task_id"))]) for record in records]


def split_tasks(task_ids: Sequence[str], config: SplitConfig | None = None) -> dict[str, str]:
    """Task-only wrapper: deterministic and exact when group sizes and labels are uniform.

    Reproducing the archived 366/84/113 partition requires the record list, because
    the greedy objective reads each task's primary-label histogram and record count.
    """
    config = config or SplitConfig()
    records = [
        {"task_id": str(task_id), "level": "correct", "levels": ["correct"]} for task_id in dict.fromkeys(task_ids)
    ]
    return grouped_split(records, config)
