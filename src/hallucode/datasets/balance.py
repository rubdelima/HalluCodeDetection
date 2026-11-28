"""Train-only class balancing: downsampling, never duplication.

Applies after the task-grouped split and only to rows the caller already
selected as ``train``. Syntax rows are excluded when configured, remaining rows
are bucketed by their primary label (``runtime`` before ``functional`` before
``correct``) and each bucket is truncated to ``scale * weight``. Validation and
test are never touched; when a record is passed with a non-train ``split``
marker it is ignored.
"""

from __future__ import annotations

import random
from collections.abc import Sequence

from hallucode.config.data import BalanceConfig

BALANCE_LABELS = ("runtime", "functional", "correct")


def primary_label(labels: Sequence[str] | frozenset[str] | set[str] | None) -> str:
    """Primary-label reduction used by the historical buckets."""
    values = set(labels or ())
    for label in BALANCE_LABELS:
        if label in values:
            return label
    return "correct" if "correct" in values else "other"


def _labels_of(record) -> set[str]:
    levels = getattr(record, "reference", None)
    if levels is not None:
        return {str(label) for label in levels.labels}
    if isinstance(record, dict):
        values = record.get("levels")
        if values is None:
            values = record.get("labels")
        return {str(value) for value in (values or ())}
    return {str(label) for label in getattr(record, "labels", ()) or ()}


def _split_of(record) -> str | None:
    if isinstance(record, dict):
        return record.get("split")
    extra = getattr(record, "extra", None) or {}
    return extra.get("split")


def balance_train(records: Sequence, config: BalanceConfig, *, seed: int = 42) -> list:
    """Return the balanced train rows (empty when balancing is disabled)."""
    if not config.enabled:
        return list(records)
    ratios = dict(zip(BALANCE_LABELS, config.ratios))
    if any(weight < 0 for weight in config.ratios) or not any(weight > 0 for weight in config.ratios):
        raise ValueError("balance ratios are runtime:functional:correct and need one positive weight")
    train = [record for record in records if _split_of(record) in (None, "train")]
    buckets: dict[str, list[int]] = {label: [] for label in BALANCE_LABELS}
    for index, record in enumerate(train):
        labels = _labels_of(record)
        if config.exclude_syntax and "syntax" in labels:
            continue
        label = primary_label(labels)
        if label in buckets:
            buckets[label].append(index)
    weights = [(label, ratios[label]) for label in BALANCE_LABELS if ratios[label] > 0]
    scale = min(len(buckets[label]) // weight for label, weight in weights)
    if scale < 1:
        available = ", ".join(f"{label}={len(buckets[label])}" for label, _ in weights)
        raise ValueError(f"unable to build the requested balanced train split; available: {available}")
    rng = random.Random(seed)
    selected: list[int] = []
    for label, weight in weights:
        indices = list(buckets[label])
        rng.shuffle(indices)
        selected.extend(indices[: scale * weight])
    rng.shuffle(selected)
    return [train[index] for index in selected]
