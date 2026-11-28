"""Append-oriented JSONL access with explicit corruption errors."""

from __future__ import annotations

import gzip
import json
import os
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any


class JsonlError(ValueError):
    """A line could not be consumed; the message carries path and line number."""


def _open_text(path: Path, mode: str):
    if str(path).endswith(".gz"):
        return gzip.open(path, mode + "t", encoding="utf-8")
    return path.open(mode, encoding="utf-8")


def read_jsonl(path: str | Path, *, allow_incomplete_tail: bool = False) -> Iterator[dict]:
    """Iterate records. Invalid JSON is never silently skipped."""
    file_path = Path(path)
    if not file_path.exists():
        raise JsonlError(f"result file not found: {file_path}")
    lines = _open_text(file_path, "r").read().splitlines()
    for number, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            record = json.loads(stripped)
        except json.JSONDecodeError as exc:
            if allow_incomplete_tail and number == len(lines):
                return
            raise JsonlError(f"{file_path}:{number}: invalid JSON ({exc.msg})") from exc
        yield record


def load_jsonl(path: str | Path) -> list[dict]:
    return list(read_jsonl(path))


def write_json_atomic(path: str | Path, payload: Any) -> None:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = file_path.with_name(file_path.name + ".tmp")
    temporary.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, file_path)


class JsonlWriter:
    """Single writer for one result file; flush on demand, close in `finally`."""

    def __init__(self, path: str | Path, *, flush_every: int = 1):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._handle = _open_text(self.path, "a")
        self._flush_every = max(1, flush_every)
        self._pending = 0
        self.closed = False

    def write(self, record: dict) -> None:
        if self.closed:
            raise JsonlError(f"writer already closed: {self.path}")
        self._handle.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
        self._pending += 1
        if self._pending >= self._flush_every:
            self.flush()

    def write_many(self, records: Iterable[dict]) -> None:
        for record in records:
            self.write(record)

    def flush(self) -> None:
        self._handle.flush()
        self._pending = 0

    def close(self) -> None:
        if not self.closed:
            self._handle.flush()
            self._handle.close()
            self.closed = True

    def __enter__(self) -> "JsonlWriter":
        return self

    def __exit__(self, *exc_info) -> None:
        self.close()
