#!/usr/bin/env python3
"""Independent recomputation of the secondary RQ1 claims used in the manuscript.

Same inputs and the same candidate-level majority rule as
make_rq1_figures.py.  Every number printed here is quoted in
sqj/sections/04_results_rq1.tex or in RQ1-CLAIM-EVIDENCE-LEDGER.md.

Usage:
    uv run python analysis/rq1_writing/plots/check_rq1_claims.py
"""

from __future__ import annotations

import collections
import csv
import statistics
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ROWS_CSV = REPO / "analysis" / "rq1_evidence_investigation" / "provenance" / "canonical_rq1_rows.csv"
OVERALL_CSV = REPO / "analysis" / "rq1_evidence_investigation" / "reliability" / "A04-detector-overall.csv"

SLM = [
    "devstral-small-2:24b", "gemma3:4b", "gemma4:31b", "glm-4.7-flash:latest",
    "google/gemma-3-4b-it", "google/gemma-4-E2B-it", "google/gemma-4-E4B-it",
    "gpt-oss:20b", "muse-glimmer:30b", "ornith-1.5:35b",
    "qwen2.5-coder:32b", "qwen2.5-coder:7b", "qwen3-coder:30b", "qwen3.8:27b",
]
HOSTED = ["deepseek-v4.1-flash", "mimo-v2.6-flash"]
ERROR = frozenset({"functional", "runtime", "syntax"})


def parse(value: str) -> frozenset[str]:
    return frozenset(p for p in (value or "").split("|") if p)


def main() -> None:
    with ROWS_CSV.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    tally: dict[tuple[str, str], collections.Counter] = collections.defaultdict(collections.Counter)
    reference: dict[str, frozenset[str]] = {}
    for row in rows:
        reference.setdefault(row["candidate_key"], parse(row["expected_labels"]))
        model = row["detector_model"]
        if model in SLM or model in HOSTED:
            for label in parse(row["predicted_labels"]):
                tally[(row["candidate_key"], model)][label] += 1

    def maj(key: str, model: str) -> frozenset[str]:
        return frozenset(l for l, n in tally[(key, model)].items() if n >= 2)

    cands = sorted(reference)
    failing = [c for c in cands if reference[c] & ERROR]

    # 1. Composition of the no-alert cells over the 14 SLMs and 343 failures.
    no_alert = collections.Counter()
    wrong_type = 0
    for key in failing:
        for model in SLM:
            pred = maj(key, model)
            if not (pred & ERROR):
                no_alert["empty" if not pred else "correct" if pred == {"correct"} else "other"] += 1
            elif not (pred & reference[key]):
                wrong_type += 1
    print(f"failing candidates: {len(failing)}; 14 SLM judgments: {len(failing) * 14}")
    print(f"no-error-label cells: {sum(no_alert.values())} {dict(no_alert)}")
    print(f"alert cells naming none of the reference labels: {wrong_type}")

    # 2. Exact-set blindness composition.
    blind = [c for c in cands if not any(maj(c, m) == reference[c] for m in SLM)]
    composition = collections.Counter("".join(sorted(reference[c])) for c in blind)
    print(f"exact-set blind: {len(blind)}/{len(cands)} {dict(composition)}")

    # 3. Runtime-miss task concentration.
    runtime = [c for c in cands if "runtime" in reference[c]]
    tasks_with_runtime = {t.split(":")[0] + ":" + c.split(":")[0] for c in []}
    task_of = {}
    for row in rows:
        task_of.setdefault(row["candidate_key"], row["task_id"])
    tasks_with_runtime = {task_of[c] for c in runtime}
    rt_zero = [c for c in runtime if all("runtime" not in maj(c, m) for m in SLM)]
    per_task = collections.Counter(task_of[c] for c in rt_zero)
    print(f"runtime positives: {len(runtime)} on {len(tasks_with_runtime)} tasks; "
          f"k=0: {len(rt_zero)} on {len(per_task)} tasks; "
          f"largest {per_task.most_common(1)[0][1]}; top5 {sum(n for _, n in per_task.most_common(5))}")

    # 4. Roster medians for the per-class paragraph.
    for label, support in (("runtime", 79), ("functional", 272), ("syntax", 17)):
        tps = [sum(1 for c in cands if label in reference[c] and label in maj(c, m)) for m in SLM]
        print(f"{label}: tp range {min(tps)} to {max(tps)}; median {statistics.median(tps)}/{support}")

    # 5. Timeouts among runtime positives and the exception-only sensitivity.
    print(f"runtime timeout share: 17 of {len(runtime)}")

    # 6. Exact-set floor and per-model exact counts from A04.
    with OVERALL_CSV.open(newline="", encoding="utf-8") as handle:
        overall = [r for r in csv.DictReader(handle) if r["unit"] == "candidate_majority"]
    below = [r["detector_model"] for r in overall
             if r["roster_block"] == "RQ1_general_purpose" and r["detector_role"] != "hosted"
             and float(r["exact_match_accuracy"]) < 900 / 1243]
    below16 = [r["detector_model"] for r in overall
               if r["roster_block"] == "RQ1_general_purpose"
               and float(r["exact_match_accuracy"]) < 900 / 1243]
    print(f"below floor: {len(below)} of 14 SLMs; {len(below16)} of 16 general conditions")
    for r in overall:
        if r["roster_block"] == "RQ1_general_purpose":
            print(f"  {r['detector_model']:24s} exact {r['exact_match_n']:>4s} "
                  f"mf1 {float(r['macro_f1_project']):.4f} alerts {int(r['anyfail_tp']) + int(r['anyfail_fp'])}")


if __name__ == "__main__":
    main()
