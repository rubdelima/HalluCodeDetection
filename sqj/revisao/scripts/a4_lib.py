"""Shared helpers for the A4 label-semantics / metrics audit.

Read-only over the frozen artifacts. No model inference, no training.
"""
from __future__ import annotations

import json
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Iterator

REPO = Path(__file__).resolve().parents[3]
EVALPLUS = REPO / "data" / "results" / "evalplus"
BASE = EVALPLUS / "dataset_base.json"
EVAL_RESULTS = EVALPLUS / "evaluation_results.jsonl"
PHASE7 = EVALPLUS / "phase7" / "classification_with_tools.jsonl"
JUDGE = EVALPLUS / "judge" / "dataset_judge.jsonl"
OUT = REPO / "sqj" / "revisao"

LEVELS = ("syntax", "runtime", "functional", "correct")


def iter_jsonl(path: Path) -> Iterator[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        for lineno, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:  # pragma: no cover - integrity probe
                raise SystemExit(f"{path}:{lineno}: invalid JSON ({exc})") from exc


def load_rows(path: Path = BASE) -> list[dict[str, Any]]:
    rows = list(iter_jsonl(path))
    return rows


def level_names(row: dict[str, Any]) -> frozenset[str]:
    return frozenset(lv["level_name"] for lv in row.get("levels") or [])


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def pct(num: float, den: float, digits: int = 2) -> str:
    if not den:
        return "n/a"
    return f"{100.0 * num / den:.{digits}f}%"


def table(headers: list[str], rows: Iterable[Iterable[Any]], align: str | None = None) -> str:
    rows = [[str(c) for c in r] for r in rows]
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))
    aligns = align or ("l" + "r" * (len(headers) - 1))
    out = ["| " + " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)) + " |"]
    out.append("| " + " | ".join(
        ("-" * widths[i]) if aligns[i] == "l" else ("-" * max(3, widths[i] - 1) + ":")
        for i in range(len(headers))
    ) + " |")
    for row in rows:
        out.append("| " + " | ".join(
            cell.ljust(widths[i]) if aligns[i] == "l" else cell.rjust(widths[i])
            for i, cell in enumerate(row)
        ) + " |")
    return "\n".join(out)
