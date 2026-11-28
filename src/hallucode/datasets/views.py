"""Test-split views: unique candidates, one explanation per teacher, legacy indices.

Three different populations are used by different consumers, and conflating them
is a reproducibility bug:

* ``unique_candidates`` — one row per produced program (first occurrence wins).
  The static-feedback condition classifies this population.
* ``per_teacher_views`` — one explanation per candidate for each teacher.
  Rationale training reads these; a candidate never gets two rows from one teacher.
* ``sample_index_map`` — the rationale-expanded repeated view in **sampled record
  order**. ``sample_index`` in ``evaluation_results.jsonl`` and in
  ``sample_indices.csv`` is the position of a (candidate, teacher) row inside the
  test split of that view; it is neither the task id nor the candidate id. On the
  packaged corpus it has 3,729 entries and matches the archived CSV exactly, but it
  can only be rebuilt from the sampled records (``datasets.split``), because the
  frozen rationale file order is not the sampled order.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import Any

from hallucode.domain.judgments import Rationale


def _field(item: Any, name: str, default: Any = None) -> Any:
    if isinstance(item, dict):
        return item.get(name, default)
    return getattr(item, name, default)


def _candidate_id(record: Any) -> str:
    candidate = getattr(record, "candidate", None)
    if candidate is not None:
        return str(candidate.candidate_id)
    return str(_field(record, "candidate_id", ""))


def _task_id(record: Any) -> str:
    candidate = getattr(record, "candidate", None)
    if candidate is not None:
        return str(candidate.task_id)
    return str(_field(record, "task_id", ""))


def unique_candidates(records: Sequence) -> list:
    """Keep the first record for each candidate id, preserving input order."""
    seen: set[str] = set()
    unique: list = []
    for record in records:
        candidate_id = _candidate_id(record)
        if candidate_id in seen:
            continue
        seen.add(candidate_id)
        unique.append(record)
    return unique


def _rationales_by_candidate(rationales: Iterable[Rationale | dict]) -> dict[str, list]:
    grouped: dict[str, list] = {}
    for rationale in rationales:
        grouped.setdefault(str(_field(rationale, "candidate_id", "")), []).append(rationale)
    return grouped


def expanded_view(records: Sequence, rationales: Iterable[Rationale | dict]) -> list[tuple[Any, Any]]:
    """(record, rationale) pairs driven by record order, one pair per explanation."""
    grouped = _rationales_by_candidate(rationales)
    pairs: list[tuple[Any, Any]] = []
    for record in records:
        for rationale in grouped.get(_candidate_id(record), ()):
            pairs.append((record, rationale))
    return pairs


def per_teacher_views(records: Sequence, rationales: Iterable[Rationale | dict]) -> dict[str, list]:
    """One record per candidate for each teacher, preserving record order."""
    views: dict[str, list] = {}
    seen: dict[str, set[str]] = {}
    for record, rationale in expanded_view(records, rationales):
        teacher = str(_field(rationale, "teacher", "") or "unknown")
        candidate_id = _candidate_id(record)
        if candidate_id in seen.setdefault(teacher, set()):
            continue
        seen[teacher].add(candidate_id)
        views.setdefault(teacher, []).append(record)
    return views


def sample_index_map(records: Sequence, splits: dict[str, str] | None = None, split: str = "test") -> dict[int, str]:
    """Legacy index -> candidate id over the sampled, rationale-expanded rows."""
    rows = records
    if splits is not None:
        rows = [record for record in records if splits.get(_task_id(record)) == split]
    return {index: _candidate_id(record) for index, record in enumerate(rows)}
