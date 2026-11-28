"""Presentation helpers for metric and status tables.

Metrics arrive already computed and kept on the internal 0-1 scale; this
module only formats them (percentages with one decimal, no ``%`` sign) and
never derives F1, recall or any other score.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from hallucode.domain.candidates import ALL_LABELS

RECALL_CODES = {"correct": "CR", "functional": "FR", "runtime": "RR", "syntax": "SR"}
METRIC_COLUMNS = ("model", "Acc", "MF1") + tuple(RECALL_CODES[label] for label in ALL_LABELS)


def percent(value: float | None, places: int = 1) -> str:
    """Render a 0-1 metric as ``54.3`` (never ``54.3%``); ``None`` means n/a."""
    if value is None:
        return "-"
    return f"{value * 100:.{places}f}"


def metric_cells(
    name: str,
    *,
    accuracy: float | None,
    macro_f1: float | None,
    recalls: Mapping[str, float | None],
    extra: Mapping[str, object] | None = None,
) -> dict[str, str]:
    """One table-ready row: name, exact-set accuracy, macro F1, per-class recalls."""
    cells = {"model": str(name), "Acc": percent(accuracy), "MF1": percent(macro_f1)}
    for label in ALL_LABELS:
        cells[RECALL_CODES[label]] = percent(recalls.get(label))
    if extra:
        cells.update({str(key): str(value) for key, value in extra.items()})
    return cells


def counts_text(totals: Mapping[str, int]) -> str:
    """Deterministic ``a=1, b=2`` rendering for event/status counters."""
    return ", ".join(f"{key}={totals[key]}" for key in sorted(totals))


def _table(
    rows: Sequence[Mapping[str, object]],
    columns: Sequence[str],
    title: str | None,
):
    from rich.table import Table

    table = Table(title=title, header_style="bold", pad_edge=False)
    for column in columns:
        table.add_column(str(column))
    for row in rows:
        table.add_row(*(str(row.get(column, "-")) for column in columns))
    return table


def metric_table(
    rows: Sequence[Mapping[str, str]],
    *,
    columns: Sequence[str] | None = None,
    title: str | None = None,
):
    """Render rows produced by ``metric_cells`` (or any already formatted rows)."""
    return _table(rows, columns or METRIC_COLUMNS, title)


def status_table(
    rows: Sequence[Mapping[str, object]],
    *,
    columns: Sequence[str] = ("item", "status", "detail"),
    title: str | None = None,
):
    """Render heterogeneous status rows without interpreting the statuses."""
    return _table(rows, columns, title)
