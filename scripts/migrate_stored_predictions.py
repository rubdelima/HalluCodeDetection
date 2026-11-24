"""Migrate stored detector predictions to the corrected extraction rules.

Background
----------
The extraction layer in ``src/models/base.py`` discarded valid answers in three
ways before this migration:

1. only the first fenced block was inspected, so a ```json answer that came
   after a ```python block with the analysed code was lost;
2. invalid JSON escapes (LaTeX such as ``$2^n \\pmod{p}$``) aborted parsing of
   an otherwise valid payload;
3. ``{"levels": []}``, the models' way of saying "no hallucination", was stored
   as an empty prediction and scored as "predicted nothing".

This script rewrites ``predicted_levels``/``correct``/``judge_response.analysis``
from the raw response already stored in the file. No model is called.

Rows whose raw response is genuinely empty (the old Ollama server ignored
``think=False`` for gpt-oss and truncated the answer before any content was
emitted) are **removed** so that a later ``--evaluate`` run regenerates them.
Exactly which rows are removed is written to the report.

Usage
-----
    PYTHONPATH=. uv run python scripts/migrate_stored_predictions.py            # dry run
    PYTHONPATH=. uv run python scripts/migrate_stored_predictions.py --apply    # write

Every applied migration leaves a ``.bak-migration-<timestamp>`` copy next to the
original file.
"""

from __future__ import annotations

import argparse
import collections
import json
import shutil
import time
from pathlib import Path
from typing import Any

from src.models.base import BaseModelHandler, _normalise_empty_levels
from src.schemas.dataset import JudgeExplanation

TARGETS = [
    {
        "name": "phase4",
        "path": Path("data/results/evalplus/evaluation_results.jsonl"),
        "key": "sample_index",
        "model_field": "model_id",
    },
    {
        "name": "phase7_hosted",
        "path": Path("data/results/evalplus/phase7/classification_with_tools.jsonl"),
        "key": "sample_id",
        "model_field": "model_id",
    },
    {
        "name": "phase7_local",
        "path": Path(
            "/mnt/ssd/HalluCode/results/phase7_local_tools/"
            "classification_with_tools.jsonl"
        ),
        "key": "sample_id",
        "model_field": "model_id",
    },
]


def _load(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _parse(raw: str) -> list[JudgeExplanation] | None:
    payload = BaseModelHandler._extract_json_payload(raw) if raw else None
    if payload is None:
        return None
    entries: list[JudgeExplanation] = []
    raw_levels = payload.get("levels")
    if isinstance(raw_levels, list):
        for entry in raw_levels:
            if isinstance(entry, dict) and isinstance(entry.get("level"), str):
                entries.append(
                    JudgeExplanation(
                        level=entry["level"].lower(),
                        explanation=entry.get("explanation")
                        if isinstance(entry.get("explanation"), str)
                        else "",
                    )
                )
    return _normalise_empty_levels(entries, payload)


def migrate(target: dict[str, Any], apply: bool) -> dict[str, Any]:
    path: Path = target["path"]
    key_field: str = target["key"]
    model_field: str = target["model_field"]
    raw_rows = _load(path)

    stats: collections.Counter[str] = collections.Counter()
    dropped: list[dict[str, Any]] = []
    out: list[dict[str, Any]] = []
    seen: dict[tuple[str, Any], int] = {}

    for row in raw_rows:
        identity = (row[model_field], row[key_field])
        if identity in seen:
            stats["duplicates_removed"] += 1
            out[seen[identity]] = row  # last write wins, like a resumed run
            continue
        seen[identity] = len(out)
        out.append(row)

    migrated: list[dict[str, Any]] = []
    for row in out:
        stored = row.get("predicted_levels") or []
        if stored:
            stats["already_valid"] += 1
            migrated.append(row)
            continue

        judge = row.get("judge_response") or {}
        raw_text = judge.get("raw_response") if isinstance(judge, dict) else ""
        levels = _parse(raw_text or "")
        if not levels:
            stats["dropped_no_valid_payload"] += 1
            dropped.append(
                {
                    "model_id": row[model_field],
                    key_field: row[key_field],
                    "expected_levels": row.get("expected_levels"),
                    "raw_len": len(raw_text or ""),
                }
            )
            continue

        predicted = [entry.level for entry in levels]
        row = dict(row)
        row["predicted_levels"] = predicted
        row["correct"] = sorted(predicted) == sorted(row.get("expected_levels") or [])
        if isinstance(judge, dict):
            judge = dict(judge)
            judge["analysis"] = {
                "levels": [
                    {"level": entry.level, "explanation": entry.explanation}
                    for entry in levels
                ]
            }
            row["judge_response"] = judge
        stats["recovered_from_raw"] += 1
        migrated.append(row)

    report = {
        "target": target["name"],
        "path": str(path),
        "rows_before": len(raw_rows),
        "rows_after": len(migrated),
        "stats": dict(stats),
        "dropped_rows": dropped,
        "applied": apply,
    }

    if apply:
        stamp = time.strftime("%Y%m%d-%H%M%S")
        backup = path.with_suffix(path.suffix + f".bak-migration-{stamp}")
        # copy2/copy both try to preserve timestamps or mode; the external SSD
        # (exFAT/NTFS) rejects those syscalls. copyfile keeps the bytes.
        shutil.copyfile(path, backup)
        tmp = path.with_suffix(path.suffix + ".tmp")
        with tmp.open("w", encoding="utf-8") as handle:
            for row in migrated:
                handle.write(json.dumps(row, ensure_ascii=True) + "\n")
        tmp.replace(path)
        report["backup"] = str(backup)

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Write the migrated files.")
    parser.add_argument(
        "--report-dir",
        type=Path,
        default=Path("artifacts/reprocessed"),
    )
    parser.add_argument(
        "--only",
        action="append",
        choices=[t["name"] for t in TARGETS],
        help="Restrict the migration to one target (repeatable).",
    )
    args = parser.parse_args()
    args.report_dir.mkdir(parents=True, exist_ok=True)

    for target in TARGETS:
        if args.only and target["name"] not in args.only:
            continue
        if not target["path"].exists():
            print(f"[skip] {target['name']}: {target['path']} not found")
            continue
        report = migrate(target, args.apply)
        (args.report_dir / f"{target['name']}_migration.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print("=" * 78)
        print(f"{report['target']}: {report['path']}")
        print(f"  linhas: {report['rows_before']} -> {report['rows_after']}")
        for key, value in report["stats"].items():
            print(f"  {key}: {value}")
        if report["dropped_rows"]:
            by_model = collections.Counter(r["model_id"] for r in report["dropped_rows"])
            print(f"  removidas para reexecução: {dict(by_model)}")
        print(f"  aplicado: {report['applied']}")
        if not args.apply:
            print("  (dry run; use --apply para gravar)")


if __name__ == "__main__":
    main()
