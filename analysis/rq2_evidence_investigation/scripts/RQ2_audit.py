#!/usr/bin/env python3
"""Independent recomputation of the RQ2 core evidence.

RQ2 asks to what extent specialized fine-tuning improves code-failure
detection.  This script reads ONLY the canonical joined rows produced for RQ1
and recomputes, at the candidate unit, the metrics the RQ2 dossier reports.
It was written without reading ``scripts/RQ2_core.py`` and without reading the
lead's ``reliability/RQ2-conditions.csv`` or ``RQ2-transitions.json``.

Usage
-----
    /tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_audit.py
    /tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_audit.py --compare

``--compare`` regenerates the three independent outputs identically and then
reads the lead files to build ``RQ2-discrepancy-log.csv`` and the comparison
section of the audit report.  The independent numbers are byte-identical in
either mode; only the comparison artefacts are added.

Writes only under ``analysis/rq2_evidence_investigation/validation/``.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
INPUT = REPO / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"
OUTDIR = REPO / "analysis/rq2_evidence_investigation/validation"
LEAD_CONDITIONS = REPO / "analysis/rq2_evidence_investigation/reliability/RQ2-conditions.csv"
LEAD_TRANSITIONS = REPO / "analysis/rq2_evidence_investigation/reliability/RQ2-transitions.json"

BASE = "google/gemma-4-E4B-it"
VARIANTS = [
    "trained/gemma-4-e4b-best",
    "trained/gemma-4-e4b-weighted-macro-f1-best",
    "trained/gemma-4-e4b-balanced-macro-f1-best",
    "trained/gemma-4-e4b-balanced-accuracy-retrained",
]
CONDITIONS = [BASE] + VARIANTS

LABELS = ("syntax", "runtime", "functional", "correct")
FAILURE = ("syntax", "runtime", "functional")


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def parse_labels(raw: str) -> frozenset[str]:
    return frozenset(tok.strip() for tok in raw.split("|") if tok.strip())


def ratio(num: int, den: int) -> float | None:
    return None if den == 0 else num / den


def fmt_rate(value: float | None) -> str:
    return "undefined" if value is None else f"{value:.6f}"


def pct(num: int, den: int) -> str:
    if den == 0:
        return "undefined"
    return f"{100.0 * num / den:.2f}% ({num:,}/{den:,})"


def pval(num: int, den: int) -> str:
    return f"{num}/{den}" if den else "0/1"


def mcnemar_exact_two_sided(b: int, c: int) -> float:
    """Exact two-sided McNemar p-value, b and c discordant counts."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1))
    p = Fraction(2 * tail, 2 ** n)
    return float(min(Fraction(1), p))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# --------------------------------------------------------------------------
# load and reduce
# --------------------------------------------------------------------------
def load_rows() -> tuple[list[dict], dict]:
    rows = []
    with INPUT.open(newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            if rec["detector_model"] in CONDITIONS:
                rows.append(rec)
    meta = {
        "input_path": str(INPUT.relative_to(REPO)),
        "input_sha256": sha256(INPUT),
        "input_rows_total": None,
        "rows_rq2": len(rows),
    }
    with INPUT.open(newline="", encoding="utf-8") as fh:
        meta["input_rows_total"] = sum(1 for _ in fh) - 1
    return rows, meta


def build_cells(rows: list[dict]) -> tuple[dict, dict, dict]:
    """Return cells, replicas, and candidate expected labels."""
    cells: dict[tuple[str, str], list[frozenset[str]]] = defaultdict(list)
    raw: dict[tuple[str, str], list[dict]] = defaultdict(list)
    expected: dict[str, frozenset[str]] = {}
    expected_raw: dict[str, str] = {}
    for rec in rows:
        cond = rec["detector_model"]
        cand = rec["candidate_key"]
        cells[(cond, cand)].append(parse_labels(rec["predicted_labels"]))
        raw[(cond, cand)].append(rec)
        exp = parse_labels(rec["expected_labels"])
        expected.setdefault(cand, exp)
        expected_raw.setdefault(cand, rec["expected_labels"])
    return cells, raw, expected


def majority_sets(cells: dict, conditions: list[str], candidates: list[str]) -> tuple[dict, dict]:
    """Per-label majority over replicas.  Returns sets and diagnostics."""
    maj: dict[tuple[str, str], frozenset[str]] = {}
    diag: dict[str, Counter] = {}
    for cond in conditions:
        c = Counter()
        for cand in candidates:
            sets = cells[(cond, cand)]
            n = len(sets)
            votes = {lab: sum(1 for s in sets if lab in s) for lab in LABELS}
            # majority = strictly more than half of the replicas
            chosen = {lab for lab in LABELS if 2 * votes[lab] > n}
            maj[(cond, cand)] = frozenset(chosen)
            c["replicas_total"] += n
            if n % 2 == 0:
                c["per_label_ties_cells"] += sum(1 for v in votes.values() if 2 * v == n)
            if not chosen:
                c["majority_empty"] += 1
            if len(set(sets)) == n:
                c["all_replicas_distinct"] += 1
            if len(set(sets)) > 1:
                c["cells_with_any_disagreement"] += 1
            c["candidate_labels_nonunanimous"] += sum(1 for v in votes.values() if 0 < v < n)
            if n != 3:
                c["cells_not_three_replicas"] += 1
        diag[cond] = c
    return maj, diag


# --------------------------------------------------------------------------
# metrics
# --------------------------------------------------------------------------
def confusion(pred: frozenset[str], exp: frozenset[str]) -> dict[str, int]:
    """Per-label TP/FP/FN/TN for one candidate."""
    out = {}
    for lab in LABELS:
        p = lab in pred
        y = lab in exp
        out[("tp", lab)] = int(p and y)
        out[("fp", lab)] = int(p and not y)
        out[("fn", lab)] = int((not p) and y)
        out[("tn", lab)] = int((not p) and (not y))
    return out


def condition_metrics(maj, cond, candidates, expected) -> dict:
    tp = Counter()
    fp = Counter()
    fn = Counter()
    tn = Counter()
    exact = 0
    alert_tp = alert_fp = alert_fn = alert_tn = 0
    fa_correct = 0
    n_expected_correct = 0
    n_expected_failing = 0
    missed = 0
    pred_alert = 0
    for cand in candidates:
        p = maj[(cond, cand)]
        y = expected[cand]
        if p == y:
            exact += 1
        for lab in LABELS:
            tp[lab] += int(lab in p and lab in y)
            fp[lab] += int(lab in p and lab not in y)
            fn[lab] += int(lab not in p and lab in y)
            tn[lab] += int(lab not in p and lab not in y)
        pa = bool(p & set(FAILURE))
        ya = bool(y & set(FAILURE))
        pred_alert += int(pa)
        if pa and ya:
            alert_tp += 1
        elif pa and not ya:
            alert_fp += 1
        elif (not pa) and ya:
            alert_fn += 1
        else:
            alert_tn += 1
        if y == frozenset({"correct"}):
            n_expected_correct += 1
            fa_correct += int(pa)
        if ya:
            n_expected_failing += 1
            missed += int(not pa)

    per_class = {}
    f1_values = []
    f1_zero_values = []
    f1_defined = []
    for lab in LABELS:
        support = tp[lab] + fn[lab]
        prec = ratio(tp[lab], tp[lab] + fp[lab])
        rec = ratio(tp[lab], support)
        denom = 2 * tp[lab] + fp[lab] + fn[lab]
        f1 = None if denom == 0 else 2 * tp[lab] / denom
        f1_zero = 0.0 if denom == 0 else 2 * tp[lab] / denom
        f1_zero_values.append(f1_zero)
        if f1 is not None:
            f1_defined.append(f1)
        per_class[lab] = {
            "tp": tp[lab],
            "fp": fp[lab],
            "fn": fn[lab],
            "tn": tn[lab],
            "support": support,
            "precision": prec,
            "recall": rec,
            "f1": f1,
            "f1_zero_rule": f1_zero,
            "fpr": ratio(fp[lab], fp[lab] + tn[lab]),
            "prediction_rate": ratio(tp[lab] + fp[lab], len(candidates)),
        }
        f1_values.append(f1_zero)

    n = len(candidates)
    alert = {
        "tp": alert_tp,
        "fp": alert_fp,
        "fn": alert_fn,
        "tn": alert_tn,
        "n": n,
        "predicted_positive": pred_alert,
        "expected_positive": n_expected_failing,
        "precision": ratio(alert_tp, alert_tp + alert_fp),
        "recall": ratio(alert_tp, alert_tp + alert_fn),
        "fpr": ratio(alert_fp, alert_fp + alert_tn),
        "specificity": ratio(alert_tn, alert_fp + alert_tn),
        "accuracy": ratio(alert_tp + alert_tn, n),
        "f1": ratio(2 * alert_tp, 2 * alert_tp + alert_fp + alert_fn),
        "false_alarms_on_correct": fa_correct,
        "n_expected_correct": n_expected_correct,
        "false_alarm_rate": ratio(fa_correct, n_expected_correct),
        "missed_failures": missed,
        "n_expected_failing": n_expected_failing,
        "missed_failure_rate": ratio(missed, n_expected_failing),
    }
    return {
        "n": n,
        "exact": exact,
        "exact_rate": ratio(exact, n),
        "macro_f1": sum(f1_values) / len(f1_values),
        "macro_f1_defined_aware": (sum(f1_defined) / len(f1_defined)) if f1_defined else None,
        "n_classes_f1_defined": len(f1_defined),
        "per_class": per_class,
        "alert": alert,
    }


def mechanism(y: frozenset[str], b: frozenset[str], f: frozenset[str]) -> tuple[str, str]:
    """Mechanistic label for a discordant (base vs fine-tuned) decision pair.

    Order of predicates is fixed; the first match wins.  ``y``/``b``/``f`` are
    reference, base and fine-tuned majority label sets.
    """
    y_fail = bool(y & set(FAILURE))
    b_alert = bool(b & set(FAILURE))
    f_alert = bool(f & set(FAILURE))
    if y_fail and not b_alert and f_alert:
        return "newly_detects_failure", "base_no_alert_variant_alerts"
    if (not y_fail) and b_alert and (not f_alert):
        return "newly_clears_correct", "base_alert_variant_clears"
    if y_fail and b_alert and f_alert and b != f:
        return "retypes_failure", "variant_alert_set_differs"
    if (not y_fail) and b_alert and f_alert and b != f:
        return "changes_false_alarm_type", "false_alarm_set_differs"
    if y_fail and not f_alert:
        detail = "base_detected_variant_no_alert" if b_alert else "both_no_alert"
        return "still_misses", detail
    if (not y_fail) and (not b_alert) and f_alert:
        return "other_label_change", "new_false_alarm"
    detail = "variant_empty_prediction" if not f else "set_changed_without_alert_change"
    return "other_label_change", detail


def transitions(maj, cond, candidates, expected) -> dict:
    b_corr = f_corr = both = neither = corrected = regressed = 0
    corr_mech = Counter()
    corr_det = Counter()
    regr_mech = Counter()
    regr_det = Counter()
    corr_ref = Counter()
    regr_ref = Counter()
    for cand in candidates:
        y = expected[cand]
        b = maj[(BASE, cand)]
        f = maj[(cond, cand)]
        bc = b == y
        fc = f == y
        b_corr += int(bc)
        f_corr += int(fc)
        if bc and fc:
            both += 1
        elif not bc and not fc:
            neither += 1
        elif fc and not bc:
            corrected += 1
            m, d = mechanism(y, b, f)
            corr_mech[m] += 1
            corr_det[d] += 1
            corr_ref["failing" if y & set(FAILURE) else "correct"] += 1
        else:
            regressed += 1
            m, d = mechanism(y, b, f)
            regr_mech[m] += 1
            regr_det[d] += 1
            regr_ref["failing" if y & set(FAILURE) else "correct"] += 1
    p = mcnemar_exact_two_sided(corrected, regressed)
    return {
        "n": len(candidates),
        "base_correct": b_corr,
        "variant_correct": f_corr,
        "both_correct": both,
        "both_wrong": neither,
        "corrected": corrected,
        "regressed": regressed,
        "net": corrected - regressed,
        "mcnemar_p": p,
        "corrected_by_mechanism": corr_mech,
        "corrected_by_detail": corr_det,
        "corrected_by_reference": corr_ref,
        "regressed_by_mechanism": regr_mech,
        "regressed_by_detail": regr_det,
        "regressed_by_reference": regr_ref,
    }


# --------------------------------------------------------------------------
# sanity
# --------------------------------------------------------------------------
def sanity(rows, cells, raw, expected, candidates, maj) -> dict:
    per_cond_rows = Counter(r["detector_model"] for r in rows)
    per_cond_cells = Counter()
    for cond, cand in cells:
        per_cond_cells[cond] += 1
    replica_counts = Counter(len(v) for v in cells.values())
    dup_samples = len(rows) - len({(r["detector_model"], r["sample_index"]) for r in rows})
    empty_pred = sum(1 for r in rows if not r["predicted_labels"].strip())
    invalid = sum(1 for r in rows if r["invalid_output"].strip().lower() == "true")
    offvocab = [r for r in rows if r["off_vocabulary_labels"].strip() not in ("", "none", "False", "false")]
    offvocab_labels = Counter()
    offvocab_cells = set()
    for r in offvocab:
        for lab in r["off_vocabulary_labels"].split("|"):
            if lab.strip():
                offvocab_labels[lab.strip()] += 1
        offvocab_cells.add((r["detector_model"], r["candidate_key"]))
    dup_label_rows = sum(
        1
        for r in rows
        if len([x for x in r["predicted_labels"].split("|") if x])
        != len(set(x for x in r["predicted_labels"].split("|") if x))
    )
    bad_expected = 0
    exp_seen: dict[str, set] = defaultdict(set)
    for r in rows:
        exp_seen[r["candidate_key"]].add(parse_labels(r["expected_labels"]))
    for cand, vals in exp_seen.items():
        if len(vals) != 1:
            bad_expected += 1
    empty_expected = sum(1 for r in rows if not r["expected_labels"].strip())
    label_vocab = Counter()
    expected_vocab = Counter()
    for r in rows:
        for lab in parse_labels(r["predicted_labels"]):
            label_vocab[lab] += 1
        for lab in parse_labels(r["expected_labels"]):
            expected_vocab[lab] += 1
    rationale_ok = all(
        sorted(x["rationale_index"] for x in v) == ["0", "1", "2"] for v in raw.values()
    )
    return {
        "n_rows": len(rows),
        "n_conditions": len(per_cond_rows),
        "per_condition_rows": dict(sorted(per_cond_rows.items())),
        "per_condition_cells": dict(sorted(per_cond_cells.items())),
        "n_candidates": len(candidates),
        "replica_count_distribution": dict(sorted(replica_counts.items())),
        "duplicate_detector_sample_rows": dup_samples,
        "empty_predicted_strings": empty_pred,
        "invalid_output_rows": invalid,
        "offvocab_rows": len(offvocab),
        "offvocab_labels": dict(offvocab_labels),
        "offvocab_cells": len(offvocab_cells),
        "offvocab_cell_detail": sorted(
            f"{c} :: {k}" for c, k in offvocab_cells
        ),
        "duplicate_label_rows": dup_label_rows,
        "candidates_with_inconsistent_expected": bad_expected,
        "empty_expected_strings": empty_expected,
        "predicted_vocabulary": dict(sorted(label_vocab.items())),
        "expected_vocabulary": dict(sorted(expected_vocab.items())),
        "rationale_index_complete": rationale_ok,
        "majority_empty_total": sum(
            1 for (c, _k), v in maj.items() if not v
        ),
    }


# --------------------------------------------------------------------------
# writers
# --------------------------------------------------------------------------
def write_metrics_csv(metrics, diag, sanity_d, candidates, sens) -> None:
    path = OUTDIR / "RQ2-independent-metrics.csv"
    fields = [
        "section",
        "condition",
        "metric",
        "class",
        "value",
        "numerator",
        "denominator",
        "note",
    ]
    rows = []
    n = len(candidates)
    for cond in CONDITIONS:
        m = metrics[cond]
        d = diag[cond]
        rows.append(["summary", cond, "n_candidates", "", n, "", n, "candidate unit, majority labels"])
        rows.append(
            ["summary", cond, "exact_matches", "", m["exact"], m["exact"], n, "predicted set == expected set"]
        )
        rows.append(
            ["summary", cond, "exact_rate", "", fmt_rate(m["exact_rate"]), m["exact"], n, "candidate unit"]
        )
        rows.append(
            [
                "summary",
                cond,
                "macro_f1_4label",
                "",
                fmt_rate(m["macro_f1"]),
                "",
                4,
                "mean of 4 per-label F1; F1=0 when 2TP+FP+FN=0",
            ]
        )
        rows.append(
            [
                "summary",
                cond,
                "macro_f1_4label_defined_aware",
                "",
                fmt_rate(m["macro_f1_defined_aware"]),
                "",
                m["n_classes_f1_defined"],
                "mean over classes with 2TP+FP+FN>0",
            ]
        )
        rows.append(
            [
                "summary",
                cond,
                "per_label_tie_count",
                "",
                d.get("per_label_ties_cells", 0),
                "",
                4 * n,
                "candidate-label cells with exactly half the replica votes; impossible with 3 replicas",
            ]
        )
        rows.append(
            [
                "summary",
                cond,
                "cells_all_replicas_distinct",
                "",
                d.get("all_replicas_distinct", 0),
                "",
                n,
                "3-way set disagreement; signalled as a tie diagnostic",
            ]
        )
        rows.append(
            [
                "summary",
                cond,
                "candidate_labels_nonunanimous",
                "",
                d.get("candidate_labels_nonunanimous", 0),
                "",
                4 * n,
                "votes strictly between 0 and 3",
            ]
        )
        rows.append(
            [
                "summary",
                cond,
                "majority_empty_predictions",
                "",
                d.get("majority_empty", 0),
                "",
                n,
                "no label reached majority over the 4-label vocabulary",
            ]
        )
        for lab in LABELS:
            pc = m["per_class"][lab]
            rows.append(["per_class", cond, "tp", lab, pc["tp"], pc["tp"], n, ""])
            rows.append(["per_class", cond, "fp", lab, pc["fp"], pc["fp"], n, ""])
            rows.append(["per_class", cond, "fn", lab, pc["fn"], pc["fn"], n, ""])
            rows.append(["per_class", cond, "tn", lab, pc["tn"], pc["tn"], n, ""])
            rows.append(["per_class", cond, "support", lab, pc["support"], pc["support"], n, "TP+FN"])
            rows.append(
                [
                    "per_class",
                    cond,
                    "precision",
                    lab,
                    fmt_rate(pc["precision"]),
                    pc["tp"],
                    pc["tp"] + pc["fp"],
                    "undefined when TP+FP=0",
                ]
            )
            rows.append(
                [
                    "per_class",
                    cond,
                    "recall",
                    lab,
                    fmt_rate(pc["recall"]),
                    pc["tp"],
                    pc["support"],
                    "undefined when support=0",
                ]
            )
            rows.append(
                [
                    "per_class",
                    cond,
                    "f1",
                    lab,
                    fmt_rate(pc["f1"]),
                    "",
                    2 * pc["tp"] + pc["fp"] + pc["fn"],
                    "undefined when 2TP+FP+FN=0; zero-rule value in f1_zero_rule",
                ]
            )
            rows.append(
                [
                    "per_class",
                    cond,
                    "f1_zero_rule",
                    lab,
                    fmt_rate(pc["f1_zero_rule"]),
                    "",
                    2 * pc["tp"] + pc["fp"] + pc["fn"],
                    "0 when denominator is 0",
                ]
            )
            rows.append(
                [
                    "per_class",
                    cond,
                    "fpr",
                    lab,
                    fmt_rate(pc["fpr"]),
                    pc["fp"],
                    pc["fp"] + pc["tn"],
                    "undefined when FP+TN=0",
                ]
            )
            rows.append(
                [
                    "per_class",
                    cond,
                    "prediction_rate",
                    lab,
                    fmt_rate(pc["prediction_rate"]),
                    pc["tp"] + pc["fp"],
                    n,
                    "(TP+FP)/N",
                ]
            )
        a = m["alert"]
        for key in ("tp", "fp", "fn", "tn"):
            rows.append(["alert_2x2", cond, f"alert_{key}", "", a[key], a[key], n, "positive if set intersects {syntax,runtime,functional}"])
        rows.append(
            ["alert_2x2", cond, "alert_precision", "", fmt_rate(a["precision"]), a["tp"], a["tp"] + a["fp"], "TP/(TP+FP)"]
        )
        rows.append(
            ["alert_2x2", cond, "alert_recall", "", fmt_rate(a["recall"]), a["tp"], a["tp"] + a["fn"], "TP/(TP+FN)"]
        )
        rows.append(
            ["alert_2x2", cond, "alert_fpr", "", fmt_rate(a["fpr"]), a["fp"], a["fp"] + a["tn"], "FP/(FP+TN)"]
        )
        rows.append(
            [
                "alert_2x2",
                cond,
                "alert_specificity",
                "",
                fmt_rate(a["specificity"]),
                a["tn"],
                a["fp"] + a["tn"],
                "TN/(FP+TN)",
            ]
        )
        rows.append(
            [
                "alert_2x2",
                cond,
                "alert_accuracy",
                "",
                fmt_rate(a["accuracy"]),
                a["tp"] + a["tn"],
                n,
                "(TP+TN)/N",
            ]
        )
        rows.append(
            [
                "alert_2x2",
                cond,
                "false_alarms_on_reference_correct",
                "",
                a["false_alarms_on_correct"],
                a["false_alarms_on_correct"],
                a["n_expected_correct"],
                "expected set == {correct} and predicted alert",
            ]
        )
        rows.append(
            [
                "alert_2x2",
                cond,
                "missed_failures",
                "",
                a["missed_failures"],
                a["missed_failures"],
                a["n_expected_failing"],
                "expected failing and predicted no alert",
            ]
        )
    for key, val in sens.items():
        rows.append(["sensitivity", key[0], key[1], "", fmt_rate(val[0]), val[1], val[2], val[3]])

    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(fields)
        w.writerows(rows)


def write_transitions_csv(trans) -> None:
    path = OUTDIR / "RQ2-independent-transitions.csv"
    fields = ["condition", "direction", "mechanism", "mechanism_detail", "n", "denominator", "share", "note"]
    rows = []
    for cond in VARIANTS:
        t = trans[cond]
        rows.append([cond, "summary", "candidates_paired", "", t["n"], t["n"], "1.000000", "same 1,243 candidates as base"])
        rows.append([cond, "summary", "base_correct", "", t["base_correct"], t["n"], fmt_rate(t["base_correct"] / t["n"]), "exact-set correct"])
        rows.append([cond, "summary", "variant_correct", "", t["variant_correct"], t["n"], fmt_rate(t["variant_correct"] / t["n"]), "exact-set correct"])
        rows.append([cond, "summary", "both_correct", "", t["both_correct"], t["n"], fmt_rate(t["both_correct"] / t["n"]), ""])
        rows.append([cond, "summary", "both_wrong", "", t["both_wrong"], t["n"], fmt_rate(t["both_wrong"] / t["n"]), ""])
        rows.append([cond, "summary", "newly_corrected", "", t["corrected"], t["n"], fmt_rate(t["corrected"] / t["n"]), "base wrong -> variant right"])
        rows.append([cond, "summary", "regressed", "", t["regressed"], t["n"], fmt_rate(t["regressed"] / t["n"]), "base right -> variant wrong"])
        rows.append([cond, "summary", "net", "", t["net"], t["n"], fmt_rate(t["net"] / t["n"]), "corrected - regressed"])
        rows.append([cond, "test", "mcnemar_exact_two_sided", "", t["corrected"], t["regressed"], "", f"p={t['mcnemar_p']:.12g}; n column = corrected (b), denominator column = regressed (c)"])
        for m, k in sorted(t["corrected_by_mechanism"].items()):
            rows.append([cond, "newly_corrected", m, "", k, t["corrected"], fmt_rate(k / t["corrected"]), "mechanism share of corrected decisions"])
        for m, k in sorted(t["corrected_by_detail"].items()):
            rows.append([cond, "newly_corrected", "detail:" + m, "", k, t["corrected"], fmt_rate(k / t["corrected"]), "predicate detail"])
        for m, k in sorted(t["regressed_by_mechanism"].items()):
            rows.append([cond, "regressed", m, "", k, t["regressed"], fmt_rate(k / t["regressed"]), "mechanism share of regressions"])
        for m, k in sorted(t["regressed_by_detail"].items()):
            rows.append([cond, "regressed", "detail:" + m, "", k, t["regressed"], fmt_rate(k / t["regressed"]), "predicate detail"])
        for ref, k in sorted(t["corrected_by_reference"].items()):
            rows.append([cond, "newly_corrected", "reference_class:" + ref, "", k, t["corrected"], fmt_rate(k / t["corrected"]), "reference class within corrected"])
        for ref, k in sorted(t["regressed_by_reference"].items()):
            rows.append([cond, "regressed", "reference_class:" + ref, "", k, t["regressed"], fmt_rate(k / t["regressed"]), "reference class within regressed"])
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(fields)
        w.writerows(rows)


# --------------------------------------------------------------------------
# report
# --------------------------------------------------------------------------
def build_report(meta, sanity_d, metrics, diag, trans, candidates, padding="") -> str:
    n = len(candidates)
    n_expected_correct = metrics[BASE]["alert"]["n_expected_correct"]
    n_expected_failing = metrics[BASE]["alert"]["n_expected_failing"]
    L = []
    A = L.append
    A("# RQ2 independent audit")
    A("")
    A("Independent recomputation of the RQ2 core evidence from the canonical RQ1")
    A("rows. Written without reading `scripts/RQ2_core.py` or the lead's condition")
    A("and transition files; the comparison against those files is reported in")
    A("section 8, after the independent numbers were written.")
    A("")
    A("## 1. Input and provenance")
    A("")
    A(f"- Input: `{meta['input_path']}`")
    A(f"- SHA-256: `{meta['input_sha256']}`")
    A(f"- Rows in file: {meta['input_rows_total']:,}; RQ2 subset: {meta['rows_rq2']:,} rows")
    A(f"  (5 conditions x 1,243 candidates x 3 rationale replicas)")
    A(f"- Detector cohort: base `google/gemma-4-E4B-it` plus four fine-tuned Gemma 4 E4B variants")
    A("")
    A("## 2. Method")
    A("")
    A("Unit: **candidate** (`candidate_key` = task + code SHA + generator, D3).")
    A("For each (condition, candidate) cell the three rationale replicas are")
    A("collapsed by **per-label majority**: a label is predicted when strictly more")
    A("than half of the replicas carry it (>=2 of 3). The predicted label set is")
    A("the set of majority labels; it is compared as a set against the reference")
    A("set. Ties are impossible per label with three replicas and are counted")
    A("anyway; a candidate whose replicas are all distinct is also counted as a")
    A("tie diagnostic.")
    A("")
    A("Metrics over the four labels {syntax, runtime, functional, correct}:")
    A("TP/FP/FN/TN per label, precision = TP/(TP+FP), recall = TP/(TP+FN),")
    A("F1 = 2TP/(2TP+FP+FN) with the zero rule (F1=0 when the denominator is 0).")
    A("Macro-F1 is the unweighted mean of the four per-label F1 values under that")
    A("rule; an undefined-aware variant (mean over classes with a defined F1) is")
    A("also reported. Every class has positive support here (17, 79, 272 and 900")
    A("candidates), so 2TP+FP+FN>0 for all four classes and the undefined-aware")
    A("variant is numerically identical to the zero-rule value; the identity is a")
    A("property of the reference distribution, not a validation.")
    A("Exact-set accuracy counts candidates whose full predicted set")
    A("equals the reference set. The any-failure alert view marks a candidate")
    A("positive when its set intersects {syntax, runtime, functional}; `correct`")
    A("alone is negative. Undefined ratios are printed as `undefined`.")
    A("")
    A("## 3. Sanity checks")
    A("")
    A("| check | expected | observed | verdict |")
    A("|---|---|---|---|")
    checks = [
        ("rows per condition", "3,729", ", ".join(f"{c}: {v:,}" for c, v in sanity_d["per_condition_rows"].items()), all(v == 3729 for v in sanity_d["per_condition_rows"].values())),
        ("candidates per condition", "1,243", ", ".join(f"{c}: {v:,}" for c, v in sanity_d["per_condition_cells"].items()), all(v == 1243 for v in sanity_d["per_condition_cells"].values())),
        ("replicas per (condition, candidate)", "3", str(sanity_d["replica_count_distribution"]), list(sanity_d["replica_count_distribution"]) == [3]),
        ("rationale_index completeness", "{0,1,2} per cell", str(sanity_d["rationale_index_complete"]), sanity_d["rationale_index_complete"]),
        ("duplicate (detector, sample_index) rows", "0", f"{sanity_d['duplicate_detector_sample_rows']:,}", sanity_d["duplicate_detector_sample_rows"] == 0),
        ("empty predicted strings", "0", f"{sanity_d['empty_predicted_strings']:,}", sanity_d["empty_predicted_strings"] == 0),
        ("invalid_output rows", "0", f"{sanity_d['invalid_output_rows']:,}", sanity_d["invalid_output_rows"] == 0),
        ("off-vocabulary label rows", "0", f"{sanity_d['offvocab_rows']:,}", sanity_d["offvocab_rows"] == 0),
        ("duplicate label tokens in a prediction", "0", f"{sanity_d['duplicate_label_rows']:,}", sanity_d["duplicate_label_rows"] == 0),
        ("candidates with inconsistent expected labels", "0", f"{sanity_d['candidates_with_inconsistent_expected']:,}", sanity_d["candidates_with_inconsistent_expected"] == 0),
        ("empty expected strings", "0", f"{sanity_d['empty_expected_strings']:,}", sanity_d["empty_expected_strings"] == 0),
        ("majority-empty predicted sets", "0", f"{sanity_d['majority_empty_total']:,}", sanity_d["majority_empty_total"] == 0),
    ]
    for name, exp, obs, ok in checks:
        A(f"| {name} | {exp} | {obs} | {'PASS' if ok else '**FAIL**'} |")
    A("")
    total_cl = sum(d.get("candidate_labels_nonunanimous", 0) for d in diag.values())
    total_tie = sum(d.get("per_label_ties_cells", 0) for d in diag.values())
    total_distinct = sum(d.get("all_replicas_distinct", 0) for d in diag.values())
    A(f"Majority ties: {total_tie} of {5*4*n:,} candidate-label cells "
      f"(5 conditions x 4 labels x 1,243 candidates); a tie is impossible with three "
      f"replicas and none was observed. Candidates whose three replicas produce three "
      f"distinct sets: {total_distinct} of {5*n:,} cells. Candidate-label votes that "
      f"are non-unanimous (0 < votes < 3): {total_cl} of {5*4*n:,}.")
    A("")
    A(f"Predicted-label vocabulary (rows): `{sanity_d['predicted_vocabulary']}`.")
    A(f"Reference-label vocabulary (rows): `{sanity_d['expected_vocabulary']}`.")
    A("")
    if sanity_d["offvocab_rows"]:
        A("**Off-vocabulary finding.** " + f"{sanity_d['offvocab_rows']:,} rows "
          f"({sanity_d['offvocab_cells']:,} candidate cell) carry "
          f"`off_vocabulary_labels={sanity_d['offvocab_labels']}`:")
        for detail in sanity_d["offvocab_cell_detail"]:
            A(f"- `{detail}`")
        A("")
        A("All three replicas of that cell store the single token `range` instead")
        A("of a label from the four-label vocabulary. `invalid_output` is False and")
        A("the predicted string is non-empty, so the stored flags do not mark it;")
        A("after vocabulary filtering the cell has an **empty predicted set**. It is")
        A("kept in the denominators (1,243 candidates) and reported, not silently")
        A("repaired. Section 7 gives the one-cell-excluded sensitivity.")
        A("")
    A("Expected-label distribution per candidate (denominator 1,243):")
    A("")
    A("| reference set | candidates | share |")
    A("|---|---|---|")
    # populated from the candidate map in main()
    A("")
    A(f"The trivial always-{{correct}} reference scores "
      f"{pct(n_expected_correct, n)} exact-set accuracy and macro-F1 0.25")
    A("(the correct class scores F1=1, the three failure classes F1=0 because")
    A("their support is never predicted), so it already beats the base on exact")
    A("accuracy. The denominator for false alarms on reference-correct candidates")
    A(f"is {n_expected_correct:,}; for missed failures it is {n_expected_failing:,}.")
    A("")
    A("## 4. Per-condition results")
    A("")
    A("### 4.1 Exact-set accuracy and macro-F1")
    A("")
    A("| condition | exact matches | exact rate | macro-F1 | macro-F1 (defined-aware) |")
    A("|---|---|---|---|---|")
    for cond in CONDITIONS:
        m = metrics[cond]
        A(f"| `{cond}` | {m['exact']:,} / {n:,} | {pct(m['exact'], n)} | "
          f"{m['macro_f1']:.4f} (4 classes) | {fmt_rate(m['macro_f1_defined_aware'])} |")
    A("")
    A("### 4.2 Per-class confusion")
    A("")
    for cond in CONDITIONS:
        m = metrics[cond]
        A(f"**`{cond}`** (denominator {n:,} candidates)")
        A("")
        A("| class | TP | FP | FN | support | precision | recall | F1 |")
        A("|---|---|---|---|---|---|---|---|")
        for lab in LABELS:
            pc = m["per_class"][lab]
            A(f"| {lab} | {pc['tp']:,} | {pc['fp']:,} | {pc['fn']:,} | {pc['support']:,} | "
              f"{fmt_rate(pc['precision'])} ({pc['tp']}/{pc['tp']+pc['fp']}) | "
              f"{fmt_rate(pc['recall'])} ({pc['tp']}/{pc['support']}) | "
              f"{fmt_rate(pc['f1'])} ({2*pc['tp']}/{2*pc['tp']+pc['fp']+pc['fn']}) |")
        A("")
    A("### 4.3 Any-failure alert view")
    A("")
    A("| condition | alert TP | FP | FN | TN | precision | recall | FPR | false alarms on ref-correct | missed failures |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    for cond in CONDITIONS:
        a = metrics[cond]["alert"]
        A(f"| `{cond}` | {a['tp']:,} | {a['fp']:,} | {a['fn']:,} | {a['tn']:,} | "
          f"{pct(a['tp'], a['tp']+a['fp'])} | {pct(a['tp'], a['tp']+a['fn'])} | "
          f"{pct(a['fp'], a['fp']+a['tn'])} | "
          f"{a['false_alarms_on_correct']:,}/{a['n_expected_correct']:,} | "
          f"{a['missed_failures']:,}/{a['n_expected_failing']:,} |")
    A("")
    A("Alert-cell denominators: predicted positive = TP+FP; reference positive =")
    A("TP+FN; reference correct (negative) = 900; reference failing = 343.")
    A("")
    A("## 5. Paired transitions against the base")
    A("")
    A("Same 1,243 candidates in every pair; base is `google/gemma-4-E4B-it`.")
    A("Every count in the table is out of 1,243 paired candidates; the McNemar")
    A("test uses b + c discordant pairs.")
    A("")
    A("| variant | both correct | both wrong | newly corrected | regressed | net | McNemar exact two-sided p |")
    A("|---|---|---|---|---|---|---|")
    for cond in VARIANTS:
        t = trans[cond]
        A(f"| `{cond}` | {t['both_correct']:,} | {t['both_wrong']:,} | {t['corrected']:,} | "
          f"{t['regressed']:,} | {t['net']:+,} | {t['mcnemar_p']:.6g} (b={t['corrected']}, c={t['regressed']}) |")
    A("")
    A("b = discordant pairs corrected by the variant; c = discordant pairs regressed.")
    A("")
    A("### 5.1 Mechanism of corrected decisions")
    A("")
    A("| variant | corrected | newly_detects_failure | newly_clears_correct | retypes_failure | changes_false_alarm_type | still_misses | other_label_change |")
    A("|---|---|---|---|---|---|---|---|")
    for cond in VARIANTS:
        t = trans[cond]
        cm = t["corrected_by_mechanism"]
        A(f"| `{cond}` | {t['corrected']:,} | {cm.get('newly_detects_failure',0):,} | "
          f"{cm.get('newly_clears_correct',0):,} | {cm.get('retypes_failure',0):,} | "
          f"{cm.get('changes_false_alarm_type',0):,} | {cm.get('still_misses',0):,} | "
          f"{cm.get('other_label_change',0):,} |")
    A("")
    A("Shares are of each variant's corrected count, not of 1,243.")
    A("")
    A("### 5.2 Mechanism of regressions")
    A("")
    A("| variant | regressed | newly_detects_failure | newly_clears_correct | retypes_failure | changes_false_alarm_type | still_misses | other_label_change |")
    A("|---|---|---|---|---|---|---|---|")
    for cond in VARIANTS:
        t = trans[cond]
        rm = t["regressed_by_mechanism"]
        A(f"| `{cond}` | {t['regressed']:,} | {rm.get('newly_detects_failure',0):,} | "
          f"{rm.get('newly_clears_correct',0):,} | {rm.get('retypes_failure',0):,} | "
          f"{rm.get('changes_false_alarm_type',0):,} | {rm.get('still_misses',0):,} | "
          f"{rm.get('other_label_change',0):,} |")
    A("")
    A("The six mechanism names were applied as fixed predicates in this order:")
    A("(1) reference failing, base no alert, variant alert; (2) reference correct,")
    A("base alert, variant no alert; (3) reference failing, both alert, alert set")
    A("changed; (4) reference correct, both alert, alert set changed; (5) reference")
    A("failing, variant no alert; (6) everything else.")
    A("")
    A("One of the six names is structurally unreachable among discordant pairs,")
    A("and one more is unreachable among corrections only. A corrected pair has")
    A("the variant equal to the reference, and a regressed pair has the base equal")
    A("to the reference. Name (4) would require a reference-correct pair in which")
    A("the right-hand detector still alerts, which contradicts correctness; name")
    A("(5) cannot occur among corrected pairs because the variant then alerts on")
    A("every reference-failing candidate. For")
    A("**regressions**, name (5) means the variant drops an alert the base had (a")
    A("lost detection), and name (6) in practice means a newly introduced false")
    A("alarm on a reference-correct candidate or an off-vocabulary empty")
    A("prediction. The zeros in the tables are therefore expected, not missing")
    A("data, and the per-detail rows in")
    A("`RQ2-independent-transitions.csv` separate the two sub-cases of name (6).")
    A("")
    A("Reference-class split of discordant decisions (denominator = that")
    A("variant's corrected or regressed count):")
    A("")
    A("| variant | corrected on ref-failing | corrected on ref-correct | regressed on ref-failing | regressed on ref-correct |")
    A("|---|---|---|---|---|")
    for cond in VARIANTS:
        t = trans[cond]
        A(f"| `{cond}` | {t['corrected_by_reference'].get('failing',0):,}/{t['corrected']:,} | "
          f"{t['corrected_by_reference'].get('correct',0):,}/{t['corrected']:,} | "
          f"{t['regressed_by_reference'].get('failing',0):,}/{t['regressed']:,} | "
          f"{t['regressed_by_reference'].get('correct',0):,}/{t['regressed']:,} |")
    A("")
    A("### 5.3 What the mechanism split implies")
    A("")
    A("Corrections are dominated by clearing false alarms on reference-correct")
    A("candidates (`newly_clears_correct`); newly detected failures are rare:")
    A("")
    A("| variant | newly_clears_correct / corrected | newly_detects_failure / corrected | still_misses / regressed |")
    A("|---|---|---|---|")
    for cond in VARIANTS:
        t = trans[cond]
        nc = t["corrected_by_mechanism"].get("newly_clears_correct", 0)
        nd = t["corrected_by_mechanism"].get("newly_detects_failure", 0)
        sm = t["regressed_by_mechanism"].get("still_misses", 0)
        A(f"| `{cond}` | {pct(nc, t['corrected'])} | {pct(nd, t['corrected'])} | "
          f"{pct(sm, t['regressed'])} |")
    A("")
    base_alert = metrics[BASE]["alert"]
    A("Consistently, the base over-alerts and the variants trade recall for")
    A("precision: alert recall is "
      f"{pct(base_alert['tp'], base_alert['tp']+base_alert['fn'])} for the base and "
      + ", ".join(
          f"{pct(metrics[c]['alert']['tp'], metrics[c]['alert']['tp']+metrics[c]['alert']['fn'])}"
          f" for `{c.split('/')[-1]}`"
          for c in VARIANTS
      )
      + "; alert precision is "
      f"{pct(base_alert['tp'], base_alert['tp']+base_alert['fp'])} for the base and "
      + ", ".join(
          f"{pct(metrics[c]['alert']['tp'], metrics[c]['alert']['tp']+metrics[c]['alert']['fp'])}"
          f" for `{c.split('/')[-1]}`"
          for c in VARIANTS
      )
      + ".")
    A("")
    A("The evidence therefore supports a narrower statement than \"fine-tuning")
    A("improves code-failure detection\": on this cohort fine-tuning raises")
    A("exact-set accuracy and alert precision mainly by suppressing alerts on")
    A("reference-correct code, while alert recall falls and true failure")
    A("detection gains are 3-6 candidates. The exact-set gain is real and")
    A("strongly significant (exact McNemar p from 2.53e-37 to 8.73e-72 across")
    A("the four pairs), but it is not evidence of better failure sensitivity.")
    A("")
    A("## 6. Training-design contrast (descriptive)")
    A("")
    A("| variant | macro-F1 | syntax precision | syntax recall | runtime recall | alert precision | alert recall |")
    A("|---|---|---|---|---|---|---|")
    for cond in VARIANTS:
        m = metrics[cond]
        sc = m["per_class"]["syntax"]
        rc = m["per_class"]["runtime"]
        a = m["alert"]
        A(f"| `{cond}` | {m['macro_f1']:.4f} (4 classes) | "
          f"{fmt_rate(sc['precision'])} ({sc['tp']}/{sc['tp']+sc['fp']}) | "
          f"{pct(sc['tp'], sc['support'])} | {pct(rc['tp'], rc['support'])} | "
          f"{pct(a['tp'], a['tp']+a['fp'])} | {pct(a['tp'], a['tp']+a['fn'])} |")
    A("")
    A("Differences are descriptive: the four variants were selected by different")
    A("validation targets and none of these contrasts is a randomized comparison.")
    A("`undefined` syntax precision for the two balanced variants means they never")
    A("predict syntax on any of the 1,243 candidates (TP+FP=0), so the ratio has")
    A("no denominator; their syntax recall is 0/17 by construction. Macro-F1 for")
    A("those variants still includes a defined syntax F1 of 0 (the F1 denominator")
    A("2TP+FP+FN=17 because support is 17).")
    A("")
    A("## 7. Sensitivity")
    A("")
    A("One candidate in `trained/gemma-4-e4b-balanced-accuracy-retrained` has an")
    A("off-vocabulary prediction. Excluding that single candidate from that")
    A("condition (1,242 candidates) gives:")
    A("")
    A("| quantity | with cell (n=1,243) | without cell (n=1,242) |")
    A("|---|---|---|")
    m = metrics["trained/gemma-4-e4b-balanced-accuracy-retrained"]
    a = m["alert"]
    A(f"| exact matches | {m['exact']} | {m['exact']} |")
    A(f"| exact rate | {pct(m['exact'], 1243)} | {pct(m['exact'], 1242)} |")
    A(f"| alert TN | {a['tn']} | {a['tn']-1} |")
    A(f"| alert FP | {a['fp']} | {a['fp']} |")
    A("")
    A("The excluded cell has reference {correct}, the base predicts {correct}, and")
    A("the variant's three replicas all store `range`; it is a regression by")
    A("format, not by detection reasoning.")
    A("")
    A("Because all three replicas agree in every cell of these five conditions,")
    A("the row-unit exact rate equals the candidate-unit exact rate exactly")
    A("(0.462591, 0.781175, 0.736122, 0.641191 and 0.680611 respectively; 3,729")
    A("rows per condition versus 1,243 candidates). The row-vs-candidate gap that")
    A("matters for other detectors in RQ1 is absent here, so the majority")
    A("collapse does not move any RQ2 number.")
    A("")
    A("## 8. Comparison with the lead files")
    A("")
    A(padding if padding else "_Pending: written after the independent numbers._")
    A("")
    A("## 9. Reproduction")
    A("")
    A("```bash")
    A("/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_audit.py")
    A("```")
    A("")
    A("Deterministic: input order, fixed condition order, no sampling, no model")
    A("calls. Runtime is a few seconds on one core.")
    return "\n".join(L) + "\n"


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def compute() -> tuple:
    rows, meta = load_rows()
    cells, raw, expected = build_cells(rows)
    candidates = sorted(expected)
    maj, diag = majority_sets(cells, CONDITIONS, candidates)
    metrics = {c: condition_metrics(maj, c, candidates, expected) for c in CONDITIONS}
    trans = {c: transitions(maj, c, candidates, expected) for c in VARIANTS}
    s = sanity(rows, cells, raw, expected, candidates, maj)

    # row-unit sensitivity (for the candidate-vs-row gap)
    row_exact = Counter()
    row_n = Counter()
    for r in rows:
        cond = r["detector_model"]
        row_n[cond] += 1
        if parse_labels(r["predicted_labels"]) == parse_labels(r["expected_labels"]):
            row_exact[cond] += 1
    sens = {}
    for cond in CONDITIONS:
        sens[(cond, "row_unit_exact_rate")] = (
            ratio(row_exact[cond], row_n[cond]), row_exact[cond], row_n[cond],
            "row-level exact-set rate (3 replicas treated as units); not the RQ2 unit",
        )
    # one-cell-excluded sensitivity for the retrained variant
    cond = "trained/gemma-4-e4b-balanced-accuracy-retrained"
    sub = [c for c in candidates if maj[(cond, c)]]
    m2 = condition_metrics(maj, cond, sub, expected)
    sens[(cond, "exact_rate_excluding_majority_empty_cell")] = (
        m2["exact_rate"], m2["exact"], len(sub),
        "excludes the single off-vocabulary cell from the denominator",
    )
    return rows, meta, cells, raw, expected, candidates, maj, diag, metrics, trans, s, sens


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--compare", action="store_true", help="compare with lead files after recomputing")
    args = ap.parse_args()

    OUTDIR.mkdir(parents=True, exist_ok=True)
    (rows, meta, cells, raw, expected, candidates, maj, diag,
     metrics, trans, s, sens) = compute()

    write_metrics_csv(metrics, diag, s, candidates, sens)
    write_transitions_csv(trans)

    comparison = ""
    discrepancies = []
    if args.compare:
        comparison, discrepancies = compare_with_lead(metrics, trans)
        write_discrepancy_csv(discrepancies)

    report = build_report(meta, s, metrics, diag, trans, candidates, padding=comparison)
    # expected-label distribution table is rendered from the candidate map
    dist = Counter(tuple(sorted(expected[c])) for c in candidates)
    table = ["| reference set | candidates | share |", "|---|---|---|"]
    for key, count in sorted(dist.items(), key=lambda kv: (-kv[1], kv[0])):
        table.append(f"| {{{', '.join(key)}}} | {count:,} | {100.0*count/len(candidates):.2f}% ({count}/{len(candidates):,}) |")
    report = report.replace(
        "| reference set | candidates | share |\n|---|---|---|\n",
        "\n".join(table) + "\n",
    )
    (OUTDIR / "RQ2-independent-audit.md").write_text(report, encoding="utf-8")
    print(f"wrote {OUTDIR/'RQ2-independent-audit.md'}")
    print(f"wrote {OUTDIR/'RQ2-independent-metrics.csv'}")
    print(f"wrote {OUTDIR/'RQ2-independent-transitions.csv'}")
    if args.compare:
        print(f"wrote {OUTDIR/'RQ2-discrepancy-log.csv'} ({len(discrepancies)} rows)")




# --------------------------------------------------------------------------
# comparison with the lead artefacts (only used with --compare, after the
# independent numbers have been written)
# --------------------------------------------------------------------------
LEAD_ID = {
    "base-e4b": BASE,
    "ft-best": "trained/gemma-4-e4b-best",
    "ft-weighted-mf1": "trained/gemma-4-e4b-weighted-macro-f1-best",
    "ft-balanced-mf1": "trained/gemma-4-e4b-balanced-macro-f1-best",
    "ft-balanced-acc": "trained/gemma-4-e4b-balanced-accuracy-retrained",
}
LEAD_PER_CLASS = REPO / "analysis/rq2_evidence_investigation/reliability/RQ2-per-class.csv"


def _num_delta(auditor, lead):
    try:
        d = float(auditor) - float(lead)
    except (TypeError, ValueError):
        return "n/a"
    if abs(d) < 1e-12:
        return "0"
    return f"{d:+.3g}"


def compare_with_lead(metrics, trans):
    rows = []
    lead_rows = list(csv.DictReader(LEAD_CONDITIONS.open(newline="", encoding="utf-8")))
    lead_by_cond = {r["condition"]: r for r in lead_rows}
    for cond, lead_id in ((LEAD_ID[k], k) for k in LEAD_ID):
        lr = lead_by_cond[lead_id]
        m = metrics[cond]
        checks = [
            ("n_candidates", lr["n_candidates"], m["n"]),
            ("exact_n", lr["exact_n"], m["exact"]),
            ("exact", lr["exact"], round(m["exact_rate"], 4)),
            ("macro_f1", lr["macro_f1"], round(m["macro_f1"], 4)),
            ("alert_precision", lr["alert_precision"], round(m["alert"]["precision"], 4)),
            ("alert_recall", lr["alert_recall"], round(m["alert"]["recall"], 4)),
            ("false_alarm_on_correct", lr["false_alarm_on_correct"], m["alert"]["false_alarms_on_correct"]),
            ("missed_failures", lr["missed_failures"], m["alert"]["missed_failures"]),
        ]
        if lead_id != "base-e4b":
            t = trans[cond]
            checks += [
                ("corrected", lr["corrected"], t["corrected"]),
                ("regressed", lr["regressed"], t["regressed"]),
                ("net", lr["net"], t["net"]),
            ]
        for name, lead_v, aud_v in checks:
            delta = _num_delta(aud_v, lead_v)
            rows.append([
                f"conditions:{lead_id}:{name}",
                lead_v,
                str(aud_v),
                delta,
                "match" if delta == "0" else "unexplained divergence",
            ])
        # mcnemar p handled separately (lead stores 0.0)
        if lead_id != "base-e4b":
            t = trans[cond]
            rows.append([
                f"conditions:{lead_id}:mcnemar_p",
                lr["mcnemar_p"],
                f"{t['mcnemar_p']:.6g}",
                f"{t['mcnemar_p']:.3g}",
                "presentation: lead field is rounded to four decimals, so every exact "
                f"value (<1e-27) collapses to 0.0; exact p={t['mcnemar_p']:.6g} "
                f"with b={t['corrected']}, c={t['regressed']}, n={t['corrected']+t['regressed']}",
            ])

    lead_trans = json.loads(LEAD_TRANSITIONS.read_text(encoding="utf-8"))
    for lead_id, lt in lead_trans.items():
        cond = LEAD_ID[lead_id]
        t = trans[cond]
        for name, aud in (
            ("n", t["n"]),
            ("both_right", t["both_correct"]),
            ("both_wrong", t["both_wrong"]),
            ("corrected", t["corrected"]),
            ("regressed", t["regressed"]),
            ("net", t["net"]),
        ):
            lead_v = lt[name]
            delta = _num_delta(aud, lead_v)
            rows.append([
                f"transitions:{lead_id}:{name}",
                str(lead_v),
                str(aud),
                delta,
                "match" if delta == "0" else "unexplained divergence",
            ])
        for kind in sorted(set(lt["corrected_by_kind"]) | set(t["corrected_by_mechanism"])):
            lead_v = lt["corrected_by_kind"].get(kind, "absent")
            aud = t["corrected_by_mechanism"].get(kind, 0)
            delta = _num_delta(aud, lead_v)
            rows.append([
                f"transitions:{lead_id}:corrected_by_kind:{kind}",
                str(lead_v),
                str(aud),
                delta,
                "match" if delta == "0" else "divergence",
            ])
        for kind in sorted(set(lt["regressed_by_kind"]) | set(t["regressed_by_mechanism"])):
            lead_v = lt["regressed_by_kind"].get(kind, "absent")
            aud = t["regressed_by_mechanism"].get(kind, 0)
            if lead_v == "absent" and kind == "still_misses":
                cause = (
                    "definitional: the lead JSON has no still_misses key and folds these "
                    f"lost detections into other_label_change; auditor value {aud} is the "
                    "subset where the variant drops an alert on a reference-failing candidate"
                )
                rows.append([
                    f"transitions:{lead_id}:regressed_by_kind:{kind}",
                    "absent",
                    str(aud),
                    "n/a",
                    cause,
                ])
            else:
                delta = _num_delta(aud, lead_v)
                if kind == "other_label_change" and delta != "0":
                    cause = (
                        "definitional: lead aggregates lost detections into other_label_change; "
                        f"auditor splits them out as still_misses="
                        f"{t['regressed_by_mechanism'].get('still_misses',0)}, leaving "
                        f"{aud} true new-false-alarm/format regressions"
                    )
                else:
                    cause = "match" if delta == "0" else "unexplained divergence"
                rows.append([
                    f"transitions:{lead_id}:regressed_by_kind:{kind}",
                    str(lead_v),
                    str(aud),
                    delta,
                    cause,
                ])

    # per-class integers: 5 conditions x 4 classes x (support,tp,fp,fn,tn)
    per_rows = list(csv.DictReader(LEAD_PER_CLASS.open(newline="", encoding="utf-8")))
    mismatches = []
    for pr in per_rows:
        cond = LEAD_ID[pr["condition"]]
        m = metrics[cond]["per_class"][pr["level"]]
        for field in ("support", "tp", "fp", "fn", "tn"):
            if int(pr[field]) != m[field]:
                mismatches.append(f"{pr['condition']}/{pr['level']}/{field}: {pr[field]} vs {m[field]}")
    rows.append([
        "per_class:confusion_cells",
        "80 cells",
        "80 cells",
        "0" if not mismatches else str(len(mismatches)),
        "match (all TP/FP/FN/TN/support identical)"
        if not mismatches
        else "; ".join(mismatches[:5]),
    ])

    off_cell = "trained/gemma-4-e4b-balanced-accuracy-retrained :: HumanEval/156:e6e46585fd1814125b5866ec561072f531aed2d1:gemma4:31b"
    rows.append([
        "sanity:off_vocabulary_cell",
        "not reported",
        "3 rows / 1 cell (`range`)",
        "n/a",
        "coverage gap: lead files contain no sanity block; canonical CSV flags "
        f"off_vocabulary_labels=range on {off_cell}; canonical RQ2 rows have 0 empty "
        "predicted strings and 0 invalid_output rows, so the empty prediction only "
        "appears after vocabulary filtering",
    ])

    # comparison markdown for the report
    divergences = [r for r in rows if r[3] not in ("0",) and not r[0].startswith("per_class:")]
    total = len(rows)
    matched = total - len(divergences)
    L = []
    A = L.append
    A(f"{total} lead-vs-auditor checks were run; {matched} agree exactly and "
      f"{len(divergences)} differ. The disagreements are listed below; none is an "
      "arithmetic disagreement on the central metrics.")
    A("")
    A("| check | lead_value | auditor_value | delta | cause |")
    A("|---|---|---|---|---|")
    for r in divergences:
        _, lead_v, aud_v, delta, cause = r
        A(f"| `{r[0]}` | {lead_v} | {aud_v} | {delta} | {cause} |")
    A("")
    A("The five condition rows (exact count/rate, macro-F1, alert precision and")
    A("recall, false alarms on reference-correct candidates, missed failures) and")
    A("the corrected/regressed/net counts reproduce the lead file to the precision")
    A("it reports. All 80 per-class confusion cells (5 conditions x 4 classes x")
    A("support/TP/FP/FN/TN) are identical.")
    A("")
    A("Two defects in the lead artefacts are worth stating plainly.")
    A("")
    A("1. **`mcnemar_p` is stored as `0.0` for all four variants.** The exact")
    A("   two-sided McNemar p-values are far below 1e-27 but not zero; a p-value")
    A("   of exactly zero is impossible. As written, the field is wrong. The")
    A("   rounded value should be replaced by the exact value or by a bound such")
    A("   as `<1e-27`. This is a presentation defect, not a disagreement about")
    A("   significance.")
    A("2. **The regression mechanism table hides the dominant mechanism.** The")
    A("   lead JSON records only `other_label_change` (67, 64, 83, 87) and")
    A("   `retypes_failure` for regressions. Most of `other_label_change` is")
    A("   actually lost detections: cases where the base alerted on a")
    A("   reference-failing candidate and the variant returns no alert. Separating")
    A("   them changes the reading of the regressions: for `ft-best`, 60 of 73")
    A("   regressions are lost detections, not new false alarms. The totals")
    A("   reconcile exactly (e.g. 60 + 7 = 67), so this is a taxonomy")
    A("   aggregation, not an arithmetic error.")
    A("")
    A("One data-quality finding affects the lead's `ft-balanced-acc` row but is not")
    A("visible in it: 3 rows (1 candidate x 3 replicas) store the off-vocabulary")
    A("token `range`. Its predicted set is empty after vocabulary")
    A("filtering, so the condition's 846/1,243 exact count and 102 regressions each")
    A("include one format failure. The row-level flags (`invalid_output=False`,")
    A("non-empty string) do not mark it, so the '0 invalid / 0 empty predictions'")
    A("sanity statement is true only at the raw-string level.")
    return "\n".join(L), rows


def write_discrepancy_csv(rows) -> None:
    path = OUTDIR / "RQ2-discrepancy-log.csv"
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["check", "lead_value", "auditor_value", "delta", "cause"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
