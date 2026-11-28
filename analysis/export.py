"""CSV/JSON writers for derived analysis outputs.

All computation happens on unrounded floats.  Rounding is applied exactly once,
inside the rendering helpers below; nothing reads a rounded value back.
"""

from __future__ import annotations

import csv
import json
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

DIGITS = 6


def ensure_dir(path: str | Path) -> Path:
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def _render(value, digits: int):
    if value is None:
        return ""
    if isinstance(value, float):
        return round(value, digits)
    return value


def _rounded(payload, digits: int):
    if isinstance(payload, float):
        return round(payload, digits)
    if isinstance(payload, Mapping):
        return {key: _rounded(value, digits) for key, value in payload.items()}
    if isinstance(payload, (list, tuple)):
        return [_rounded(value, digits) for value in payload]
    return payload


def write_csv(path: str | Path, columns: Sequence[str], rows: Iterable[Mapping], *, digits: int = DIGITS) -> Path:
    """Write ``rows`` with a fixed column order; floats are rounded only here."""
    target = Path(path)
    ensure_dir(target.parent)
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(list(columns))
        for row in rows:
            writer.writerow([_render(row.get(column), digits) for column in columns])
    return target


def write_json(path: str | Path, payload, *, digits: int = DIGITS) -> Path:
    """Write JSON with sorted keys; floats are rounded only here."""
    target = Path(path)
    ensure_dir(target.parent)
    target.write_text(json.dumps(_rounded(payload, digits), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return target


def format_percent(value: float | None, digits: int = 1) -> str:
    """Human-facing percentage used by the console summaries only."""
    return "n/a" if value is None else f"{value * 100.0:.{digits}f}"


__all__ = ["DIGITS", "ensure_dir", "format_percent", "write_csv", "write_json"]
