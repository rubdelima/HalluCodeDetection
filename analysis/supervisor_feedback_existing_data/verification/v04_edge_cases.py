#!/usr/bin/env python3
"""v04 - edge-case accounting for the feedback pairs and definition sensitivity.

Reports where the 19 Phase-4 ties and the 6 missing Phase-7 responses live, and
what the corrected/regressed counts would be under the alternative (but not
frozen) "before = per-label majority" convention.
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
P7 = [
    ROOT / "data/results/evalplus/phase7_local_tools/classification_with_tools.jsonl",
    ROOT / "data/results/evalplus/phase7/classification_with_tools.jsonl",
]
ERROR_LABELS = {"syntax", "runtime", "functional"}


def to_set(value):
    return frozenset(value) if not isinstance(value, str) else frozenset(x for x in value.split("|") if x)


def alert_of(s):
    return bool(s & ERROR_LABELS)


def per_label_majority(sets):
    labels = set().union(*sets)
    return frozenset(l for l in labels if sum(l in s for s in sets) >= 2)


def mode_set(values):
    counts = Counter(values).most_common()
    if len(counts) > 1 and counts[0][1] == counts[1][1]:
        return None
    return counts[0][0]


def main():
    cand = {}
    index_to_key = {}
    with SPLIT_MAP.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            key = f"{row['task_id']}:{row['candidate_sha']}:{row['generator']}"
            cand[key] = {"reference": to_set(row["expected_levels"]), "task": row["task_id"], "generator": row["generator"]}
            index_to_key[int(row["sample_index"])] = key

    per = defaultdict(lambda: defaultdict(list))
    with EVAL.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            per[row["model_id"]][index_to_key[row["sample_index"]]].append(to_set(row["predicted_levels"]))

    base_rows = {}
    with BASE.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            base_rows[(row["task_id"], row["model"])] = row["code"]

    p7 = {}
    p7_error = {}
    for path in P7:
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                bench, bid, generator = row["sample_id"].split(":", 2)
                task = f"{'HumanEval' if bench.lower() == 'humaneval' else 'Mbpp'}/{bid}"
                code = base_rows[(task, generator)]
                key = f"{task}:{hashlib.sha1(code.encode()).hexdigest()}:{generator}"
                p7[(row["model_id"], key)] = to_set(row["predicted_levels"])
                p7_error[(row["model_id"], key)] = bool(row.get("error")) or not to_set(row["predicted_levels"])

    out = {}
    ties = []
    missing = []
    for model in sorted(per):
        for key, sets in per[model].items():
            if mode_set(tuple(sorted(s)) for s in sets) is None:
                ties.append((model, key, tuple("|".join(sorted(s)) for s in sets)))
    for (model, key), is_err in p7_error.items():
        if is_err:
            missing.append((model, key))
    out["ties"] = {
        "count": len(ties),
        "by_detector": dict(Counter(t[0] for t in ties)),
        "rows": [list(t) for t in ties],
    }
    out["missing_phase7"] = {
        "count": len(missing),
        "by_detector": dict(Counter(m[0] for m in missing)),
        "by_candidate": dict(Counter(m[1] for m in missing)),
        "rows": [list(m) for m in missing],
    }

    # alternative convention for the "before" arm: per-label majority
    def transitions(before_fn):
        c = Counter()
        for model, groups in per.items():
            for key, sets in groups.items():
                if (model, key) in p7_error and p7_error[(model, key)]:
                    continue
                if mode_set(tuple(sorted(s)) for s in sets) is None:
                    continue
                before = before_fn(sets)
                if before is None:
                    continue
                after = p7[(model, key)]
                ref = cand[key]["reference"]
                if before != ref and after == ref:
                    c["corrected"] += 1
                elif before == ref and after != ref:
                    c["regressed"] += 1
                elif before != ref and after != ref:
                    c["both_wrong"] += 1
                else:
                    c["both_right"] += 1
        return c

    modal = transitions(lambda sets: (lambda m: None if m is None else frozenset(m))(mode_set(tuple(sorted(s)) for s in sets)))
    per_label = transitions(lambda sets: per_label_majority(sets))
    out["transitions_frozen_modal_before"] = dict(modal)
    out["transitions_alternative_per_label_before"] = dict(per_label)

    (OUT / "edge_cases.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=1)[:9000])


if __name__ == "__main__":
    main()
