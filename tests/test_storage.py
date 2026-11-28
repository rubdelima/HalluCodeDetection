"""Durable JSONL writes, resume keys and interrupted-tail recovery."""

from __future__ import annotations

import json

import pytest

from hallucode.storage.jsonl import (
    JsonlError,
    JsonlWriter,
    load_jsonl,
    read_jsonl,
    write_json_atomic,
)
from hallucode.storage.resume import (
    completed_keys,
    effective_records,
    failed_records,
    pending_keys,
    repair_interrupted_tail,
    require_compatible,
)

KEY = lambda row: (row["id"],)


def test_writer_roundtrip_and_atomic_json(tmp_path):
    path = tmp_path / "rows.jsonl"
    with JsonlWriter(path) as writer:
        writer.write({"id": 1, "status": "ok"})
        writer.write({"id": 2, "status": "backend_error"})
    assert [row["id"] for row in load_jsonl(path)] == [1, 2]
    target = tmp_path / "state.json"
    write_json_atomic(target, {"a": 1})
    assert json.loads(target.read_text()) == {"a": 1}


def test_invalid_line_reports_path_and_line(tmp_path):
    path = tmp_path / "rows.jsonl"
    path.write_text('{"id": 1}\nnot json\n', encoding="utf-8")
    with pytest.raises(JsonlError) as excinfo:
        list(read_jsonl(path))
    assert str(path) in str(excinfo.value) and ":2:" in str(excinfo.value)


def test_resume_uses_latest_version_and_ignores_retried_failures(tmp_path):
    path = tmp_path / "rows.jsonl"
    rows = [
        {"id": 1, "status": "parse_error", "try": 1},
        {"id": 1, "status": "ok", "try": 2},
        {"id": 2, "status": "backend_error", "try": 1},
    ]
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    assert completed_keys(path, KEY) == {(1,)}
    latest = effective_records(read_jsonl(path), KEY)
    assert latest[(1,)]["try"] == 2
    assert [row["id"] for row in failed_records(path, KEY, statuses=("backend_error",))] == [2]
    assert pending_keys([(1,), (2,), (3,)], {(1,)}) == [(2,), (3,)]


def test_interrupted_tail_is_quarantined_before_append(tmp_path):
    path = tmp_path / "rows.jsonl"
    path.write_text('{"id": 1}\n{"id": 2', encoding="utf-8")
    report = repair_interrupted_tail(path)
    assert report and report["quarantine"].endswith(".corrupt.jsonl")
    assert path.read_text(encoding="utf-8") == '{"id": 1}\n'
    with JsonlWriter(path) as writer:
        writer.write({"id": 3})
    assert [row["id"] for row in load_jsonl(path)] == [1, 3]
    assert repair_interrupted_tail(path) is None


def test_incompatible_resume_configuration_is_rejected():
    require_compatible({"model": "a", "temperature": 0.0}, {"model": "a", "temperature": 0.0}, where="x")
    with pytest.raises(JsonlError) as excinfo:
        require_compatible({"model": "a"}, {"model": "b"}, where="phase")
    assert "incompatible" in str(excinfo.value)
