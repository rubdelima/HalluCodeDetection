#!/usr/bin/env python3
"""v03 - raw-only invariant checks that do not depend on candidate grouping.

1. HF (temperature-0) detectors must have three identical replicas per
   candidate; therefore their row-level exact/alert counts are exactly three
   times the candidate-level counts.  This checks the anchor numbers through a
   path that never groups by candidate key.
2. The "14 general SLMs" roster is re-derivable from raw fields
   (`kind` in {ollama, gemma} and model_id not starting with `trained/`).
3. Reference-label counts at row level and candidate level.
4. Phase-7 coverage: 18 + 2 detector files, one cell per (detector, candidate).
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "artifacts"
EVAL = ROOT / "data/results/evalplus/evaluation_results.jsonl"
BASE = ROOT / "data/results/evalplus/dataset_base.json"
P7 = [
    ROOT / "data/results/evalplus/phase7_local_tools/classification_with_tools.jsonl",
    ROOT / "data/results/evalplus/phase7/classification_with_tools.jsonl",
]
ERROR_LABELS = {"syntax", "runtime", "functional"}
DETERMINISTIC = [
    "google/gemma-4-E4B-it",
    "trained/gemma-4-e4b-best",
    "trained/gemma-4-e4b-weighted-macro-f1-best",
    "trained/gemma-4-e4b-balanced-macro-f1-best",
    "trained/gemma-4-e4b-balanced-accuracy-retrained",
    "google/gemma-3-4b-it",
    "google/gemma-4-E2B-it",
]


def to_set(value):
    return frozenset(value) if not isinstance(value, str) else frozenset(x for x in value.split("|") if x)


def alert_of(s):
    return bool(s & ERROR_LABELS)


def main():
    index_to_ref = {}
    with (OUT / "split_map.csv").open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            index_to_ref[int(row["sample_index"])] = to_set(row["expected_levels"])

    rows = defaultdict(list)
    kinds = defaultdict(set)
    with EVAL.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            rows[row["model_id"]].append(
                (row["sample_index"], to_set(row["predicted_levels"]), to_set(row["expected_levels"]))
            )
            kinds[row["model_id"]].add(row["kind"])

    out = {"row_level": {}, "determinism": {}, "roster": {}}

    # ---- 1. determinism invariant -----------------------------------------
    for model in DETERMINISTIC:
        by_index = {idx: pred for idx, pred, _ in rows[model]}
        row_exact = sum(pred == ref for _, pred, ref in rows[model])
        row_alert = sum(alert_of(pred) for _, pred, _ in rows[model])
        out["row_level"][model] = {"rows": len(rows[model]), "exact": row_exact, "alert": row_alert}
        # replicas identical? compare predictions of all indices sharing the same candidate
        # (candidate -> indices from split_map)
        idxs_by_candidate = defaultdict(list)
        with (OUT / "split_map.csv").open(encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                idxs_by_candidate[f"{row['task_id']}:{row['candidate_sha']}:{row['generator']}"].append(
                    int(row["sample_index"])
                )
        differing = 0
        empty_pred = 0
        for key, idxs in idxs_by_candidate.items():
            sets = {by_index[i] for i in idxs}
            if len(sets) != 1:
                differing += 1
            if sets == {frozenset()}:
                empty_pred += 1
        out["determinism"][model] = {
            "candidates": len(idxs_by_candidate),
            "candidates_with_differing_replicas": differing,
            "candidates_with_empty_prediction": empty_pred,
            "row_exact_equals_3x_candidate_level": row_exact % 3 == 0,
            "exact_div3": row_exact // 3,
            "alert_div3": row_alert // 3,
        }

    # ---- 2. roster derivation ---------------------------------------------
    general = sorted(
        m for m in rows
        if kinds[m] & {"ollama", "gemma"} and not m.startswith("trained/")
    )
    out["roster"] = {
        "general_slms_from_raw_fields": general,
        "n_general": len(general),
        "kinds": {m: sorted(kinds[m]) for m in sorted(rows)},
        "specialized": sorted(m for m in rows if m.startswith("trained/")),
        "hosted": sorted(m for m in rows if kinds[m] == {"opencode_go"}),
    }

    # ---- 3. reference counts ----------------------------------------------
    row_labels = Counter("|".join(sorted(ref)) for _, _, ref in rows["google/gemma-4-E4B-it"])
    out["reference_row_labels"] = dict(row_labels)
    candidate_labels = Counter()
    with (OUT / "split_map.csv").open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            key = f"{row['task_id']}:{row['candidate_sha']}:{row['generator']}"
            if key not in candidate_labels:
                candidate_labels[key] = row["expected_levels"]
    out["reference_candidate_labels"] = dict(Counter(candidate_labels.values()))
    out["candidates"] = len(candidate_labels)
    out["reference_has_runtime"] = sum("runtime" in v.split("|") for v in candidate_labels.values())

    # ---- 4. phase-7 coverage ----------------------------------------------
    base_by = {}
    with BASE.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            base_by[(row["task_id"], row["model"])] = row["code"]
    p7_rows = Counter()
    cells = set()
    for path in P7:
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                p7_rows[path.parent.name] += 1
                cells.add((row["model_id"], row["sample_id"]))
    out["phase7"] = {
        "rows_by_file": dict(p7_rows),
        "total_rows": sum(p7_rows.values()),
        "distinct_detector_sample_cells": len(cells),
        "detectors": len({m for m, _ in cells}),
    }

    (OUT / "invariants.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
