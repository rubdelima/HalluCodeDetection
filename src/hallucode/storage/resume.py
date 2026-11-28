"""Resume keys, effective-version selection and interrupted-tail recovery."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path
from typing import Any

from .jsonl import JsonlError, read_jsonl

KeyFn = Callable[[dict], tuple]


def effective_records(records: Iterable[dict], key_fn: KeyFn) -> dict[tuple, dict]:
    """Latest record wins for each logical key (retry rows do not double count)."""
    resolved: dict[tuple, dict] = {}
    for record in records:
        resolved[key_fn(record)] = record
    return resolved


def completed_keys(path: str | Path, key_fn: KeyFn, *, statuses: Sequence[str] = ("ok",)) -> set[tuple]:
    file_path = Path(path)
    if not file_path.exists():
        return set()
    done: set[tuple] = set()
    for record in read_jsonl(file_path, allow_incomplete_tail=True):
        status = str(record.get("status", "ok"))
        if status in statuses:
            done.add(key_fn(record))
    return done


def failed_records(path: str | Path, key_fn: KeyFn, *, statuses: Sequence[str]) -> list[dict]:
    """Rows eligible for `--retry`: only the latest version per key is considered."""
    file_path = Path(path)
    if not file_path.exists():
        return []
    latest = effective_records(read_jsonl(file_path, allow_incomplete_tail=True), key_fn)
    return [row for row in latest.values() if str(row.get("status", "ok")) in statuses]


def pending_keys(all_keys: Iterable[tuple], done: set[tuple]) -> list[tuple]:
    return [key for key in all_keys if key not in done]


def repair_interrupted_tail(path: str | Path, quarantine_suffix: str = ".corrupt.jsonl") -> dict | None:
    """Detach a trailing partial line before appending. Never edits frozen inputs."""
    file_path = Path(path)
    if not file_path.exists() or file_path.stat().st_size == 0:
        return None
    text = file_path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    if not lines:
        return None
    last = lines[-1]
    try:
        json.loads(last)
        return None
    except json.JSONDecodeError:
        pass
    if not last.endswith("\n"):
        keep = "".join(lines[:-1])
        quarantine = file_path.with_name(file_path.name + quarantine_suffix)
        with quarantine.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({"fragment": last.rstrip("\n")}) + "\n")
        file_path.write_text(keep, encoding="utf-8")
        return {"file": str(file_path), "quarantine": str(quarantine), "bytes": len(last)}
    return None


def require_compatible(saved: dict[str, Any] | None, current: dict[str, Any], *, where: str) -> None:
    """Resuming onto a different effective configuration is a hard error."""
    if not saved:
        return
    differing = sorted(key for key in current if saved.get(key) != current.get(key))
    if differing:
        details = ", ".join(f"{key}: saved={saved.get(key)!r} current={current.get(key)!r}" for key in differing)
        raise JsonlError(f"{where}: incompatible resume configuration -> {details}")
