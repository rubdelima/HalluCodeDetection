#!/usr/bin/env python3
"""A10 headline-number verifier.

Purpose: every number quoted in the A10 dossier is either read from a
validated agent table (A03/A04/A05/A06/A08/A09) or recomputed here from the
canonical tables. This script does not re-derive the agents' metrics; it
checks the specific figures A10 quotes and records them so a reader can see
which numbers are copied and which are recomputed.

Read-only. No model calls, no network. Run:
  /tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/synthesis/A10_verify_headline_numbers.py

Output: stdout plus synthesis/A10-verification.txt
"""

from __future__ import annotations

import csv
import io
import os
import statistics
from contextlib import redirect_stdout

BASE = os.path.join(os.path.dirname(__file__), "..")
CAND = os.path.join(BASE, "provenance", "canonical_rq1_candidates.csv")
ROWS = os.path.join(BASE, "provenance", "canonical_rq1_rows.csv")
OVERALL = os.path.join(BASE, "reliability", "A04-detector-overall.csv")
PERCLASS = os.path.join(BASE, "reliability", "A04-detector-per-class.csv")

GENERAL = 16  # RQ1 general-purpose roster
LABELS = ("syntax", "runtime", "functional", "correct")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main() -> str:
    out = io.StringIO()
    cands = read_csv(CAND)
    ref = [set(r["reference_labels"].split("|")) for r in cands]
    n = len(ref)
    print(f"candidates (DETECTION_TEST, candidate_key) = {n}", file=out)

    # ---- trivial baselines (A03 section 4, recomputed) -------------------
    support = {lab: sum(1 for s in ref if lab in s) for lab in LABELS}
    print(f"candidate-level supports: {support}", file=out)
    f1_correct = 2 * (support['correct'] / n) / (support['correct'] / n + 1.0)
    print(f"always-{{correct}} exact-set accuracy = {support['correct']}/{n} "
          f"= {support['correct']/n:.4f}", file=out)
    print(f"always-{{correct}} macro-F1 (F1_correct/4) = {f1_correct/4:.4f}", file=out)

    overall = [r for r in read_csv(OVERALL)
               if r["unit"] == "candidate_majority"
               and r["roster_block"] == "RQ1_general_purpose"]
    perclass = [r for r in read_csv(PERCLASS)
                if r["unit"] == "candidate_majority"
                and r["roster_block"] == "RQ1_general_purpose"
                and r["raw_is_fenced"] == "all"]
    assert len(overall) == GENERAL, len(overall)

    accs = sorted((float(r["exact_match_accuracy"]), r["detector_model"]) for r in overall)
    floor = support['correct'] / n
    below = [a for a, _ in accs if a < floor]
    print(f"general detectors below the always-correct floor: {len(below)}/{GENERAL}", file=out)
    mf1 = sorted((float(r["macro_f1_project"]), r["detector_model"]) for r in overall)
    print(f"macro-F1 range across 16 general: {mf1[0][0]:.4f} ({mf1[0][1]}) .. "
          f"{mf1[-1][0]:.4f} ({mf1[-1][1]})", file=out)
    print(f"general detectors below trivial macro-F1 {f1_correct/4:.4f}: "
          f"{sum(1 for v, _ in mf1 if v < f1_correct/4)}/{GENERAL}", file=out)

    # ---- runtime recall (A04 per-class, candidate unit) ------------------
    rt = {r["detector_model"]: float(r["recall"]) for r in perclass if r["label"] == "runtime"}
    rt_sorted = sorted(rt.items(), key=lambda kv: kv[1])
    print(f"runtime recall, 16 general: min {rt_sorted[0][1]:.4f} ({rt_sorted[0][0]}), "
          f"median {statistics.median(rt.values()):.4f}, max {rt_sorted[-1][1]:.4f} "
          f"({rt_sorted[-1][0]})", file=out)
    print(f"runtime recall < 0.20: {sum(1 for v in rt.values() if v < 0.20)}/{GENERAL}", file=out)
    print(f"runtime recall < 0.33: {sum(1 for v in rt.values() if v < 1/3)}/{GENERAL}", file=out)

    sy = {r["detector_model"]: r["recall"] for r in perclass if r["label"] == "syntax"}
    print(f"syntax recall values (16 general): "
          f"{sorted(float(v) for v in sy.values())}", file=out)
    syn_p = [r["precision"] for r in perclass if r["label"] == "syntax"]
    syn_p_num = [float(p) for p in syn_p if p not in ("undefined", "")]
    print(f"syntax precision, defined cells: max {max(syn_p_num):.4f}, "
          f"undefined cells {len(syn_p) - len(syn_p_num)}", file=out)

    # ---- any-failure alert view (A04 overall, candidate unit) ------------
    fp = sum(int(r["anyfail_fp"]) for r in overall)
    tp = sum(int(r["anyfail_tp"]) for r in overall)
    tn = sum(int(r["anyfail_tn"]) for r in overall)
    fn = sum(int(r["anyfail_fn"]) for r in overall)
    print(f"pooled 16-detector alert groups: TP={tp} FP={fp} TN={tn} FN={fn}", file=out)
    print(f"pooled precision={tp/(tp+fp):.4f} recall={tp/(tp+fn):.4f} "
          f"false-alarm rate on correct={fp/(fp+tn):.4f}", file=out)
    best_p = max(overall, key=lambda r: float(r["anyfail_precision"]))
    best_r = max(overall, key=lambda r: float(r["anyfail_recall"]))
    print(f"max alert precision {best_p['anyfail_precision']} ({best_p['detector_model']}) "
          f"with recall {best_p['anyfail_recall']}", file=out)
    print(f"max alert recall {best_r['anyfail_recall']} ({best_r['detector_model']}) "
          f"with precision {best_r['anyfail_precision']}", file=out)

    # ---- top-2 separation and its margins --------------------------------
    top = sorted(overall, key=lambda r: -float(r["exact_match_accuracy"]))[:3]
    for r in top:
        print(f"top-3 exact-set: {r['detector_model']:22s} "
              f"{r['exact_match_n']}/{r['exact_match_denom']} "
              f"= {r['exact_match_accuracy']}", file=out)

    # ---- task/candidate structure ----------------------------------------
    tasks = {r["task_id"] for r in cands}
    print(f"distinct tasks = {len(tasks)}; candidates per task = "
          f"{n/len(tasks):.3f}", file=out)
    failing = sum(1 for s in ref if s != {"correct"})
    print(f"reference-failing candidates = {failing}/{n} = {failing/n:.4f}", file=out)
    return out.getvalue()


if __name__ == "__main__":
    text = main()
    print(text)
    dest = os.path.join(os.path.dirname(__file__), "A10-verification.txt")
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write("A10 headline-number verification\n"
                 "input: provenance/canonical_rq1_candidates.csv, "
                 "reliability/A04-detector-overall.csv, "
                 "reliability/A04-detector-per-class.csv\n"
                 "script: synthesis/A10_verify_headline_numbers.py\n\n")
        fh.write(text)
    print(f"[written] {dest}")
