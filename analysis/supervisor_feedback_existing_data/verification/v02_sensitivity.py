#!/usr/bin/env python3
"""v02 - sensitivity / robustness probes around the six targets (stdlib only).

These do not change any expectation. They quantify how much the reported
numbers depend on the aggregation convention that was frozen in the plan, and
they cross-check the recomputation against the audit's derived CSVs.
"""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "artifacts"
TABLES = ROOT / "analysis/supervisor_feedback_existing_data/tables"

SPLIT_MAP = OUT / "split_map.csv"
EVAL = ROOT / "data/results/evalplus/evaluation_results.jsonl"

ERROR_LABELS = {"syntax", "runtime", "functional"}
ANCHORS = {
    "google/gemma-4-E4B-it": "E4B base",
    "trained/gemma-4-e4b-best": "accuracy checkpoint",
    "trained/gemma-4-e4b-weighted-macro-f1-best": "weighted checkpoint",
    "muse-glimmer:30b": "muse-glimmer",
    "gpt-oss:20b": "gpt-oss",
}


def to_set(value):
    if value is None:
        return frozenset()
    if isinstance(value, str):
        return frozenset(x for x in value.split("|") if x)
    return frozenset(value)


def alert_of(labelset):
    return bool(labelset & ERROR_LABELS)


def per_label_majority(sets):
    labels = set().union(*sets) if sets else set()
    return frozenset(l for l in labels if sum(l in s for s in sets) >= 2)


def binary_majority(sets):
    return sum(alert_of(s) for s in sets) * 2 >= len(sets)


def mode_set(values):
    counts = Counter(values).most_common()
    if len(counts) > 1 and counts[0][1] == counts[1][1]:
        return None
    return counts[0][0]


def main():
    cand = {}
    index_to_key = {}
    teachers = defaultdict(set)
    with SPLIT_MAP.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            key = f"{row['task_id']}:{row['candidate_sha']}:{row['generator']}"
            cand[key] = {"reference": to_set(row["expected_levels"]), "task": row["task_id"], "sha": row["candidate_sha"]}
            index_to_key[int(row["sample_index"])] = key
            teachers[key].add(row["judge_model"])

    per = defaultdict(lambda: defaultdict(list))
    with EVAL.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            per[row["model_id"]][index_to_key[row["sample_index"]]].append(to_set(row["predicted_levels"]))

    out = {}

    # (a) candidate keys that share (task, sha) with another generator
    by_sha = Counter((c["task"], c["sha"]) for c in cand.values())
    collide_groups = {k: v for k, v in by_sha.items() if v > 1}
    out["sha_collisions"] = {
        "candidate_keys": len(cand),
        "distinct_task_sha": len(by_sha),
        "groups_with_multiple_generators": len(collide_groups),
        "candidates_in_colliding_groups": sum(collide_groups.values()),
    }

    # (b) rationale-teacher structure of the three replicas
    out["teachers_per_candidate"] = dict(Counter(len(t) for t in teachers.values()))

    # (c) alert convention disagreement: binary majority of alerts vs alert(per-label majority)
    disagree = Counter()
    disagree_by_model = Counter()
    for model, groups in per.items():
        for key, sets in groups.items():
            if binary_majority(sets) != alert_of(per_label_majority(sets)):
                disagree_by_model[model] += 1
                disagree["cells"] += 1
    out["alert_convention_disagreement"] = {"cells": disagree["cells"], "by_model": dict(disagree_by_model)}

    # (d) exact accuracy under the whole-set modal convention (ties dropped)
    modal = {}
    ties = Counter()
    for model, groups in per.items():
        correct = scored = 0
        for key, sets in groups.items():
            top = mode_set(tuple(sorted(s)) for s in sets)
            if top is None:
                ties[model] += 1
                continue
            scored += 1
            correct += int(frozenset(top) == cand[key]["reference"])
        modal[model] = {"exact": correct, "scored": scored, "ties": ties[model]}
    out["whole_set_modal_exact"] = modal

    # (e) decomposition of the Runtime-only "other" bucket
    runtime_only = [k for k, c in cand.items() if c["reference"] == frozenset({"runtime"})]
    SLM14 = [
        "gpt-oss:20b", "gemma3:4b", "qwen2.5-coder:7b", "gemma4:31b", "muse-glimmer:30b",
        "qwen3.8:27b", "devstral-small-2:24b", "qwen2.5-coder:32b", "qwen3-coder:30b",
        "glm-4.7-flash:latest", "ornith-1.5:35b", "google/gemma-3-4b-it",
        "google/gemma-4-E2B-it", "google/gemma-4-E4B-it",
    ]
    other_detail = Counter()
    empty_detail = Counter()
    for key in runtime_only:
        for model in SLM14:
            sets = per[model][key]
            pred = per_label_majority(sets)
            if "runtime" in pred or "functional" in pred or pred == frozenset({"correct"}):
                continue
            if not pred:
                empty_detail[model] += 1
            else:
                other_detail["|".join(sorted(pred))] += 1
    out["runtime756_other_detail"] = dict(other_detail)
    out["runtime756_empty_by_model"] = dict(empty_detail)

    # (f) cross-check against the audit's derived CSVs
    def read_csv(path):
        with path.open(encoding="utf-8") as handle:
            return list(csv.DictReader(handle))

    derived_metrics = {r["model"]: r for r in read_csv(TABLES / "rq1_metrics_ci.csv")}
    derived_inf = {r["model"]: r for r in read_csv(TABLES / "rq2_informedness.csv")}
    derived_runtime = {r["category"]: int(r["judgments"]) for r in read_csv(TABLES / "rq1_runtime756.csv") if r["judgments"].isdigit()}
    derived_uni = {r["state"]: r for r in read_csv(TABLES / "rq1_unanimity.csv")}

    cross = {}
    for model in ANCHORS:
        sets_by_key = per[model]
        exact = alerts = tp = fp = 0
        for key, sets in sets_by_key.items():
            pred = per_label_majority(sets)
            ref = cand[key]["reference"]
            exact += int(pred == ref)
            if binary_majority(sets):
                alerts += 1
                tp += int(alert_of(ref))
                fp += int(not alert_of(ref))
        recall = tp / 343
        fpr = fp / 900
        cross[model] = {
            "exact": exact,
            "derived_exact_str": derived_metrics[model]["exact"],
            "derived_exact_float": float(derived_metrics[model]["exact"]),
            "alerts": alerts,
            "tp": tp,
            "fp": fp,
            "j": recall - fpr,
            "derived_j": float(derived_inf[model]["informedness"]),
            "derived_alert_recall": float(derived_inf[model]["alert_recall"]),
            "derived_fpr": float(derived_inf[model]["fpr"]),
        }
    out["cross_check_derived"] = cross
    out["cross_check_runtime756"] = derived_runtime
    out["cross_check_unanimity"] = {
        state: {k: v for k, v in row.items()} for state, row in derived_uni.items()
    }
    (OUT / "sensitivity.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=1)[:12000])


if __name__ == "__main__":
    main()
