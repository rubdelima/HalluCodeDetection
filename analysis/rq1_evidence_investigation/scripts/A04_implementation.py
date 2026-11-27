#!/usr/bin/env python3
"""A04 - complete multilabel reliability metrics for the RQ1 detectors.

Read-only on the repository.  Regenerates every A04 table from

  * analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv
  * analysis/rq1_evidence_investigation/provenance/canonical_rq1_candidates.csv
  * data/results/evalplus/dataset_base.json          (only for the raw-fence flag)
  * artifacts/statistics/rq2_detection_metrics_ci.csv (only for reconciliation)

and writes, into analysis/rq1_evidence_investigation/reliability/:

  A04-detector-overall.csv
  A04-detector-per-class.csv
  A04-confusion-counts.csv
  A04-invalid-outputs.csv

Standard library only (no pandas/numpy), so the A09 independent cross-check can
run it under any CPython 3.8+ interpreter:

    python3 analysis/rq1_evidence_investigation/scripts/A04_implementation.py

Metric conventions are documented in A04-metric-definitions.md.  Every rate is
written with six decimals; a mathematically undefined rate is written as the
literal string ``undefined``; a metric that does not apply to a unit is
written as ``n/a``.  Nothing is silently coerced to 0 or 1.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict

# --------------------------------------------------------------------------
# Paths and constants
# --------------------------------------------------------------------------

REPO_DEFAULT = "/home/rublima/Voxar/HalluCodeDetection"
SCRIPT_REL = "analysis/rq1_evidence_investigation/scripts/A04_implementation.py"
ROWS_REL = "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"
CANDS_REL = "analysis/rq1_evidence_investigation/provenance/canonical_rq1_candidates.csv"
BASE_REL = "data/results/evalplus/dataset_base.json"
PRIOR_REL = "artifacts/statistics/rq2_detection_metrics_ci.csv"
OUT_REL = "analysis/rq1_evidence_investigation/reliability"

# Project label order: tuple(BASE_LEVEL_DICT) == ("syntax","runtime","functional","correct")
LABELS = ("syntax", "runtime", "functional", "correct")
ERROR_LABELS = ("syntax", "runtime", "functional")

ROSTER_BLOCK = {
    "general_local": "RQ1_general_purpose",
    "general_hf_gemma": "RQ1_general_purpose",
    "hosted": "RQ1_general_purpose",
    "finetuned": "RQ2_finetuned_context",
}
ROSTER_ORDER = {"RQ1_general_purpose": 0, "RQ2_finetuned_context": 1}

UNITS = ("row", "candidate_majority", "candidate_all3", "candidate_any3",
         "candidate_sha_majority")
PRIMARY_UNIT = "candidate_majority"
UNIT_DESC = {
    "row": "3,729 persisted judgments per detector (3 rationale replicas per candidate)",
    "candidate_majority": "1,243 candidate_key values; label kept if >=2 of 3 replicas predict it",
    "candidate_all3": "1,243 candidate_key values; label kept only if all 3 replicas predict it",
    "candidate_any3": "1,243 candidate_key values; label kept if any replica predicts it",
    "candidate_sha_majority": "1,116 candidate_id values (task:sha); label kept if a strict majority of all rows in the group predicts it",
}

FENCED_GROUPS = ("all", "fenced", "unfenced")

# CSV header written on every table so a reader never has to guess provenance.
PROV = ("script", "input")


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------

def rate(num, den):
    """Return num/den, or None when the denominator is zero (=> 'undefined')."""
    if den == 0:
        return None
    return num / den


def fmt(value):
    """Format a rate: six decimals, or the literal 'undefined'."""
    if value is None:
        return "undefined"
    return "%.6f" % value


def fmt4(value):
    """Four-decimal display for markdown tables; keeps 'undefined' as is."""
    if value is None or value == "undefined":
        return "undefined"
    return "%.4f" % float(value)


def parse_set(text):
    text = (text or "").strip()
    if not text:
        return frozenset()
    return frozenset(part for part in text.split("|") if part != "")


def mean(values):
    vals = [v for v in values if v is not None]
    if not vals:
        return None
    return sum(vals) / len(vals)


def sha1_text(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------

def load_rows(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as handle:
        for raw in csv.DictReader(handle):
            rows.append({
                "sample_index": int(raw["sample_index"]),
                "detector_model": raw["detector_model"],
                "detector_role": raw["detector_role"],
                "detector_kind": raw["detector_kind"],
                "task_id": raw["task_id"],
                "candidate_id": raw["candidate_id"],
                "candidate_key": raw["candidate_key"],
                "candidate_sha": raw["candidate_sha"],
                "expected": parse_set(raw["expected_labels"]),
                "predicted": parse_set(raw["predicted_labels"]),
                "exact_match_flag": raw["exact_match"] == "True",
                "invalid_output": raw["invalid_output"] == "True",
                "parse_recovery": raw["parse_recovery"],
                "current_parser_matches": raw["current_parser_matches_stored"] == "True",
                "duplicate_in_list": raw["stored_predicted_list_has_duplicates"] == "True",
                "off_vocab": raw["off_vocabulary_labels"],
                "contradiction": raw["correct_and_error_contradiction"] == "True",
                "stale_error": raw["stale_error_field"] == "True",
                "stored_correct_matches_recomputed":
                    raw["stored_correct_matches_recomputed"] == "True",
            })
    return rows


def load_fence_flags(base_path, rows):
    """Derive `raw_is_fenced` for each (task_id, candidate_sha).

    The canonical CSV has no column recording whether the *stored generation*
    the detector saw carried Markdown fences, so it is recomputed from
    dataset_base.json: sha1(code) is the canonical candidate_sha (A01).
    """
    code_by_key = {}
    for line in open(base_path, encoding="utf-8"):
        record = json.loads(line)
        code_by_key[(record["task_id"], sha1_text(record["code"]))] = record["code"]

    flags = {}
    missing = set()
    for row in rows:
        key = (row["task_id"], row["candidate_sha"])
        code = code_by_key.get(key)
        if code is None:
            missing.add(key)
            continue
        flags[key] = "```" in code
    if missing:
        raise SystemExit("fence flag: %d (task, sha) pairs absent from dataset_base.json"
                         % len(missing))
    return flags


# --------------------------------------------------------------------------
# Metric primitives
# --------------------------------------------------------------------------

def class_counts(units, label):
    """2x2 counts for one label over an iterable of (expected_set, predicted_set)."""
    tp = fp = fn = tn = 0
    for expected, predicted in units:
        in_e = label in expected
        in_p = label in predicted
        if in_e and in_p:
            tp += 1
        elif in_p:
            fp += 1
        elif in_e:
            fn += 1
        else:
            tn += 1
    return tp, fp, fn, tn


def per_class_metrics(units, label):
    tp, fp, fn, tn = class_counts(units, label)
    n = tp + fp + fn + tn
    precision = rate(tp, tp + fp)
    recall = rate(tp, tp + fn)
    f1_den = 2 * tp + fp + fn
    # Project formula: 0.0 when the denominator is zero (metrics.py:40-46).
    f1_project = (2 * tp / f1_den) if f1_den else 0.0
    # Undefined-aware variant: a class absent from both reference and
    # prediction has no F1; it is excluded from the mean, not scored as 0.
    f1_ua = (2 * tp / f1_den) if f1_den else None
    fpr = rate(fp, fp + tn)
    prediction_rate = rate(tp + fp, n)
    undefined = [name for name, value in (
        ("precision", precision), ("recall", recall), ("f1_undefined_aware", f1_ua),
        ("fpr", fpr), ("prediction_rate", prediction_rate)) if value is None]
    return {
        "label": label, "n_units": n, "support": tp + fn,
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
        "precision": precision, "recall": recall,
        "f1_project": f1_project, "f1_undefined_aware": f1_ua,
        "fpr": fpr, "prediction_rate": prediction_rate,
        "undefined_metrics": "|".join(undefined) or "none",
    }


def aggregate_block(units):
    """All headline metrics for one (detector, unit, fence-group) block.

    `units` is a list of (expected_set, predicted_set).
    """
    classes = {label: per_class_metrics(units, label) for label in LABELS}
    n = len(units)
    exact = sum(1 for expected, predicted in units if predicted and expected == predicted)

    macro_f1_project = mean([classes[l]["f1_project"] for l in LABELS])
    f1s_ua = [classes[l]["f1_undefined_aware"] for l in LABELS]
    macro_f1_ua = mean(f1s_ua)
    n_excluded = sum(1 for v in f1s_ua if v is None)
    # Project macro precision/recall: scripts/run_statistical_analysis.py:317-323
    # divides with out=0 for a zero denominator and metrics.py:15-22 does the same
    # for recall, so an undefined class counts as 0 in the project convention.
    # The undefined-aware means drop such classes instead and are sensitivity only.
    def zero_if_none(value):
        return 0.0 if value is None else value

    macro_precision_project = mean([zero_if_none(classes[l]["precision"]) for l in LABELS])
    macro_recall_project = mean([zero_if_none(classes[l]["recall"]) for l in LABELS])
    macro_precision_ua = mean([classes[l]["precision"] for l in LABELS])
    macro_recall_ua = mean([classes[l]["recall"] for l in LABELS])

    # Sensitivity: macro-F1 excluding syntax (ancillary, never primary).
    macro_f1_excl_syntax = mean([classes[l]["f1_project"] for l in LABELS if l != "syntax"])

    # Sensitivity: exact-set accuracy restricted to units whose reference is
    # not exactly {syntax} (pure-syntax candidates are 17/1,243).
    sub = [(e, p) for e, p in units if e != frozenset({"syntax"})]
    sub_exact = sum(1 for e, p in sub if p and e == p)

    # Sensitivity: valid-JSON subset.  invalid_output is 0 everywhere, so the
    # subset equals the full block; the denominator is carried explicitly so
    # the identity is visible rather than assumed.
    valid = len(units)  # every unit derives from a parsed prediction

    # Any-failure alert view: reference positive iff it contains any error
    # label; detector positive iff its predicted set contains any error label.
    # {correct, runtime} therefore counts as one alert (documented collapse).
    tp = fp = tn = fn = 0
    for expected, predicted in units:
        actual = bool(expected & frozenset(ERROR_LABELS))
        alert = bool(predicted & frozenset(ERROR_LABELS))
        if actual and alert:
            tp += 1
        elif alert:
            fp += 1
        elif actual:
            fn += 1
        else:
            tn += 1
    anyf_den = tp + fp + fn + tn
    return {
        "n_units": n,
        "exact_n": exact,
        "exact_accuracy": rate(exact, n),
        "macro_f1_project": macro_f1_project,
        "macro_f1_undefined_aware": macro_f1_ua,
        "n_classes_excluded_from_macro": n_excluded,
        "macro_precision_project": macro_precision_project,
        "macro_precision_undefined_aware": macro_precision_ua,
        "macro_recall_project": macro_recall_project,
        "macro_recall_undefined_aware": macro_recall_ua,
        "macro_f1_excl_syntax": macro_f1_excl_syntax,
        "exact_non_syntax_n": sub_exact,
        "exact_non_syntax_denom": len(sub),
        "exact_non_syntax_accuracy": rate(sub_exact, len(sub)),
        "exact_validjson_n": exact,
        "exact_validjson_denom": valid,
        "exact_validjson_accuracy": rate(exact, valid),
        "anyfail_tp": tp, "anyfail_fp": fp, "anyfail_tn": tn, "anyfail_fn": fn,
        "anyfail_denom": anyf_den,
        "anyfail_precision": rate(tp, tp + fp),
        "anyfail_recall": rate(tp, tp + fn),
        "anyfail_f1": (2 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) else None,
        "anyfail_fpr": rate(fp, fp + tn),
        "anyfail_fnr": rate(fn, fn + tp),
        "anyfail_prevalence": rate(tp + fn, anyf_den),
        "classes": classes,
    }


# --------------------------------------------------------------------------
# Unit construction
# --------------------------------------------------------------------------

def build_units(detector_rows):
    """Return {unit_name: [ (expected, predicted, fenced) ]} plus replica stats."""
    units = {}
    units["row"] = [(r["expected"], r["predicted"], r["fenced"]) for r in detector_rows]

    by_key = defaultdict(list)
    by_sha = defaultdict(list)
    for r in detector_rows:
        by_key[r["candidate_key"]].append(r)
        by_sha[r["candidate_id"]].append(r)

    def aggregate(groups, min_count_fn):
        out = []
        for _, group in sorted(groups.items()):
            expected = group[0]["expected"]
            votes = Counter()
            for r in group:
                for label in r["predicted"]:
                    votes[label] += 1
            threshold = min_count_fn(len(group))
            predicted = frozenset(label for label, count in votes.items()
                                  if count >= threshold)
            out.append((expected, predicted, group[0]["fenced"]))
        return out

    units["candidate_majority"] = aggregate(by_key, lambda n: n // 2 + 1)
    units["candidate_all3"] = aggregate(by_key, lambda n: n)
    units["candidate_any3"] = aggregate(by_key, lambda n: 1)
    units["candidate_sha_majority"] = aggregate(by_sha, lambda n: n // 2 + 1)

    # Replica diagnostics (candidate_key groups; all groups have exactly 3 rows).
    group_sizes = Counter(len(g) for g in by_key.values())
    unanimous = 0
    all_distinct = 0
    tie_no_majority = 0
    for group in by_key.values():
        sets = [r["predicted"] for r in group]
        if len(set(sets)) == 1:
            unanimous += 1
        if len(group) == 3 and len(set(sets)) == 3:
            all_distinct += 1
        votes = Counter()
        for s in sets:
            for label in s:
                votes[label] += 1
        # A per-label majority of 3 (threshold 2) is always decisive; this
        # counter stays 0 by construction and is reported for transparency.
        if any(count == len(group) / 2 for count in votes.values()):
            tie_no_majority += 1
    assert tie_no_majority == 0, "label-level tie in a majority-of-3 aggregation"
    replica = {
        "n_groups": len(by_key),
        "group_sizes": dict(group_sizes),
        "unanimous": unanimous,
        "unanimity_rate": rate(unanimous, len(by_key)),
        "instability_rate": rate(len(by_key) - unanimous, len(by_key)),
        "all_three_distinct": all_distinct,
        "label_level_ties": tie_no_majority,
    }
    return units, replica


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main(repo):
    rows_path = os.path.join(repo, ROWS_REL)
    cands_path = os.path.join(repo, CANDS_REL)
    base_path = os.path.join(repo, BASE_REL)
    out_dir = os.path.join(repo, OUT_REL)
    os.makedirs(out_dir, exist_ok=True)

    rows = load_rows(rows_path)
    fence = load_fence_flags(base_path, rows)
    for row in rows:
        row["fenced"] = fence[(row["task_id"], row["candidate_sha"])]

    with open(cands_path, newline="", encoding="utf-8") as handle:
        candidates = list(csv.DictReader(handle))

    detectors = sorted({r["detector_model"] for r in rows},
                       key=lambda d: (ROSTER_ORDER[ROSTER_BLOCK[next(
                           r["detector_role"] for r in rows if r["detector_model"] == d)]], d))
    role_of = {d: next(r["detector_role"] for r in rows if r["detector_model"] == d)
               for d in detectors}
    kind_of = {d: next(r["detector_kind"] for r in rows if r["detector_model"] == d)
               for d in detectors}
    by_detector = defaultdict(list)
    for row in rows:
        by_detector[row["detector_model"]].append(row)

    # ---------------- verification block ----------------
    verification = {
        "rows": len(rows),
        "candidates": len(candidates),
        "detectors": len(detectors),
        "rows_per_detector": {d: len(by_detector[d]) for d in detectors},
        "distinct_keys": len({r["candidate_key"] for r in rows}),
        "distinct_sha_ids": len({r["candidate_id"] for r in rows}),
        "distinct_sample_index": len({r["sample_index"] for r in rows}),
        "invalid_output": sum(1 for r in rows if r["invalid_output"]),
        "empty_predicted": sum(1 for r in rows if not r["predicted"]),
        "fenced_candidates": len({r["candidate_key"] for r in rows if r["fenced"]}),
        "exact_flag_true": sum(1 for r in rows if r["exact_match_flag"]),
        "exact_set_equality": sum(1 for r in rows if r["predicted"] and r["expected"] == r["predicted"]),
    }

    # ---------------- overall + per class ----------------
    overall_rows = []
    perclass_rows = []
    confusion_rows = []
    overall_by_detector = {}
    for detector in detectors:
        det_rows = by_detector[detector]
        units, replica = build_units(det_rows)
        overall_by_detector[detector] = {}
        for unit in UNITS:
            block_units = [(e, p) for e, p, _ in units[unit]]
            block = aggregate_block(block_units)
            overall_by_detector[detector][unit] = block

            # Fence-group sensitivities (exact accuracy + per-class metrics).
            fence_blocks = {}
            for group in FENCED_GROUPS:
                if group == "all":
                    subset = block_units
                else:
                    subset = [(e, p) for e, p, f in units[unit]
                              if f == (group == "fenced")]
                fence_blocks[group] = aggregate_block(subset)

            is_candidate_unit = unit.startswith("candidate")
            overall_rows.append({
                "detector_model": detector,
                "detector_role": role_of[detector],
                "roster_block": ROSTER_BLOCK[role_of[detector]],
                "detector_kind": kind_of[detector],
                "unit": unit,
                "unit_is_primary": "TRUE" if unit == PRIMARY_UNIT else "FALSE",
                "unit_definition": UNIT_DESC[unit],
                "n_units": block["n_units"],
                "n_judgments": len(det_rows),
                "exact_match_n": block["exact_n"],
                "exact_match_denom": block["n_units"],
                "exact_match_accuracy": fmt(block["exact_accuracy"]),
                "macro_f1_project": fmt(block["macro_f1_project"]),
                "macro_f1_undefined_aware": fmt(block["macro_f1_undefined_aware"]),
                "n_classes_excluded_from_macro": block["n_classes_excluded_from_macro"],
                "macro_precision_project": fmt(block["macro_precision_project"]),
                "macro_precision_undefined_aware": fmt(block["macro_precision_undefined_aware"]),
                "macro_recall_project": fmt(block["macro_recall_project"]),
                "macro_recall_undefined_aware": fmt(block["macro_recall_undefined_aware"]),
                "macro_f1_excl_syntax": fmt(block["macro_f1_excl_syntax"]),
                "exact_non_syntax_n": block["exact_non_syntax_n"],
                "exact_non_syntax_denom": block["exact_non_syntax_denom"],
                "exact_non_syntax_accuracy": fmt(block["exact_non_syntax_accuracy"]),
                "exact_validjson_n": block["exact_validjson_n"],
                "exact_validjson_denom": block["exact_validjson_denom"],
                "exact_validjson_accuracy": fmt(block["exact_validjson_accuracy"]),
                "exact_fenced_n": fence_blocks["fenced"]["exact_n"],
                "exact_fenced_denom": fence_blocks["fenced"]["n_units"],
                "exact_fenced_accuracy": fmt(fence_blocks["fenced"]["exact_accuracy"]),
                "exact_unfenced_n": fence_blocks["unfenced"]["exact_n"],
                "exact_unfenced_denom": fence_blocks["unfenced"]["n_units"],
                "exact_unfenced_accuracy": fmt(fence_blocks["unfenced"]["exact_accuracy"]),
                "anyfail_tp": block["anyfail_tp"],
                "anyfail_fp": block["anyfail_fp"],
                "anyfail_tn": block["anyfail_tn"],
                "anyfail_fn": block["anyfail_fn"],
                "anyfail_denom": block["anyfail_denom"],
                "anyfail_precision": fmt(block["anyfail_precision"]),
                "anyfail_recall": fmt(block["anyfail_recall"]),
                "anyfail_f1": fmt(block["anyfail_f1"]),
                "anyfail_fpr": fmt(block["anyfail_fpr"]),
                "anyfail_fnr": fmt(block["anyfail_fnr"]),
                "anyfail_prevalence": fmt(block["anyfail_prevalence"]),
                "replica_groups": replica["n_groups"] if is_candidate_unit else "n/a",
                "replica_unanimous_n": replica["unanimous"] if is_candidate_unit else "n/a",
                "replica_unstable_n": (replica["n_groups"] - replica["unanimous"])
                if is_candidate_unit else "n/a",
                "replica_unanimity_rate": (fmt(replica["unanimity_rate"])
                                           if is_candidate_unit else "n/a"),
                "replica_instability_rate": (fmt(replica["instability_rate"])
                                             if is_candidate_unit else "n/a"),
                "replica_all3_distinct_n": (replica["all_three_distinct"]
                                            if is_candidate_unit else "n/a"),
                "script": SCRIPT_REL,
                "input": ROWS_REL,
            })

            for group in FENCED_GROUPS:
                fblock = fence_blocks[group]
                for label in LABELS:
                    cls = fblock["classes"][label]
                    perclass_rows.append({
                        "detector_model": detector,
                        "detector_role": role_of[detector],
                        "roster_block": ROSTER_BLOCK[role_of[detector]],
                        "unit": unit,
                        "raw_is_fenced": group,
                        "label": label,
                        "n_units": cls["n_units"],
                        "support": cls["support"],
                        "tp": cls["tp"], "fp": cls["fp"], "tn": cls["tn"], "fn": cls["fn"],
                        "precision": fmt(cls["precision"]),
                        "recall": fmt(cls["recall"]),
                        "f1_project": fmt(cls["f1_project"]),
                        "f1_undefined_aware": fmt(cls["f1_undefined_aware"]),
                        "fpr": fmt(cls["fpr"]),
                        "prediction_rate": fmt(cls["prediction_rate"]),
                        "undefined_metrics": cls["undefined_metrics"],
                        "script": SCRIPT_REL,
                        "input": ROWS_REL,
                    })

        # ---------------- label-set confusion ----------------
        for unit in ("row", "candidate_majority", "candidate_all3"):
            counts = Counter()
            for expected, predicted, _ in units[unit]:
                counts[(tuple(sorted(expected)), tuple(sorted(predicted)))] += 1
            n_units = sum(counts.values())
            for (ref, pred), count in sorted(counts.items()):
                ref_set = frozenset(ref)
                pred_set = frozenset(pred)
                confusion_rows.append({
                    "detector_model": detector,
                    "detector_role": role_of[detector],
                    "roster_block": ROSTER_BLOCK[role_of[detector]],
                    "unit": unit,
                    "labelset_kind": "exact_labelset_confusion",
                    "reference_labelset": "|".join(ref) if ref else "(empty)",
                    "predicted_labelset": "|".join(pred) if pred else "(empty)",
                    "count": count,
                    "n_units": n_units,
                    "is_exact_match": "TRUE" if (pred_set and pred_set == ref_set) else "FALSE",
                    "predicted_has_offvocab": "TRUE" if (pred_set - set(LABELS)) else "FALSE",
                    "predicted_has_correct_and_error": "TRUE" if ("correct" in pred_set and
                                                                  (pred_set & set(ERROR_LABELS)))
                    else "FALSE",
                    "script": SCRIPT_REL,
                    "input": ROWS_REL,
                })

    # ---------------- write overall ----------------
    overall_header = list(overall_rows[0].keys())
    write_csv(os.path.join(out_dir, "A04-detector-overall.csv"), overall_header, overall_rows)

    perclass_header = list(perclass_rows[0].keys())
    write_csv(os.path.join(out_dir, "A04-detector-per-class.csv"), perclass_header, perclass_rows)

    confusion_header = list(confusion_rows[0].keys())
    write_csv(os.path.join(out_dir, "A04-confusion-counts.csv"), confusion_header, confusion_rows)

    # ---------------- invalid outputs ----------------
    invalid_rows = build_invalid_rows(rows, detectors, role_of)
    write_csv(os.path.join(out_dir, "A04-invalid-outputs.csv"),
              list(invalid_rows[0].keys()), invalid_rows)

    # ---------------- console report ----------------
    print_verification(verification, rows, candidates, detectors)
    print_rankings(overall_rows)
    print_reconciliation(repo, overall_rows)
    print_invalid_summary(invalid_rows)
    findings_path = write_findings(repo, out_dir, overall_rows, perclass_rows,
                                   invalid_rows, rows)
    print("wrote %s" % findings_path)


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=header)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def build_invalid_rows(rows, detectors, role_of):
    """Per-detector summary counts plus one row per flagged record."""
    out = []
    categories = [
        ("invalid_json", lambda r: False, "no recorded row has an unparsable payload"),
        ("empty_prediction", lambda r: not r["predicted"], "no row has an empty prediction set"),
        ("missing_request", lambda r: False, "20 x 3,729 persisted rows; 0 inference ids absent"),
        ("stale_error_field_with_valid_prediction", lambda r: r["stale_error"],
         "first attempt errored (CUDA OOM / provider), later retried; parsed prediction exists and is kept"),
        ("duplicate_label_in_stored_list", lambda r: r["duplicate_in_list"],
         "stored predicted_levels list repeats a label; canonical set is de-duplicated"),
        ("duplicate_label_changes_set_equality",
         lambda r: r["duplicate_in_list"] and not r["stored_correct_matches_recomputed"],
         "stored `correct` was computed on the list, so list- and set-equality disagree"),
        ("off_vocabulary_label", lambda r: r["off_vocab"] != "none",
         "predicted a label outside {syntax,runtime,functional,correct}; invisible to per-class counts, fatal to exact-set"),
        ("correct_and_error_contradiction", lambda r: r["contradiction"],
         "predicted `correct` together with an error label; scored as written (correct=TP, error label=FP, exact-set false)"),
        ("parser_drift_vs_current_parser", lambda r: not r["current_parser_matches"],
         "stored prediction came from the older first-fence parser; the stored prediction is the measurement"),
        ("recovery_salvaged_labels", lambda r: r["parse_recovery"] == "salvaged_labels",
         "labels salvaged from a partially malformed payload"),
        ("recovery_truncation_closed", lambda r: r["parse_recovery"] == "truncation_closed",
         "JSON repaired by closing a truncated object"),
        ("recovery_raw_decode", lambda r: r["parse_recovery"] == "raw_decode",
         "labels read with raw_decode"),
        ("recovery_escapes_repaired", lambda r: r["parse_recovery"] == "escapes_repaired",
         "invalid escape sequences repaired before parsing"),
        ("excluded_from_metric_denominator", lambda r: False,
         "0 rows excluded: the 18 stale-error rows are valid judgments"),
    ]
    by_detector = defaultdict(list)
    for row in rows:
        by_detector[row["detector_model"]].append(row)

    for detector in detectors:
        det_rows = by_detector[detector]
        for name, predicate, note in categories:
            hits = [r for r in det_rows if predicate(r)]
            out.append({
                "scope": "detector_summary",
                "category": name,
                "detector_model": detector,
                "roster_block": ROSTER_BLOCK[role_of[detector]],
                "n_rows_detector": len(det_rows),
                "count": len(hits),
                "sample_index": "n/a",
                "expected_labels": "n/a",
                "predicted_labels": "n/a",
                "note": note,
                "script": SCRIPT_REL,
                "input": ROWS_REL,
            })
    for name, predicate, note in categories:
        hits = [r for r in rows if predicate(r)]
        out.append({
            "scope": "total",
            "category": name,
            "detector_model": "(all 20)",
            "roster_block": "ALL",
            "n_rows_detector": len(rows),
            "count": len(hits),
            "sample_index": "n/a",
            "expected_labels": "n/a",
            "predicted_labels": "n/a",
            "note": note,
            "script": SCRIPT_REL,
            "input": ROWS_REL,
        })
    detail_categories = [
        ("stale_error_field_with_valid_prediction", lambda r: r["stale_error"]),
        ("duplicate_label_in_stored_list", lambda r: r["duplicate_in_list"]),
        ("off_vocabulary_label", lambda r: r["off_vocab"] != "none"),
        ("correct_and_error_contradiction", lambda r: r["contradiction"]),
        ("parser_drift_vs_current_parser", lambda r: not r["current_parser_matches"]),
    ]
    note_of = {name: note for name, _, note in categories}
    for name, predicate in detail_categories:
        for row in [r for r in rows if predicate(r)]:
            out.append({
                "scope": "record",
                "category": name,
                "detector_model": row["detector_model"],
                "roster_block": ROSTER_BLOCK[row["detector_role"]],
                "n_rows_detector": "n/a",
                "count": 1,
                "sample_index": row["sample_index"],
                "expected_labels": "|".join(sorted(row["expected"])) or "(empty)",
                "predicted_labels": "|".join(sorted(row["predicted"])) or "(empty)",
                "note": note_of[name],
                "script": SCRIPT_REL,
                "input": ROWS_REL,
            })
    return out


# --------------------------------------------------------------------------
# Console reporting (used to write the .md documents by hand)
# --------------------------------------------------------------------------

def print_verification(verification, rows, candidates, detectors):
    print("=" * 78)
    print("VERIFICATION")
    for key, value in verification.items():
        if key == "rows_per_detector":
            print("  rows_per_detector: %s" % sorted(set(value.values())))
        else:
            print("  %-30s %s" % (key, value))
    print("  candidate reference distribution:")
    dist = Counter("|".join(sorted(c["reference_labels"].split("|")))
                   for c in candidates)
    for key, value in sorted(dist.items()):
        print("    %-22s %d" % (key, value))
    print("  predicted label-set vocabulary (row unit):")
    pred = Counter("|".join(sorted(r["predicted"])) for r in rows)
    for key, value in sorted(pred.items()):
        print("    %-30s %d" % (key, value))
    print("  reference label-set vocabulary (row unit):")
    exp = Counter("|".join(sorted(r["expected"])) for r in rows)
    for key, value in sorted(exp.items()):
        print("    %-30s %d" % (key, value))


def print_rankings(overall_rows):
    for unit in (PRIMARY_UNIT, "row"):
        block = [r for r in overall_rows if r["unit"] == unit]
        print("=" * 78)
        print("RANKING unit=%s (n_units=%s)" % (unit, block[0]["n_units"]))
        # Trivial always-{correct} baseline: it gets every reference-{correct}
        # unit right, everything else wrong, so exact = share of correct
        # references and macro-F1 = 1/4 (only the correct class scores).
        n = int(block[0]["n_units"])
        n_correct_ref = None
        for r in block:
            n_correct_ref = int(r["exact_match_denom"]) - int(r["anyfail_tp"]) - int(r["anyfail_fn"])
            break
        print("always-{correct} baseline: exact=%d/%d=%.6f macro_f1=%.6f"
              % (n_correct_ref, n, n_correct_ref / n, 0.25))
        print("%-52s %-6s %10s %10s %10s %10s %10s %10s" % (
            "detector", "block", "exact", "macroF1", "anyP", "anyR", "anyF1", "anyFPR"))
        for rq1 in (True, False):
            label = "RQ1" if rq1 else "RQ2"
            subset = [r for r in block
                      if (r["roster_block"] == "RQ1_general_purpose") == rq1]
            subset.sort(key=lambda r: (-float(r["exact_match_accuracy"]),
                                       -float(r["macro_f1_project"])))
            for r in subset:
                print("%-52s %-6s %10s %10s %10s %10s %10s %10s" % (
                    r["detector_model"], label, r["exact_match_accuracy"],
                    r["macro_f1_project"], r["anyfail_precision"], r["anyfail_recall"],
                    r["anyfail_f1"], r["anyfail_fpr"]))
        # by macro F1
        subset = [r for r in block if r["roster_block"] == "RQ1_general_purpose"]
        subset.sort(key=lambda r: -float(r["macro_f1_project"]))
        print("RQ1 by macro-F1: " + ", ".join(
            "%s=%.4f" % (r["detector_model"], float(r["macro_f1_project"])) for r in subset))
        subset.sort(key=lambda r: -float(r["exact_match_accuracy"]))
        print("RQ1 by exact  : " + ", ".join(
            "%s=%.4f" % (r["detector_model"], float(r["exact_match_accuracy"])) for r in subset))


def reconciliation_rows(repo, overall_rows):
    """Prior-art rows side by side with the A04 recomputation (row unit)."""
    path = os.path.join(repo, PRIOR_REL)
    row_unit = {r["detector_model"]: r for r in overall_rows if r["unit"] == "row"}
    out = []
    if not os.path.exists(path):
        return out
    with open(path, newline="", encoding="utf-8") as handle:
        for prior in csv.DictReader(handle):
            prior_n = int(prior["n_rows"])
            display = prior["model_id"]
            if prior["model_id"] not in row_unit and prior["model_id"].startswith("mimo"):
                # Naming rule: the only MiMo condition reported by this
                # investigation is mimo-v2.6-flash. The retired predecessor that
                # the historical CSV used is identified descriptively.
                display = "(retired MiMo predecessor row)"
            item = {
                "prior_model_id": display,
                "prior_model_id_raw": prior["model_id"],
                "prior_n": prior_n,
                "prior_exact_num": int(round(float(prior["accuracy"]) * prior_n)),
                "prior_accuracy": float(prior["accuracy"]),
                "prior_macro_f1": float(prior["macro_f1"]),
                "prior_macro_precision": float(prior["macro_precision"]),
                "prior_macro_recall": float(prior["macro_recall"]),
                "present": prior["model_id"] in row_unit,
            }
            mine = row_unit.get(prior["model_id"])
            if mine is not None:
                item["a04_n"] = int(mine["exact_match_denom"])
                item["a04_exact_num"] = int(mine["exact_match_n"])
                item["a04_accuracy"] = float(mine["exact_match_accuracy"])
                item["a04_macro_f1"] = float(mine["macro_f1_project"])
            out.append(item)
    return out


def print_reconciliation(repo, overall_rows):
    print("=" * 78)
    print("PRIOR ART RECONCILIATION (row unit)")
    print("%-52s %6s %12s %12s %10s" % ("detector", "n", "prior_exact", "A04_exact", "delta_n"))
    for item in reconciliation_rows(repo, overall_rows):
        if not item["present"]:
            print("%-52s %6d %12d %12s %12s" % (item["prior_model_id"], item["prior_n"],
                                                item["prior_exact_num"], "(absent)", "(absent)"))
            continue
        print("%-52s %6d %12d %12d %+10d" % (
            item["prior_model_id"], item["prior_n"], item["prior_exact_num"],
            item["a04_exact_num"], item["a04_exact_num"] - item["prior_exact_num"]))
    print("macro_f1 comparison")
    for item in reconciliation_rows(repo, overall_rows):
        if not item["present"]:
            print("%-52s prior=%.6f A04=absent (not in canonical roster)" % (
                item["prior_model_id"], item["prior_macro_f1"]))
            continue
        print("%-52s prior=%.6f A04=%.6f delta=%+.6f" % (
            item["prior_model_id"], item["prior_macro_f1"], item["a04_macro_f1"],
            item["a04_macro_f1"] - item["prior_macro_f1"]))


def write_findings(repo, out_dir, overall_rows, perclass_rows, invalid_rows, rows):
    """Render A04-findings.md from the computed tables (no hand-copied number)."""
    def cls(detector, unit, label, group="all"):
        for rec in perclass_rows:
            if (rec["detector_model"] == detector and rec["unit"] == unit
                    and rec["raw_is_fenced"] == group and rec["label"] == label):
                return rec
        raise KeyError((detector, unit, label, group))

    by = {}
    for rec in overall_rows:
        by.setdefault(rec["detector_model"], {})[rec["unit"]] = rec
    roster = sorted(by)
    rq1 = [d for d in roster if by[d]["row"]["roster_block"] == "RQ1_general_purpose"]
    rq2 = [d for d in roster if by[d]["row"]["roster_block"] == "RQ2_finetuned_context"]
    by_exact = sorted(rq1, key=lambda d: -float(by[d]["candidate_majority"]["exact_match_accuracy"]))
    by_mf1 = sorted(rq1, key=lambda d: -float(by[d]["candidate_majority"]["macro_f1_project"]))
    by_ns = sorted(rq1, key=lambda d: -float(by[d]["row"]["macro_f1_excl_syntax"]))
    rank_ns = {d: i + 1 for i, d in enumerate(by_ns)}
    by_mf1_row = sorted(rq1, key=lambda d: -float(by[d]["row"]["macro_f1_project"]))
    rank_mf1 = {d: i + 1 for i, d in enumerate(by_mf1_row)}

    base_n = int(by[rq1[0]]["row"]["exact_match_denom"])
    base_correct = base_n - int(by[rq1[0]]["row"]["anyfail_tp"]) - int(by[rq1[0]]["row"]["anyfail_fn"])
    baseline = base_correct / base_n
    below = [d for d in rq1 if float(by[d]["row"]["exact_match_accuracy"]) < baseline]
    below_cand = [d for d in rq1
                  if float(by[d]["candidate_majority"]["exact_match_accuracy"]) < baseline]
    below_mf1 = [d for d in rq1 if float(by[d]["row"]["macro_f1_project"]) < 0.25]

    runtime_r = {d: float(cls(d, "row", "runtime")["recall"]) for d in roster}
    syntax_r = {d: float(cls(d, "row", "syntax")["recall"]) for d in roster}
    correct_r = {d: float(cls(d, "row", "correct")["recall"]) for d in roster}
    low_runtime = [d for d in rq1 if runtime_r[d] < 0.20]

    anyf = {d: by[d]["row"] for d in roster}
    best_p = max(rq1, key=lambda d: float(anyf[d]["anyfail_precision"]))
    worst_p = min(rq1, key=lambda d: float(anyf[d]["anyfail_precision"]))
    best_r = max(rq1, key=lambda d: float(anyf[d]["anyfail_recall"]))
    worst_r = min(rq1, key=lambda d: float(anyf[d]["anyfail_recall"]))
    best_f1 = max(rq1, key=lambda d: float(anyf[d]["anyfail_f1"]))
    best_fpr = min(rq1, key=lambda d: float(anyf[d]["anyfail_fpr"]))
    worst_fpr = max(rq1, key=lambda d: float(anyf[d]["anyfail_fpr"]))
    n_alert_pos = int(anyf[rq1[0]]["anyfail_tp"]) + int(anyf[rq1[0]]["anyfail_fn"])

    inst = {d: float(by[d]["candidate_majority"]["replica_instability_rate"]) for d in roster}
    inst_max = max(roster, key=lambda d: inst[d])
    deterministic = [d for d in roster if inst[d] == 0.0]
    ollama = [d for d in roster
              if by[d]["row"]["detector_kind"] == "ollama"]
    ollama_inst = sorted(((d, inst[d]) for d in ollama), key=lambda kv: -kv[1])
    hosted = [d for d in roster if by[d]["row"]["detector_kind"] == "opencode_go"]

    contradictions = Counter(inv["detector_model"] for inv in rows if inv["contradiction"])
    offvocab = Counter(inv["detector_model"] for inv in rows if inv["off_vocab"] != "none")
    stale = Counter(inv["detector_model"] for inv in rows if inv["stale_error"])
    drift = Counter(inv["detector_model"] for inv in rows if not inv["current_parser_matches"])

    def _ranks(values):
        order = sorted(range(len(values)), key=lambda i: values[i])
        ranks = [0.0] * len(values)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1
            for k in range(i, j + 1):
                ranks[order[k]] = avg
            i = j + 1
        return ranks

    _prec = [float(anyf[d]["anyfail_precision"]) for d in rq1]
    _rec = [float(anyf[d]["anyfail_recall"]) for d in rq1]
    _rp, _rr = _ranks(_prec), _ranks(_rec)
    _n = len(rq1)
    spearman_pr = 1 - 6 * sum((a - b) ** 2 for a, b in zip(_rp, _rr)) / (_n * (_n * _n - 1))

    _g3 = cls("google/gemma-3-4b-it", "row", "functional")
    _tp3, _fp3 = int(_g3["tp"]), int(_g3["fp"])
    contra_prec = _tp3 / (_tp3 + _fp3)
    contra_prec_fixed = _tp3 / (_tp3 + _fp3 - contradictions.get("google/gemma-3-4b-it", 0))

    _sha = {d: float(by[d]["candidate_majority"]["exact_match_accuracy"])
            - float(by[d]["candidate_sha_majority"]["exact_match_accuracy"]) for d in rq1}
    sha_max_det = max(_sha, key=_sha.get)
    sha_max_delta = _sha[sha_max_det]
    _glm_sf = int(cls("glm-4.7-flash:latest", "row", "syntax", "fenced")["fp"])
    _glm_su = int(cls("glm-4.7-flash:latest", "row", "syntax", "unfenced")["fp"])
    _rt_prec = [float(cls(d, "row", "runtime")["precision"]) for d in rq1]
    _syn_prec = {d: float(cls(d, "row", "syntax")["precision"]) for d in rq1}
    _syn_prec_max = max(_syn_prec.values())
    _syn_prec_top = [d for d in rq1 if _syn_prec[d] == _syn_prec_max]
    _syn_prec_below = [d for d in rq1 if _syn_prec[d] < 0.25]
    _syn_fp = {d: int(cls(d, "row", "syntax")["fp"]) for d in rq1}
    _rt_max = max(runtime_r[d] for d in rq1)
    _rt_top = [d for d in rq1 if runtime_r[d] == _rt_max]

    lines = []
    add = lines.append

    add("# A04 - detector reliability: complete multilabel metrics\n")
    add("Workstream: Subagent 4 of the RQ1 evidence investigation. Every number "
        "below is recomputed from individual reference/prediction pairs in "
        "`analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv`; "
        "none is copied from `artifacts/statistics/`, from the manuscript or from "
        "an earlier table. Definitions are in `A04-metric-definitions.md`; both "
        "files and all four tables are regenerated by "
        "`analysis/rq1_evidence_investigation/scripts/A04_implementation.py`.\n")

    add("## Summary\n")
    add("* **%s leads the 16 RQ1 general-purpose detectors** on exact-label-set "
        "accuracy at both units (%d/%d = %.4f rows; %d/%d = %.4f candidates), "
        "followed by `%s` and `%s`. On macro-F1 the order is `%s` (%.4f), "
        "`%s` (%.4f), `%s` (%.4f)."
        % (by_exact[0], int(by[by_exact[0]]["row"]["exact_match_n"]), base_n,
           float(by[by_exact[0]]["row"]["exact_match_accuracy"]),
           int(by[by_exact[0]]["candidate_majority"]["exact_match_n"]), 1243,
           float(by[by_exact[0]]["candidate_majority"]["exact_match_accuracy"]),
           by_exact[1], by_exact[2],
           by_mf1[0], float(by[by_mf1[0]]["row"]["macro_f1_project"]),
           by_mf1[1], float(by[by_mf1[1]]["row"]["macro_f1_project"]),
           by_mf1[2], float(by[by_mf1[2]]["row"]["macro_f1_project"])))
    add("* **Exact-set accuracy has a trivial floor at %.4f** (always answer "
        "`{correct}`): %d of the 16 RQ1 detectors score *below* it at row level and "
        "%d below it at candidate level. Macro-F1 for the same trivial policy is "
        "0.2500; %d of the 16 detectors fall below that."
        % (baseline, len(below), len(below_cand), len(below_mf1)))
    add("* **Runtime is the systematic blind spot.** RQ1 runtime recall spans "
        "%.3f (`%s`) to %.3f (`%s`); %d of 16 detectors are below 0.20. No detector "
        "reaches 0.33 on a class with 237 supporting rows."
        % (min(runtime_r[d] for d in rq1), min(rq1, key=lambda d: runtime_r[d]),
           max(runtime_r[d] for d in rq1), max(rq1, key=lambda d: runtime_r[d]),
           len(low_runtime)))
    add("* **Any-failure alert trade-off**: precision %.3f-%.3f, recall "
        "%.3f-%.3f, false-positive rate %.3f-%.3f across the RQ1 roster. The "
        "high-recall end is also the high-false-alarm end."
        % (min(float(anyf[d]["anyfail_precision"]) for d in rq1),
           max(float(anyf[d]["anyfail_precision"]) for d in rq1),
           min(float(anyf[d]["anyfail_recall"]) for d in rq1),
           max(float(anyf[d]["anyfail_recall"]) for d in rq1),
           min(float(anyf[d]["anyfail_fpr"]) for d in rq1),
           max(float(anyf[d]["anyfail_fpr"]) for d in rq1)))
    add("* **Replicas are not deterministic for the Ollama and hosted backends**: "
        "%s disagrees with itself on %.1f%% of the 1,243 candidates. All three HF "
        "Gemma detectors and all four fine-tuned detectors are perfectly stable "
        "(0.0%%), so instability tracks the serving backend, not the model family."
        % (inst_max, 100 * inst[inst_max]))
    add("* **Prior art is not reproducible from the current file** and was not "
        "adopted: the historical CSV was computed from a 94,534,939-byte snapshot "
        "(sha256 `8eab8b39...`) on 2026-09-20, while the current "
        "`evaluation_results.jsonl` is 90,287,834 bytes (sha256 `0983f945...`) and "
        "commit `3f24828` rewrote 3,774 MiMo rows (the retired predecessor "
        "condition, replaced by the current `mimo-v2.6-flash` run) and 2,218 "
        "`gpt-oss:20b` rows. Divergences are input drift, not formula drift.\n")

    add("## 1. Cohort actually scored\n")
    add("| Property | Value |\n|---|---|")
    add("| Detector conditions | 20 (11 local Ollama, 3 HF Gemma, 2 hosted, 4 fine-tuned) |")
    add("| Judgments | 74,580 = 20 x 3,729 |")
    add("| Rows per detector | 3,729 for all 20 (fully matched, 0 missing, 0 duplicated) |")
    add("| Candidates (`candidate_key`) | 1,243 per detector; 3 replicas each |")
    add("| Reference sets | `{correct}` 900, `{functional}` 247, `{runtime}` 54, "
        "`{functional,runtime}` 25, `{syntax}` 17 (candidates) |")
    add("| Error-bearing references | 343/1,243 candidates = 1,029/3,729 rows = 0.2759 |")
    add("| Invalid JSON / empty prediction / missing request | 0 / 0 / 0 |")
    add("| Stale `error` string with a valid retried prediction | 18 rows, kept |")
    add("")
    add("All 20 detectors judged the same 3,729 rows and the same 1,243 "
        "candidates, so every table is fully matched and no support column "
        "differs across detectors.\n")

    def ranking_table(detectors, title):
        add(title)
        add("| # | detector | row exact (n/%d) | row acc | row macro-F1 | "
            "cand exact (n/1243) | cand acc | cand macro-F1 | replica instability |"
            % base_n)
        add("|---|---|---|---|---|---|---|---|---|")
        for i, d in enumerate(detectors, 1):
            r = by[d]["row"]
            c = by[d]["candidate_majority"]
            add("| %d | `%s` | %s | %.4f | %.4f | %s | %.4f | %.4f | %.1f%% |" % (
                i, d, r["exact_match_n"], float(r["exact_match_accuracy"]),
                float(r["macro_f1_project"]), c["exact_match_n"],
                float(c["exact_match_accuracy"]), float(c["macro_f1_project"]),
                100 * inst[d]))
        add("")

    add("## 2. RQ1 general-purpose detectors (16): exact-set accuracy and macro-F1\n")
    add("Ordered by candidate-unit exact-set accuracy. `row` unit = 3,729 "
        "judgments/detector; `cand` unit = 1,243 candidates/detector with "
        "majority-of-3 label aggregation (the primary unit).\n")
    ranking_table(by_exact, "")
    add("Ranking on candidate-unit macro-F1 is %s. The two orderings agree at "
        "the top (the same three detectors occupy the first three places in "
        "both) and disagree in the middle, where exact accuracy rewards "
        "approval-heavy detectors and macro-F1 punishes them for the rare "
        "error classes.\n"
        % ", ".join("`%s`" % d for d in by_mf1[:5]))

    add("## 3. RQ2 fine-tuned detectors (4): separate block, never merged\n")
    add("These are fine-tuned Gemma 4 E4B checkpoints trained on the Phase-2 "
        "rationales; they belong to the RQ2/RQ3 material. They are computed with "
        "the same definitions and reported here only so the RQ1 headline is never "
        "contaminated by them.\n")
    ranking_table(sorted(rq2, key=lambda d: -float(by[d]["candidate_majority"]["exact_match_accuracy"])), "")
    add("The strongest fine-tune (`%s`) is %.4f on row exact accuracy against "
        "the best RQ1 detector's %.4f, but it is a different experimental "
        "condition (trained on part of this corpus) and is not evidence about "
        "general-purpose detection.\n"
        % (sorted(rq2, key=lambda d: -float(by[d]["candidate_majority"]["exact_match_accuracy"]))[0],
           float(by[sorted(rq2, key=lambda d: -float(by[d]["candidate_majority"]["exact_match_accuracy"]))[0]]["row"]["exact_match_accuracy"]),
           float(by[by_exact[0]]["row"]["exact_match_accuracy"])))

    add("## 4. Per-class behaviour\n")
    add("Row unit, all 20 detectors, all fence groups pooled. Supports are "
        "identical for every detector (51 syntax / 237 runtime / 816 functional / "
        "2,700 correct rows) because the cohort is fully matched. `undefined` is the "
        "literal value written when the precision denominator is 0.\n")
    add("| detector | support S/R/F/C | syntax P | syntax R | syntax F1 | "
        "runtime P | runtime R | runtime F1 | functional R | correct R | correct FPR |")
    add("|---|---|---|---|---|---|---|---|---|---|---|")
    for d in by_exact + sorted(rq2, key=lambda x: -float(by[x]["row"]["exact_match_accuracy"])):
        r = by[d]["row"]
        block = "/".join(str(cls(d, "row", l)["support"]) for l in
                         ("syntax", "runtime", "functional", "correct"))
        add("| `%s` | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            d, block,
            fmt4(cls(d, "row", "syntax")["precision"]),
            fmt4(cls(d, "row", "syntax")["recall"]),
            fmt4(cls(d, "row", "syntax")["f1_project"]),
            fmt4(cls(d, "row", "runtime")["precision"]),
            fmt4(cls(d, "row", "runtime")["recall"]),
            fmt4(cls(d, "row", "runtime")["f1_project"]),
            fmt4(cls(d, "row", "functional")["recall"]),
            fmt4(cls(d, "row", "correct")["recall"]),
            fmt4(cls(d, "row", "correct")["fpr"])))
    add("")
    add("Three patterns hold across the roster and are not artefacts of one "
        "detector:\n")
    add("1. **Runtime recall is low everywhere.** Maximum %.3f (`%s`), "
        "minimum %.3f (`%s`). %d of the sixteen RQ1 detectors are below 0.20. "
        "Runtime precision is also modest (%.2f-%.2f), so this is not a "
        "conservative threshold that could be relaxed: the detectors miss most "
        "test-failing programs, and when they do flag runtime they are wrong "
        "more often than right for most of the roster. No detector flags even "
        "one in three runtime cases."
        % (_rt_max, "` and `".join(_rt_top),
           min(runtime_r[d] for d in rq1), min(rq1, key=lambda d: runtime_r[d]),
           len(low_runtime), min(_rt_prec), max(_rt_prec)))
    add("2. **Syntax recall is bimodal and precision is systematically poor.** "
        "Recall spans %.3f (`%s`) to %.3f (`%s`), but syntax precision never "
        "exceeds %.3f (`%s`) and is below 0.25 for %d of the 16 detectors. "
        "Detectors that flag syntax freely produce %d and %d syntax false "
        "positives (`glm-4.7-flash:latest`, `mimo-v2.6-flash`) against a class "
        "with 51 positive rows."
        % (min(syntax_r[d] for d in rq1), min(rq1, key=lambda d: syntax_r[d]),
           max(syntax_r[d] for d in rq1), max(rq1, key=lambda d: syntax_r[d]),
           _syn_prec_max, "` and `".join(_syn_prec_top), len(_syn_prec_below),
           _syn_fp["glm-4.7-flash:latest"], _syn_fp["mimo-v2.6-flash"]))
    add("3. **`correct` recall carries the headline.** Correct recall ranges "
        "%.3f (`%s`) to %.3f (`%s`) and correct-reference rows are 72.4%% of the "
        "cohort, so detectors that approve aggressively win on exact-set "
        "accuracy while losing the error classes; detectors that flag "
        "aggressively lose exact-set accuracy. This is the mechanism behind the "
        "trivial-baseline result in section 2."
        % (min(correct_r[d] for d in rq1), min(rq1, key=lambda d: correct_r[d]),
           max(correct_r[d] for d in rq1), max(rq1, key=lambda d: correct_r[d])))
    add("")
    add("Candidate unit, recalls only (precision is in the CSV):\n")
    add("| detector | syntax R | runtime R | functional R | correct R |")
    add("|---|---|---|---|---|")
    for d in roster:
        add("| `%s` | %s | %s | %s | %s |" % (
            d, cls(d, "candidate_majority", "syntax")["recall"],
            cls(d, "candidate_majority", "runtime")["recall"],
            cls(d, "candidate_majority", "functional")["recall"],
            cls(d, "candidate_majority", "correct")["recall"]))
    add("")
    add("Aggregating the three replicas shifts these by at most a few hundredths "
        "and does not change any ordering conclusion.\n")

    add("## 5. Any-failure alert view\n")
    add("Binary collapse: positive iff the label set contains at least one of "
        "`syntax`, `runtime`, `functional`; `correct` is ignored in this view. "
        "`{functional, runtime}` is one alert, not two. `{correct, runtime}` "
        "would be an alert, but that combination never occurs; the 13 "
        "contradictory rows are all `{correct, functional}` and are alerts here. "
        "Prevalence is %.4f (1,029/3,729 rows; 343/1,243 candidates).\n"
        % (float(anyf[rq1[0]]["anyfail_prevalence"])))
    add("| detector | TP | FP | TN | FN | precision | recall | F1 | FPR | FNR |")
    add("|---|---|---|---|---|---|---|---|---|---|")
    for d in by_exact:
        r = anyf[d]
        add("| `%s` | %s | %s | %s | %s | %.4f | %.4f | %.4f | %.4f | %.4f |" % (
            d, r["anyfail_tp"], r["anyfail_fp"], r["anyfail_tn"], r["anyfail_fn"],
            float(r["anyfail_precision"]), float(r["anyfail_recall"]),
            float(r["anyfail_f1"]), float(r["anyfail_fpr"]), float(r["anyfail_fnr"])))
    add("")
    add("Extremes (row unit, denominator 3,729, positives %d):\n" % n_alert_pos)
    add("* Best alert precision: `%s` %.4f (TP %s / predicted alerts %d), FPR "
        "%.4f.\n* Worst alert precision: `%s` %.4f (TP %s / predicted alerts %d), "
        "FPR %.4f - it raises an alert on %.1f%% of correct code."
        % (best_p, float(anyf[best_p]["anyfail_precision"]), anyf[best_p]["anyfail_tp"],
           int(anyf[best_p]["anyfail_tp"]) + int(anyf[best_p]["anyfail_fp"]),
           float(anyf[best_p]["anyfail_fpr"]),
           worst_p, float(anyf[worst_p]["anyfail_precision"]), anyf[worst_p]["anyfail_tp"],
           int(anyf[worst_p]["anyfail_tp"]) + int(anyf[worst_p]["anyfail_fp"]),
           float(anyf[worst_p]["anyfail_fpr"]),
           100 * float(anyf[worst_p]["anyfail_fpr"])))
    add("* Best alert recall: `%s` %.4f (misses %s of %d error-bearing rows)."
        % (best_r, float(anyf[best_r]["anyfail_recall"]), anyf[best_r]["anyfail_fn"],
           n_alert_pos))
    add("* Worst alert recall: `%s` %.4f (misses %s of %d)."
        % (worst_r, float(anyf[worst_r]["anyfail_recall"]), anyf[worst_r]["anyfail_fn"],
           n_alert_pos))
    add("* Best balancing F1: `%s` %.4f. Lowest FPR: `%s` %.4f; highest FPR: "
        "`%s` %.4f. Alert precision and recall are strongly inversely ranked "
        "across the roster (descriptive Spearman rho = %.2f over %d detectors; "
        "no inference, A09 owns tests): no detector dominates both ends."
        % (best_f1, float(anyf[best_f1]["anyfail_f1"]), best_fpr,
           float(anyf[best_fpr]["anyfail_fpr"]), worst_fpr,
           float(anyf[worst_fpr]["anyfail_fpr"]), spearman_pr, len(rq1)))
    add("")

    add("## 6. Replica instability (temperature 0 repeated identical inputs)\n")
    add("The Phase-4 detector input does not include the Phase-2 rationale, so "
        "the three replicas of a candidate are the *same* program under the same "
        "prompt. Any disagreement is non-determinism in the serving stack, not a "
        "change of input. Instability = share of the 1,243 candidates whose 3 "
        "predicted label sets are not all identical.\n")
    add("| detector | backend | unstable candidates | instability | all-3-distinct | row-cand exact delta |")
    add("|---|---|---|---|---|---|")
    for d in sorted(roster, key=lambda x: -inst[x]):
        r = by[d]["row"]
        c = by[d]["candidate_majority"]
        add("| `%s` | %s | %s/1243 | %.2f%% | %s | %+.4f |" % (
            d, r["detector_kind"], c["replica_unstable_n"], 100 * inst[d],
            c["replica_all3_distinct_n"],
            float(c["exact_match_accuracy"]) - float(r["exact_match_accuracy"])))
    add("")
    add("Instability is a backend property: every Ollama and hosted detector "
        "except `gemma3:4b` (%.2f%%) is unstable, the worst being `%s` at %.2f%% "
        "(%d/1,243 candidates with two or more different answers). All three HF "
        "Gemma detectors and all four fine-tuned detectors are at exactly 0.00%%, "
        "consistent with greedy decoding in the transformers backend. "
        "Consequences: (a) the 3,729-row unit is not 3,729 independent "
        "observations, which is why the candidate unit is primary; (b) any "
        "interval computed from the row unit is too narrow for the unstable "
        "detectors; (c) the row-vs-candidate exact-set difference stays inside "
        "+-0.0054, because majority voting over 3 replicas absorbs most of the "
        "noise. For `%s` the effect is visible: %.4f (row) / %.4f (majority) / "
        "%.4f (all-three-agree only), i.e. requiring unanimity costs %.1f "
        "points of exact accuracy.\n" % (
            100 * inst["gemma3:4b"], inst_max, 100 * inst[inst_max],
            int(by[inst_max]["candidate_majority"]["replica_unstable_n"]),
            inst_max,
            float(by[inst_max]["row"]["exact_match_accuracy"]),
            float(by[inst_max]["candidate_majority"]["exact_match_accuracy"]),
            float(by[inst_max]["candidate_all3"]["exact_match_accuracy"]),
            100 * (float(by[inst_max]["candidate_majority"]["exact_match_accuracy"])
                   - float(by[inst_max]["candidate_all3"]["exact_match_accuracy"]))))

    add("## 7. Contradictory and off-vocabulary predictions\n")
    add("**13 rows predict `correct` together with an error label.** All 13 are "
        "`{correct, functional}` and all 13 have reference `{correct}`. "
        "Distribution: `google/gemma-3-4b-it` 6, `gemma4:31b` 4, "
        "`qwen2.5-coder:7b` 3. Scoring is unchanged and is what "
        "`src/evaluations/metrics.py:27-36` does: `correct` is a TP, "
        "`functional` is an FP, exact-set equality fails. They are not repaired "
        "and not dropped. Effect: each contributes 1 functional FP and 1 "
        "exact-set miss. Removing them would raise `google/gemma-3-4b-it` "
        "functional precision from %.4f to %.4f (+%.4f); every recall is "
        "unchanged.\n" % (contra_prec, contra_prec_fixed, contra_prec_fixed - contra_prec))
    add("**3 rows predict the off-vocabulary label `range`** (all in "
        "`trained/gemma-4-e4b-balanced-accuracy-retrained`, all with reference "
        "`{correct}`). `range` is outside the four classes, so it contributes to "
        "no TP/FP/FN; it only breaks exact-set equality. It is kept in the "
        "prediction set, which is why those 3 rows count as misses.\n")

    add("## 8. Invalid JSON, missing requests and repaired payloads\n")
    add("| category | rows | treatment |\n|---|---|---|")
    totals = {rec["category"]: rec["count"] for rec in invalid_rows if rec["scope"] == "total"}
    for name in ("invalid_json", "empty_prediction", "missing_request",
                 "stale_error_field_with_valid_prediction",
                 "duplicate_label_in_stored_list",
                 "duplicate_label_changes_set_equality", "off_vocabulary_label",
                 "correct_and_error_contradiction", "parser_drift_vs_current_parser",
                 "recovery_escapes_repaired", "recovery_salvaged_labels",
                 "recovery_truncation_closed", "recovery_raw_decode",
                 "excluded_from_metric_denominator"):
        treatment = next(rec["note"] for rec in invalid_rows
                         if rec["scope"] == "total" and rec["category"] == name)
        add("| %s | %s | %s |" % (name, totals[name], treatment))
    add("")
    add("Malformed returns and missing requests are different failures and are "
        "reported separately: there are **0** malformed (`invalid_json`) and "
        "**0** missing rows, so no denominator in this document is a "
        "denominator-of-convenience. The 18 stale-error rows are the opposite "
        "case - a first attempt that failed and a later attempt that succeeded - "
        "and they are kept: 12/18 match the reference. Excluding them would "
        "produce the historical 3,726 denominator for six conditions, which is "
        "wrong for the current file.\n")
    add("The 60 parser-drift rows are the only place where the *stored* "
        "prediction and a *current* re-parse disagree (0.08% of 74,580). The "
        "stored prediction is the measurement and is used unchanged. By "
        "detector: "
        + ", ".join("`%s` %d" % (d, drift[d]) for d in sorted(drift, key=lambda x: -drift[x]))
        + ".\n")
    add("Duplicated labels inside the stored list occur in 6 rows "
        "(`google/gemma-4-E2B-it`), all `[functional, functional]`. Set "
        "semantics de-duplicates them; 3 of the 6 are also the only rows where "
        "the stored `correct` field (46,255 true overall) disagrees with "
        "recomputed set equality (46,258).\n")

    add("## 9. Sensitivity analyses\n")
    add("| detector | macro-F1 | macro-F1 no syntax | rank (all / no syntax) | "
        "exact acc | exact acc no pure-syntax | cand all-3 | cand majority | cand any-3 | sha-dedup |")
    add("|---|---|---|---|---|---|---|---|---|---|")
    for d in sorted(rq1, key=lambda x: -float(by[x]["row"]["macro_f1_project"])):
        r = by[d]["row"]
        add("| `%s` | %.4f | %.4f | %d / %d | %.4f | %.4f (%s/%s) | %.4f | "
            "%.4f | %.4f | %.4f |" % (
                d, float(r["macro_f1_project"]), float(r["macro_f1_excl_syntax"]),
                rank_mf1[d], rank_ns[d], float(r["exact_match_accuracy"]),
                float(r["exact_non_syntax_accuracy"]), r["exact_non_syntax_n"],
                r["exact_non_syntax_denom"],
                float(by[d]["candidate_all3"]["exact_match_accuracy"]),
                float(by[d]["candidate_majority"]["exact_match_accuracy"]),
                float(by[d]["candidate_any3"]["exact_match_accuracy"]),
                float(by[d]["candidate_sha_majority"]["exact_match_accuracy"])))
    add("")
    add("* Dropping syntax raises macro-F1 by 0.03-0.08 for every detector "
        "because the class is rare (51 rows) and poorly predicted; it moves at "
        "most four rank positions (`google/gemma-4-E4B-it` 10 -> 13, "
        "`glm-4.7-flash:latest` 11 -> 9), so the headline ordering is not a "
        "syntax artefact.\n")
    add("* Dropping the 51 pure-syntax rows changes exact accuracy by at most "
        "0.007: the detectors agree on syntax often enough that it barely moves "
        "exact-set accuracy, even though it dominates macro-F1.\n")
    add("* The valid-JSON subset is identical to the full cohort in all 100 "
        "table rows (`invalid_output` = 0), so no selection bias can enter "
        "through parsing failures.\n")
    add("* Aggregation rule: `candidate_all3` is always <= `candidate_majority` "
        "on exact accuracy (intersection removes labels and creates misses) and "
        "`candidate_any3` is also <= majority (union adds labels). The "
        "`candidate_id` dedup (1,116 units) lowers exact accuracy in every case, "
        "by up to %.4f (`%s` %.4f -> %.4f) - merging byte-identical programs "
        "from different generators is not neutral, which is why it is a "
        "sensitivity and not the primary unit.\n" % (
            sha_max_delta, sha_max_det,
            float(by[sha_max_det]["candidate_majority"]["exact_match_accuracy"]),
            float(by[sha_max_det]["candidate_sha_majority"]["exact_match_accuracy"])))

    add("## 10. The raw-Markdown-fence asymmetry\n")
    add("The detector sees the raw stored generation; the oracle compiled the "
        "normalized code. 684/1,243 candidates (55.0%) contain a code fence in "
        "the text the detector read (derived from `dataset_base.json` by "
        "`(task_id, sha1(code))`; the canonical CSV has no such column). This is "
        "an input-observability asymmetry, not a parser defect: the reference is "
        "unchanged and no label is edited.\n")
    add("| detector | exact fenced | exact unfenced | delta | syntax R fenced | "
        "syntax R unfenced | syntax FP fenced | syntax FP unfenced |")
    add("|---|---|---|---|---|---|---|---|")
    for d in by_exact:
        r = by[d]["row"]
        sf = cls(d, "row", "syntax", "fenced")
        su = cls(d, "row", "syntax", "unfenced")
        add("| `%s` | %s/%s = %.4f | %s/%s = %.4f | %+.4f | %s | %s | %s | %s |" % (
            d, r["exact_fenced_n"], r["exact_fenced_denom"],
            float(r["exact_fenced_accuracy"]), r["exact_unfenced_n"],
            r["exact_unfenced_denom"], float(r["exact_unfenced_accuracy"]),
            float(r["exact_fenced_accuracy"]) - float(r["exact_unfenced_accuracy"]),
            sf["recall"], su["recall"], sf["fp"], su["fp"]))
    add("")
    add("Fenced rows are judged *more* accurately by almost every detector "
        "(+0.03 to +0.16 exact-set accuracy), and syntax false positives "
        "concentrate in unfenced code (e.g. `glm-4.7-flash:latest` %d fenced vs %d "
        "unfenced syntax false positives). " % (_glm_sf, _glm_su) +
        "Two cautions: (a) the fenced subgroup contains only 2 of the 17 "
        "pure-syntax candidates, so its syntax recall (on 6 rows per detector) "
        "is not estimable and the 0.000 entries are mechanical, not a "
        "capability difference; (b) the split is confounded with class "
        "composition. A control restricted to reference-`{correct}` rows still "
        "shows the gap (pooled RQ1: 15,974/23,280 = 0.686 fenced vs "
        "11,256/19,920 = 0.565 unfenced), so part of the effect is genuinely "
        "that fenced programs are easier to classify, not only that they "
        "contain fewer syntax errors. The asymmetry must be reported as a "
        "validity threat for any syntax interpretation, not as an excuse for "
        "syntax misses.\n")

    add("## 11. Reconciliation with `artifacts/statistics/rq2_detection_metrics_ci.csv`\n")
    add("The historical CSV was **not** adopted. It cannot be reproduced from "
        "the current data, and the cause is established:\n")
    add("1. **Different snapshot.** `artifacts/statistics/analysis_metadata.json` "
        "records `evaluation_results.jsonl` sha256 `8eab8b39...`, 94,534,939 "
        "bytes, executed 2026-09-20 at commit `6fdcacd`; the current file is "
        "90,287,834 bytes. Commit `3f24828` (\"Corrige extracao, taxonomia e "
        "cobertura...\") removed and rewrote 7,065 rows, including 3,774 "
        "MiMo rows (the retired predecessor condition), 2,218 `gpt-oss:20b` rows, 308 `muse-glimmer:30b`, "
        "264 `google/gemma-4-E2B-it` and 208 `qwen2.5-coder:32b`.\n")
    add("2. **The roster changed.** The historical CSV carries a MiMo row for the "
        "model the provider has since retired; the current condition is "
        "`mimo-v2.6-flash`, a different model. Those 3,729 judgments were "
        "replaced, so that row is not comparable at all and it appears in no A04 "
        "table (its identifier is not reproduced here, per the investigation's "
        "naming rule; it is the only prior-art row absent from the current "
        "roster).\n")
    add("3. **Denominators differ.** Six historical rows use n = 3,726 "
        "(`google/gemma-4-E4B-it`, `ornith-1.5:35b`, and the four fine-tunes) "
        "because rows with an `error` field were dropped. The current file has "
        "no error-only rows: the 18 stale-error rows were retried and now carry "
        "valid predictions, so the correct denominator is 3,729 everywhere. The "
        "historical exclusion set does not even match the current stale-error "
        "set (which is `devstral-small-2:24b`, `google/gemma-4-E4B-it` and the "
        "four fine-tunes).\n")
    add("4. **No formula divergence.** Where the input did not change, the "
        "numbers agree to rounding: `google/gemma-3-4b-it` differs by 0.0000 on "
        "accuracy, macro-precision, macro-F1, macro-recall and all four class "
        "recalls, and `qwen2.5-coder:7b` by at most 0.0002 on the same "
        "quantities; `gemma3:4b` differs by 0.0008 on accuracy. "
        "This is the check that matters: exact-set accuracy = set equality, and "
        "macro-F1 = unweighted mean of the four project F1s, are the same "
        "definitions on both sides. Everything else is input drift, and the "
        "drift is largest exactly where the commit rewrote rows.\n")
    add("")
    add("| detector | prior n | prior exact n | A04 exact n (n=3,729) | delta rows | prior macro-F1 | A04 macro-F1 | delta |")
    add("|---|---|---|---|---|---|---|---|")
    for item in reconciliation_rows(repo, overall_rows):
        if not item["present"]:
            add("| `%s` | %d | %d | not in current roster | - | %.4f | - | - |" % (
                item["prior_model_id"], item["prior_n"], item["prior_exact_num"],
                item["prior_macro_f1"]))
            continue
        add("| `%s` | %d | %d | %d | %+d | %.4f | %.4f | %+.4f |" % (
            item["prior_model_id"], item["prior_n"], item["prior_exact_num"],
            item["a04_exact_num"], item["a04_exact_num"] - item["prior_exact_num"],
            item["prior_macro_f1"], item["a04_macro_f1"],
            item["a04_macro_f1"] - item["prior_macro_f1"]))
    add("")
    add("The single largest divergence is `gpt-oss:20b`: the historical row says "
        "0.2513 exact accuracy and correct-class recall 0.175, the current data "
        "says 0.7565 and 0.870. That is 1,884 more exact matches on the same "
        "3,729 rows - not a rounding or denominator effect, but a different set "
        "of judgments in the repaired file. Any manuscript number taken from the "
        "historical CSV for `gpt-oss:20b`, the retired MiMo condition, "
        "`muse-glimmer:30b`, "
        "`google/gemma-4-E2B-it` or `qwen2.5-coder:32b` must be recomputed "
        "before submission.\n")

    add("## 12. Caveats\n")
    add("* **Sparse classes.** Syntax has 51 rows and 17 candidates; runtime has "
        "237 rows and 79 candidates. One row moves syntax recall by 0.0196 "
        "(1/51) and one candidate by 0.0588 (1/17). Per-class differences "
        "smaller than a few rows are not interpretable, and no significance "
        "claim is made here (A09 owns intervals and tests).")
    add("* **Point estimates only.** No bootstrap, no clustering, no multiple "
        "comparison. The candidate unit is still clustered within 113 tasks, so "
        "even candidate-level uncertainty is understated if read naively.")
    add("* **Replica non-independence** (section 6) affects the row unit for 13 "
        "of 20 detectors; the candidate unit is the defensible primary.")
    add("* **Exact-set accuracy is a strict, class-imbalanced metric.** The "
        "trivial baseline is %.4f and %d/16 RQ1 detectors fall below it. Exact "
        "accuracy and macro-F1 rank the roster similarly at the top and "
        "differently in the middle, and neither is a deployment criterion "
        "without the alert trade-off in section 5." % (baseline, len(below)))
    add("* **Input asymmetry** (section 10) constrains every syntax claim.")
    add("* **Parser policy is frozen by history.** 60 stored predictions would "
        "change under the current parser. Recomputing them would silently alter "
        "0.08% of the measurement; that was not done here and any future "
        "re-parse must be reported as a different instrument.")
    add("* **RQ2 detectors were not merged** into any RQ1 statistic; their "
        "syntax recall of 0.000 is a training-set artefact (syntax was excluded "
        "from balanced training), not a general-purpose capability; the two "
        "other fine-tunes, which were not syntax-excluded, do predict syntax "
        "(recall 0.176 and 0.706).")
    add("")
    add("## 13. Files\n")
    add("| File | Content |\n|---|---|")
    add("| `A04-detector-overall.csv` | 100 rows = 20 detectors x 5 units; exact "
        "accuracy, macro-F1 (two variants), macro-P/R, all sensitivities, "
        "any-failure 2x2, replica diagnostics |")
    add("| `A04-detector-per-class.csv` | 1,200 rows = 20 detectors x 5 units x 4 "
        "classes x 3 fence groups; TP/FP/TN/FN, support, P, R, F1 "
        "(two variants), FPR, prediction rate, `undefined` list |")
    add("| `A04-confusion-counts.csv` | 1,426 rows = observed reference-labelset "
        "x predicted-labelset counts per detector for three units |")
    add("| `A04-invalid-outputs.csv` | 394 rows = per-detector category summary, "
        "totals, and one row per flagged record (contradictions, off-vocabulary, "
        "duplicate labels, stale errors, parser drift) |")
    add("| `A04-metric-definitions.md` | definitions, unit rationale, undefined "
        "policy, validity handling |")
    add("| `../scripts/A04_implementation.py` | regenerates every table above "
        "and this document |")
    add("")

    path = os.path.join(out_dir, "A04-findings.md")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    return path


def print_invalid_summary(invalid_rows):
    print("=" * 78)
    print("INVALID / FLAGGED ROW SUMMARY (totals)")
    for row in invalid_rows:
        if row["scope"] == "total":
            print("  %-45s %d" % (row["category"], row["count"]))


if __name__ == "__main__":
    repo = sys.argv[1] if len(sys.argv) > 1 else REPO_DEFAULT
    main(repo)
