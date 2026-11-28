"""Task-clustered bootstrap for the frozen analyses.

Only the estimators the analyses actually use are implemented: a resampled
ratio of sums, a paired difference of two arms that share the same draws, and
a multilabel report resampled by task.  Rows of one task always travel
together, because several candidates belong to the same programming task.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from hallucode.domain.candidates import ALL_LABELS

DRAWS = 10_000
SEED = 20261124  # frozen RQ1/RQ2/static seed


@dataclass(frozen=True)
class TaskIndex:
    """Rows grouped by task: ``codes[i]`` indexes the sorted unique task list."""

    task_ids: tuple[str, ...]
    codes: np.ndarray

    @classmethod
    def of(cls, task_ids: Sequence[str]) -> "TaskIndex":
        order = {task: code for code, task in enumerate(sorted(set(task_ids)))}
        return cls(tuple(sorted(order)), np.asarray([order[task] for task in task_ids], dtype=np.int64))

    @property
    def n_tasks(self) -> int:
        return len(self.task_ids)


def draw_counts(n_tasks: int, *, draws: int = DRAWS, seed: int = SEED) -> np.ndarray:
    """Multiplicity of every task in each draw; each draw selects ``n_tasks`` tasks with replacement."""
    if n_tasks < 1 or draws < 1:
        raise ValueError("n_tasks and draws must be positive")
    rng = np.random.default_rng(seed)
    picks = rng.integers(0, n_tasks, size=(draws, n_tasks))
    counts = np.zeros((draws, n_tasks), dtype=np.int32)
    np.add.at(counts, (np.repeat(np.arange(draws), n_tasks), picks.ravel()), 1)
    return counts


def _task_sums(values: np.ndarray, codes: np.ndarray, n_tasks: int) -> np.ndarray:
    return np.bincount(codes, weights=values, minlength=n_tasks)


def resample_ratio(
    numerator: np.ndarray,
    denominator: np.ndarray,
    index: TaskIndex,
    *,
    draws: int = DRAWS,
    seed: int = SEED,
    counts: np.ndarray | None = None,
) -> np.ndarray:
    """Per-draw ratio ``sum(numerator) / sum(denominator)`` over the resampled tasks."""
    weights = counts if counts is not None else draw_counts(index.n_tasks, draws=draws, seed=seed)
    top = weights @ _task_sums(np.asarray(numerator, dtype=float), index.codes, index.n_tasks)
    bottom = weights @ _task_sums(np.asarray(denominator, dtype=float), index.codes, index.n_tasks)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(bottom == 0, np.nan, top / bottom)


def paired_delta(
    arm_a: np.ndarray,
    arm_b: np.ndarray,
    index: TaskIndex,
    *,
    draws: int = DRAWS,
    seed: int = SEED,
    counts: np.ndarray | None = None,
) -> np.ndarray:
    """Mean(a) - mean(b) per draw, with both arms sharing exactly the same task draws."""
    weights = counts if counts is not None else draw_counts(index.n_tasks, draws=draws, seed=seed)
    codes = index.codes
    values_a = np.asarray(arm_a, dtype=float)
    values_b = np.asarray(arm_b, dtype=float)
    total = weights @ _task_sums(np.ones_like(values_a), codes, index.n_tasks)
    top = weights @ (_task_sums(values_a, codes, index.n_tasks) - _task_sums(values_b, codes, index.n_tasks))
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(total == 0, np.nan, top / total)


def multilabel_draws(
    references: Sequence[frozenset[str]],
    predictions: Sequence[frozenset[str]],
    index: TaskIndex,
    *,
    labels: Sequence[str] = ALL_LABELS,
    draws: int = DRAWS,
    seed: int = SEED,
    counts: np.ndarray | None = None,
) -> dict[str, np.ndarray]:
    """Bootstrap exact-set accuracy, macro F1/recall and per-label scores, clustered by task."""
    if len(references) != len(predictions) or len(references) != len(index.codes):
        raise ValueError("references, predictions and task index must have the same length")
    n_tasks, n_rows = index.n_tasks, len(references)
    truth = np.zeros((n_rows, len(labels)), dtype=bool)
    guess = np.zeros_like(truth)
    for row, (reference, prediction) in enumerate(zip(references, predictions)):
        truth[row] = [label in reference for label in labels]
        guess[row] = [label in prediction for label in labels]
    weights = counts if counts is not None else draw_counts(n_tasks, draws=draws, seed=seed)

    def summed(matrix: np.ndarray) -> np.ndarray:
        stacked = np.stack([matrix[:, j].astype(float) for j in range(matrix.shape[1])], axis=1)
        return np.stack([_task_sums(stacked[:, j], index.codes, n_tasks) for j in range(stacked.shape[1])], axis=1)

    tp = weights @ summed(truth & guess)
    fp = weights @ summed(guess & ~truth)
    fn = weights @ summed(truth & ~guess)
    exact = np.all(truth == guess, axis=1).astype(float)
    rows_per_task = _task_sums(np.ones(n_rows), index.codes, n_tasks)
    exact_draws = (weights @ _task_sums(exact, index.codes, n_tasks)) / (weights @ rows_per_task)
    denominator = 2 * tp + fp + fn
    with np.errstate(divide="ignore", invalid="ignore"):
        f1 = np.where(denominator == 0, 0.0, 2 * tp / denominator)
        recall = np.where(tp + fn == 0, np.nan, tp / np.maximum(tp + fn, 1))
    present = ~np.isnan(recall)
    recall_sum = np.where(present, recall, 0.0).sum(axis=1)
    recall_count = present.sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        macro_recall = np.where(recall_count == 0, np.nan, recall_sum / np.maximum(recall_count, 1))
    result = {"exact_set_accuracy": exact_draws, "macro_f1": f1.mean(axis=1), "macro_recall": macro_recall}
    for column, label in enumerate(labels):
        result[f"f1:{label}"] = f1[:, column]
        result[f"recall:{label}"] = recall[:, column]
    return result


def percentile_ci(values: np.ndarray, level: float = 0.95) -> tuple[float | None, float | None]:
    """Percentile interval; NaN draws are dropped, and an all-NaN sample has no interval."""
    finite = np.asarray(values, dtype=float)
    finite = finite[~np.isnan(finite)]
    if finite.size == 0:
        return None, None
    tail = (1.0 - level) / 2.0 * 100.0
    low, high = np.percentile(finite, [tail, 100.0 - tail])
    return float(low), float(high)


__all__ = ["DRAWS", "SEED", "TaskIndex", "draw_counts", "multilabel_draws", "paired_delta", "percentile_ci", "resample_ratio"]
