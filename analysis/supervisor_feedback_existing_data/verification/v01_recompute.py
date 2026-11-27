#!/usr/bin/env python3
"""v01 - independent recomputation of the six verification targets (stdlib only).

Reads only raw artifacts:
  - data/results/evalplus/evaluation_results.jsonl
  - data/results/evalplus/dataset_base.json
  - analysis/supervisor_feedback_existing_data/verification/artifacts/split_map.csv
    (produced by v00_split_map.py from dataset_judge.jsonl + dataset_base.json,
     validated row-by-row against sqj/revisao/a4_split_dump.json)
  - data/results/evalplus/phase7_local_tools/classification_with_tools.jsonl
  - data/results/evalplus/phase7/classification_with_tools.jsonl

Rules (fixed before looking at results; taken from the analysis plan):
  candidate        = (task_id, sha1(code), generator)  -> 1,243 in the test split
  replica          = one Phase-4 evaluation request for a candidate (3 per candidate)
  per-label pred   = label in >= 2 of the 3 replicas
  binary alert     = >= 2 of the 3 replicas emit a failure label
  reference alert  = reference label set intersects {syntax, runtime, functional}
  informedness J   = alert_recall - FP/900   (900 reference-Correct, 343 failing)
  phase-4 "before" = modal exact predicted set among the 3 replicas; None on 3 distinct
  phase-7 "after"  = the single stored Phase-7 prediction set

Writes verification/artifacts/recomputed.json with every number used by the report.
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "artifacts"

SPLIT_MAP = OUT / "split_map.csv"
EVAL = ROOT / "data/results/evalplus/evaluation_results.jsonl"
BASE = ROOT / "data/results/evalplus/dataset_base.json"
P7_LOCAL = ROOT / "data/results/evalplus/phase7_local_tools/classification_with_tools.jsonl"
P7_HOSTED = ROOT / "data/results/evalplus/phase7/classification_with_tools.jsonl"

ERROR_LABELS = {"syntax", "runtime", "functional"}
CANON = ("correct", "functional", "runtime", "syntax")

SLM14 = [
    "gpt-oss:20b", "gemma3:4b", "qwen2.5-coder:7b", "gemma4:31b", "muse-glimmer:30b",
    "qwen3.8:27b", "devstral-small-2:24b", "qwen2.5-coder:32b", "qwen3-coder:30b",
    "glm-4.7-flash:latest", "ornith-1.5:35b", "google/gemma-3-4b-it",
    "google/gemma-4-E2B-it", "google/gemma-4-E4B-it",
]
BASE_MODEL = "google/gemma-4-E4B-it"
ACCURACY_CKPT = "trained/gemma-4-e4b-best"
WEIGHTED_CKPT = "trained/gemma-4-e4b-weighted-macro-f1-best"

PYRIGHT_GROUPS = {
    "reportUndefinedVariable": "name_binding",
    "reportUnboundVariable": "name_binding",
    "reportPossiblyUnboundVariable": "name_binding",
    "reportCallIssue": "call_argument",
    "reportArgumentType": "call_argument",
    "reportAssignmentType": "type_consistency",
    "reportGeneralTypeIssues": "type_consistency",
    "reportReturnType": "type_consistency",
    "reportOperatorIssue": "type_consistency",
    "reportInvalidTypeArguments": "type_consistency",
    "reportAttributeAccessIssue": "attribute_index",
    "reportIndexIssue": "attribute_index",
}
GROUP_NAMES = ("name_binding", "call_argument", "type_consistency", "attribute_index", "optional_value")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def to_set(value):
    if value is None:
        return frozenset()
    if isinstance(value, str):
        return frozenset(x for x in value.split("|") if x)
    return frozenset(value)


def alert_of(labelset) -> bool:
    return bool(labelset & ERROR_LABELS)


def per_label_majority(sets) -> frozenset:
    labels = set().union(*sets) if sets else set()
    return frozenset(label for label in labels if sum(label in s for s in sets) >= 2)


def binary_majority(sets) -> bool:
    return sum(alert_of(s) for s in sets) * 2 >= len(sets)


def mode_set(values):
    counts = Counter(values).most_common()
    if len(counts) > 1 and counts[0][1] == counts[1][1]:
        return None
    return counts[0][0]


def pyright_group(rule: str) -> str:
    rule = rule.strip()
    if rule.startswith("reportOptional"):
        return "optional_value"
    return PYRIGHT_GROUPS.get(rule, "other")


def load_candidates():
    """candidate_key -> dict(task, sha, generator, reference set); plus sample_index -> key."""
    cand = {}
    index_to_key = {}
    with SPLIT_MAP.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            key = f"{row['task_id']}:{row['candidate_sha']}:{row['generator']}"
            cand[key] = {
                "task_id": row["task_id"],
                "sha": row["candidate_sha"],
                "generator": row["generator"],
                "reference": to_set(row["expected_levels"]),
            }
            index_to_key[int(row["sample_index"])] = key
    return cand, index_to_key


def load_eval(index_to_key):
    """(model, candidate_key) -> list of predicted sets in sample_index order."""
    per = defaultdict(lambda: defaultdict(list))
    row_count = Counter()
    expect_mismatch = 0
    with EVAL.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            model = row["model_id"]
            key = index_to_key[row["sample_index"]]
            per[model][key].append(to_set(row["predicted_levels"]))
            row_count[model] += 1
    return per, row_count


def candidate_predictions(per, cand, models=None):
    """model -> candidate_key -> dict(pred set, alert, majority set, replicas)."""
    out = {}
    for model, groups in per.items():
        if models is not None and model not in models:
            continue
        table = {}
        for key, replicas in groups.items():
            sets = replicas
            table[key] = {
                "pred": per_label_majority(sets),
                "alert": binary_majority(sets),
                "replicas": len(sets),
                "sets": sets,
            }
        out[model] = table
    return out


def ex_alert_counts(table, cand):
    exact = alerts = tp = fp = fn = tn = 0
    for key, row in table.items():
        ref = cand[key]["reference"]
        ref_alert = alert_of(ref)
        pred = row["pred"]
        exact += int(pred == ref)
        alerts += int(row["alert"])
        if row["alert"] and ref_alert:
            tp += 1
        elif row["alert"] and not ref_alert:
            fp += 1
        elif not row["alert"] and ref_alert:
            fn += 1
        else:
            tn += 1
    return dict(exact=exact, alerts=alerts, tp=tp, fp=fp, fn=fn, tn=tn, n=len(table))


def main() -> None:
    result = {}
    cand, index_to_key = load_candidates()
    per, row_count = load_eval(index_to_key)

    # ---------------- integrity of the reconstructed join -------------------
    integrity = {
        "candidates": len(cand),
        "sample_indices": len(index_to_key),
        "detectors": len(per),
        "rows_per_detector": {m: row_count[m] for m in sorted(row_count)},
        "replica_histogram": dict(Counter(len(v) for groups in per.values() for v in groups.values())),
        "reference_label_sets": dict(Counter("|".join(sorted(c["reference"])) for c in cand.values())),
        "reference_alert": sum(alert_of(c["reference"]) for c in cand.values()),
        "reference_correct": sum(c["reference"] == frozenset({"correct"}) for c in cand.values()),
    }
    # expected_levels in the evaluation rows must equal the rebuild's reference
    mismatch = 0
    with EVAL.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if to_set(row["expected_levels"]) != cand[index_to_key[row["sample_index"]]]["reference"]:
                mismatch += 1
    integrity["expected_levels_mismatch_rows"] = mismatch
    result["join_integrity"] = integrity
    print("join integrity:", json.dumps(integrity, indent=1))

    tables = candidate_predictions(per, cand)

    # ---------------- 1. anchor models --------------------------------------
    anchors = {}
    for model in (BASE_MODEL, ACCURACY_CKPT, WEIGHTED_CKPT):
        anchors[model] = ex_alert_counts(tables[model], cand)
    result["anchors"] = anchors
    print("\nanchors:", json.dumps(anchors, indent=1))

    # ---------------- 2. informedness ---------------------------------------
    n_fail = integrity["reference_alert"]
    n_correct = integrity["reference_correct"]
    informedness = {}
    for model in (BASE_MODEL, ACCURACY_CKPT, WEIGHTED_CKPT, "muse-glimmer:30b", "gpt-oss:20b"):
        stats = ex_alert_counts(tables[model], cand)
        recall = stats["tp"] / n_fail
        fpr = stats["fp"] / n_correct
        informedness[model] = dict(
            recall=recall, fpr=fpr, j=recall - fpr, tp=stats["tp"], fp=stats["fp"],
            fn=stats["fn"], tn=stats["tn"], exact=stats["exact"], n=stats["n"],
        )
    result["informedness"] = informedness
    print("\ninformedness:", json.dumps(informedness, indent=1))

    # ---------------- 3. Runtime-only x 14 SLMs = 756 -----------------------
    runtime_only = [k for k, c in cand.items() if c["reference"] == frozenset({"runtime"})]
    cats = Counter()
    missing = 0
    for key in runtime_only:
        for model in SLM14:
            row = tables[model].get(key)
            if row is None:
                missing += 1
                continue
            pred = row["pred"]
            if "runtime" in pred:
                cats["runtime_named"] += 1
            elif "functional" in pred:
                cats["functional_without_runtime"] += 1
            elif pred == frozenset({"correct"}):
                cats["only_correct"] += 1
            elif not pred:
                cats["empty"] += 1
            else:
                cats["other"] += 1
    result["runtime756"] = {
        "runtime_only_candidates": len(runtime_only),
        "judgments_attempted": len(runtime_only) * len(SLM14),
        "missing_judgments": missing,
        "counts": dict(cats),
        "other_breakdown": {
            "syntax_only": cats.get("other", 0),
            "empty": cats.get("empty", 0),
        },
        "other_including_empty": cats.get("other", 0) + cats.get("empty", 0),
    }
    print("\nruntime756:", json.dumps(result["runtime756"], indent=1))

    # ---------------- 4. unanimity across the 14 SLMs -----------------------
    uni = Counter()
    uni_correct = Counter()
    only_correct = 0
    only_correct_right = 0
    full = 0
    full_right = 0
    scored = 0
    for key in cand:
        rows = [tables[m].get(key) for m in SLM14]
        if any(r is None for r in rows):
            continue
        scored += 1
        preds = [r["pred"] for r in rows]
        alerts = [r["alert"] for r in rows]
        ref = cand[key]["reference"]
        ref_alert = alert_of(ref)
        if all(alerts):
            uni["all_alert"] += 1
            uni_correct["all_alert"] += int(ref_alert)
        elif not any(alerts):
            uni["all_silent"] += 1
            uni_correct["all_silent"] += int(not ref_alert)
        else:
            uni["mixed_alert"] += 1
        if all(p == frozenset({"correct"}) for p in preds):
            only_correct += 1
            only_correct_right += int(ref == frozenset({"correct"}))
        if len(set(preds)) == 1:
            full += 1
            full_right += int(preds[0] == ref)
    result["unanimity"] = {
        "candidates_scored": scored,
        "all_alert": uni["all_alert"],
        "all_alert_reference_failing": uni_correct["all_alert"],
        "all_silent": uni["all_silent"],
        "all_silent_reference_correct": uni_correct["all_silent"],
        "mixed_alert": uni["mixed_alert"],
        "unanimous_only_correct": only_correct,
        "unanimous_only_correct_exact": only_correct_right,
        "unanimous_full_set": full,
        "unanimous_full_set_exact": full_right,
    }
    print("\nunanimity:", json.dumps(result["unanimity"], indent=1))

    # ---------------- 5. feedback pairs -------------------------------------
    base_rows = {}
    with BASE.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            base_rows[(row["task_id"], row["model"])] = row

    p7 = {}
    p7_flags = {}
    dup_p7 = 0
    for path in (P7_LOCAL, P7_HOSTED):
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                bench, bid, generator = row["sample_id"].split(":", 2)
                task = f"{'HumanEval' if bench.lower() == 'humaneval' else 'Mbpp'}/{bid}"
                base = base_rows.get((task, generator))
                if base is None:
                    continue
                key = f"{task}:{sha1(base['code'])}:{generator}"
                if (row["model_id"], key) in p7:
                    dup_p7 += 1
                p7[(row["model_id"], key)] = to_set(row["predicted_levels"])
                p7_flags[(row["model_id"], key)] = {
                    "error": bool(row.get("error")),
                    "empty": not to_set(row["predicted_levels"]),
                    "expected_match": to_set(row["expected_levels"]) == cand.get(key, {}).get("reference"),
                }

    detectors = sorted({m for m, _ in p7} | set(per))
    pair = Counter()
    transitions = Counter()
    tie_rows = []
    missing_rows = []
    expected_mismatch = 0
    for model in detectors:
        for key in cand:
            replicas = per[model].get(key)
            before = mode_set(tuple(sorted(s)) for s in replicas) if replicas else False
            after_present = (model, key) in p7
            flags = p7_flags.get((model, key), {})
            if before is None:
                status = "phase4_tie"
                tie_rows.append((model, key))
            elif before is False:
                status = "phase4_missing"
            elif not after_present:
                status = "phase7_missing"
            elif flags.get("error") or flags.get("empty"):
                status = "phase7_missing_response"
                missing_rows.append((model, key, flags))
            else:
                status = "valid"
            pair[status] += 1
            if flags and flags.get("expected_match") is False:
                expected_mismatch += 1
            if status == "valid":
                ref = cand[key]["reference"]
                a, b = frozenset(before), p7[(model, key)]
                if a != ref and b == ref:
                    transitions["corrected"] += 1
                elif a == ref and b != ref:
                    transitions["regressed"] += 1
                elif a != ref and b != ref:
                    transitions["both_wrong"] += 1
                else:
                    transitions["both_right"] += 1
    result["feedback_pairs"] = {
        "attempted": len(detectors) * len(cand),
        "phase4_ties": pair["phase4_tie"],
        "phase4_missing": pair["phase4_missing"],
        "phase7_missing": pair["phase7_missing"],
        "phase7_missing_response": pair["phase7_missing_response"],
        "valid": pair["valid"],
        "corrected": transitions["corrected"],
        "regressed": transitions["regressed"],
        "both_right": transitions["both_right"],
        "both_wrong": transitions["both_wrong"],
        "duplicate_phase7_rows": dup_p7,
        "phase7_expected_level_mismatch": expected_mismatch,
        "tie_examples": [list(t) for t in tie_rows[:5]],
        "missing_examples": [[m, k, f] for m, k, f in missing_rows[:8]],
    }
    print("\nfeedback_pairs:", json.dumps(result["feedback_pairs"], indent=1))

    # ---------------- 6. pyright warning cells ------------------------------
    diag_by_cell = {}
    for path in (P7_LOCAL, P7_HOSTED):
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                bench, bid, generator = row["sample_id"].split(":", 2)
                task = f"{'HumanEval' if bench.lower() == 'humaneval' else 'Mbpp'}/{bid}"
                base = base_rows.get((task, generator))
                if base is None:
                    continue
                key = f"{task}:{sha1(base['code'])}:{generator}"
                feedback = row.get("tool_feedback") or {}
                diag_by_cell[(row["model_id"], key)] = feedback.get("pyright_diagnostics") or []

    cells_with_warning = 0
    matched = 0
    unsupported = 0
    group_cells = Counter()
    unique_group = Counter()
    rule_counts = Counter()
    list_undefined_cells = 0
    unmatched_group = Counter()
    for (model, key), diagnostics in diag_by_cell.items():
        groups = {pyright_group(str(d).split(":")[0]) for d in diagnostics}
        if not groups:
            continue
        cells_with_warning += 1
        ref = cand[key]["reference"]
        has_runtime = "runtime" in ref
        matched += int(has_runtime)
        unsupported += int(not has_runtime)
        for group in groups:
            group_cells[(group, "matched" if has_runtime else "unsupported")] += 1
            if group == "other":
                unmatched_group["cells"] += 1
        if len(groups) == 1:
            unique_group[next(iter(groups))] += 1
        for d in diagnostics:
            rule_counts[str(d).split(":")[0].strip()] += 1
        if any("List" in str(d) and "not defined" in str(d) for d in diagnostics):
            list_undefined_cells += 1
    result["pyright"] = {
        "cells_with_any_mapped_diagnostic": cells_with_warning,
        "matched_reference_runtime": matched,
        "unsupported": unsupported,
        "unique_group_cells": {g: unique_group.get(g, 0) for g in GROUP_NAMES},
        "unique_group_total": sum(unique_group.values()),
        "group_cell_counts": {f"{g}:{s}": group_cells.get((g, s), 0) for g in GROUP_NAMES for s in ("matched", "unsupported")},
        "rule_counts": dict(rule_counts),
        "list_undefined_cells": list_undefined_cells,
        "cells_total": len(diag_by_cell),
        "group_other_cells": sum(v for (g, _), v in group_cells.items() if g == "other"),
    }
    print("\npyright:", json.dumps(result["pyright"], indent=1))

    (OUT / "recomputed.json").write_text(json.dumps(result, indent=2, default=sorted), encoding="utf-8")
    print(f"\nwrote {OUT / 'recomputed.json'}")


if __name__ == "__main__":
    main()
