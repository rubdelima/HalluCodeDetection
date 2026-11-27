"""A09 — shared loader and metric engine (independent implementation).

This module deliberately re-implements the metric definitions from the
documented contract instead of importing A04_implementation.py.  It reads the
canonical CSV produced by A01 (whose join is separately verified by A09
against the raw evaluation_results.jsonl) and the raw dataset_base.json for
candidate attributes that the canonical CSV does not carry (raw code, hence
the Markdown-fence flag, and the oracle exception type, hence timeouts).

Conventions used here (stated so divergences can be attributed):

* labels are compared as SETS; the project order (syntax, runtime, functional,
  correct) is used for output ordering only;
* exact-set accuracy = mean over units of ``bool(P) and set(P) == set(E)``;
* per class:  TP/FP/TN/FN from set membership; precision undefined when
  TP+FP=0, recall undefined when TP+FN=0, F1 undefined when 2TP+FP+FN=0,
  FPR undefined when FP+TN=0;
* ``macro_f1_project`` follows src/evaluations/metrics.py: an undefined F1 is
  scored 0.0 (mean over all four classes);
* ``macro_f1_undefined_aware`` averages only over classes whose F1 is defined;
* any-failure alert = P intersects {syntax, runtime, functional} (``correct``
  is a positive claim and is not an alert).
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INV = ROOT / "analysis" / "rq1_evidence_investigation"
CANON_ROWS = INV / "provenance" / "canonical_rq1_rows.csv"
CANON_CANDS = INV / "provenance" / "canonical_rq1_candidates.csv"
DATASET_BASE = ROOT / "data" / "results" / "evalplus" / "dataset_base.json"
RAW_EVAL = ROOT / "data" / "results" / "evalplus" / "evaluation_results.jsonl"

LABELS = ("syntax", "runtime", "functional", "correct")
ERROR_LABELS = frozenset({"syntax", "runtime", "functional"})

GENERAL_BLOCK = "RQ1_general_purpose"
FINETUNED_BLOCK = "RQ2_finetuned"

# Detectors named in the A09 mandate for table-by-table recomputation.
SAMPLED = (
    "muse-glimmer:30b",
    "gpt-oss:20b",
    "gemma3:4b",
    "google/gemma-4-E4B-it",
    "trained/gemma-4-e4b-best",
)


def split_labels(s: str) -> tuple[str, ...]:
    """Canonical CSV stores label sets as 'a|b'; empty means empty set."""
    if not s or s in {"none", "None"}:
        return ()
    return tuple(sorted({p for p in s.split("|") if p and p != "none"}))


def load_candidates() -> dict[str, dict]:
    """candidate_key -> reference/identity attributes, plus raw-code facts."""
    base = {}
    with open(DATASET_BASE, encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            base[(r["task_id"], r["model"])] = r

    out = {}
    with open(CANON_CANDS, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            key = (r["task_id"], r["generator_model"])
            b = base.get(key, {})
            code = b.get("code") or ""
            out[r["candidate_key"]] = {
                "candidate_key": r["candidate_key"],
                "candidate_id": r["candidate_id"],
                "task_id": r["task_id"],
                "generator_model": r["generator_model"],
                "candidate_sha": r["candidate_sha"],
                "reference": split_labels(r["reference_labels"]),
                "fenced": "```" in code,
                "code_chars": len(code),
                "exception_type": (b.get("exception_type") or ""),
                "failure_stage": (b.get("failure_stage") or ""),
                "base_passed": b.get("base_passed"),
                "plus_passed": b.get("plus_passed"),
                "timeout": (b.get("exception_type") or "") == "Timeout",
            }
    return out


def load_rows() -> list[dict]:
    """One record per persisted Phase-4 judgment (74,580 rows)."""
    rows = []
    with open(CANON_ROWS, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            rows.append(
                {
                    "det": r["detector_model"],
                    "role": r["detector_role"],
                    "si": int(r["sample_index"]),
                    "task": r["task_id"],
                    "cand": r["candidate_key"],
                    "cand_id": r["candidate_id"],
                    "gen": r["generator_model"],
                    "rep": int(r["rationale_index"]),
                    "E": split_labels(r["expected_labels"]),
                    "P": split_labels(r["predicted_labels"]),
                    "em": r["exact_match"] == "True",
                    "stale_error": r["stale_error_field"] == "True",
                    "contradiction": r["correct_and_error_contradiction"] == "True",
                    "off_vocab": r["off_vocabulary_labels"] not in {"none", ""},
                    "dup_pred": r["stored_predicted_list_has_duplicates"] == "True",
                }
            )
    return rows


def group_index(rows):
    """(detector, candidate_key) -> rows sorted by rationale index."""
    g = defaultdict(list)
    for r in rows:
        g[(r["det"], r["cand"])].append(r)
    for k in g:
        g[k].sort(key=lambda x: x["rep"])
    return g


def _majority_label_sets(group_rows, threshold_fn):
    """Label-level aggregation over replicas: label survives if threshold met."""
    n = len(group_rows)
    counts = defaultdict(int)
    for r in group_rows:
        for lab in set(r["P"]):
            counts[lab] += 1
    return tuple(sorted(lab for lab, c in counts.items() if threshold_fn(c, n)))


def aggregate(rows, unit: str):
    """Return list of (unit_key, task, E, P, extra) at the requested unit."""
    if unit == "row":
        return [
            (f"{r['det']}:{r['si']}", r["task"], r["E"], r["P"], r)
            for r in rows
        ]
    g = group_index(rows)
    if unit == "candidate_majority":
        thr = lambda c, n: c >= 2  # noqa: E731 - majority of three
    elif unit == "candidate_all3":
        thr = lambda c, n: c == 3  # noqa: E731
    elif unit == "candidate_any3":
        thr = lambda c, n: c >= 1  # noqa: E731
    elif unit == "candidate_sha_majority":
        thr = lambda c, n: c > n / 2  # noqa: E731 - strict majority
    else:  # pragma: no cover
        raise ValueError(unit)
    out = []
    if unit == "candidate_sha_majority":
        by_sha = defaultdict(list)
        for (det, cand), grp in g.items():
            by_sha[(det, grp[0]["cand_id"])].append(grp)
        for (det, cand_id), groups in by_sha.items():
            flat = [r for grp in groups for r in grp]
            task = flat[0]["task"]
            E = flat[0]["E"]
            P = _majority_label_sets(flat, thr)
            out.append((f"{det}:{cand_id}", task, E, P, {"groups": groups}))
        return out
    for (det, cand), grp in g.items():
        P = _majority_label_sets(grp, thr)
        out.append((f"{det}:{cand}", grp[0]["task"], grp[0]["E"], P, grp))
    return out


def compute_metrics(units) -> dict:
    n = len(units)
    em = 0
    per = {lab: {"tp": 0, "fp": 0, "tn": 0, "fn": 0} for lab in LABELS}
    af = {"tp": 0, "fp": 0, "tn": 0, "fn": 0}
    for _key, _task, E, P, _x in units:
        Es, Ps = set(E), set(P)
        if Ps and Ps == Es:
            em += 1
        for lab in LABELS:
            c = per[lab]
            if lab in Es and lab in Ps:
                c["tp"] += 1
            elif lab not in Es and lab in Ps:
                c["fp"] += 1
            elif lab in Es and lab not in Ps:
                c["fn"] += 1
            else:
                c["tn"] += 1
        ref_fail = bool(Es & ERROR_LABELS)
        alert = bool(Ps & ERROR_LABELS)
        if ref_fail and alert:
            af["tp"] += 1
        elif not ref_fail and alert:
            af["fp"] += 1
        elif not ref_fail and not alert:
            af["tn"] += 1
        else:
            af["fn"] += 1

    f1s, f1s_undef, undef = {}, {}, []
    for lab in LABELS:
        c = per[lab]
        tp, fp, fn = c["tp"], c["fp"], c["fn"]
        c["support"] = tp + fn
        c["precision"] = tp / (tp + fp) if tp + fp else None
        c["recall"] = tp / (tp + fn) if tp + fn else None
        c["f1"] = (2 * tp) / (2 * tp + fp + fn) if (2 * tp + fp + fn) else None
        c["fpr"] = fp / (fp + c["tn"]) if (fp + c["tn"]) else None
        c["pred_rate"] = (tp + fp) / n if n else None
        if c["f1"] is None:
            undef.append(lab)
            f1s[lab] = 0.0
        else:
            f1s[lab] = c["f1"]
            f1s_undef[lab] = c["f1"]

    tp, fp, fn = af["tp"], af["fp"], af["fn"]
    af.update(
        {
            "n": n,
            "precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn) if tp + fn else None,
            "f1": (2 * tp) / (2 * tp + fp + fn) if (2 * tp + fp + fn) else None,
            "fpr": fp / (fp + af["tn"]) if (fp + af["tn"]) else None,
            "fnr": fn / (fn + tp) if (fn + tp) else None,
            "prevalence": (tp + fn) / n if n else None,
            "alert_rate": (tp + fp) / n if n else None,
        }
    )
    non_syntax = [f1s[l] for l in ("runtime", "functional", "correct")]
    undef_aware = list(f1s_undef.values())
    return {
        "n": n,
        "exact_n": em,
        "exact_acc": em / n if n else None,
        "per_class": per,
        "macro_f1_project": sum(f1s.values()) / len(f1s) if f1s else None,
        "macro_f1_undefined_aware": (
            sum(undef_aware) / len(undef_aware) if undef_aware else None
        ),
        "macro_f1_excl_syntax": sum(non_syntax) / len(non_syntax),
        "n_classes_excluded": len(undef),
        "undefined_classes": undef,
        "anyfail": af,
    }


def by_detector(rows, unit):
    per_det = defaultdict(list)
    for r in rows:
        per_det[r["det"]].append(r)
    return {det: compute_metrics(aggregate(rs, unit)) for det, rs in per_det.items()}


def fmt(x) -> str:
    if x is None:
        return "undefined"
    if isinstance(x, float):
        return f"{x:.6f}"
    return str(x)


def candidate_predictions(rows, unit: str = "candidate_majority"):
    """detector -> {candidate_key: (task_id, reference_set, prediction_set)}.

    Avoids parsing the composite ``det:candidate`` keys, which is unsafe because
    both parts contain ``:``.
    """
    g = group_index(rows)
    if unit == "candidate_majority":
        thr = lambda c, n: c >= 2  # noqa: E731
    elif unit == "candidate_all3":
        thr = lambda c, n: c == 3  # noqa: E731
    elif unit == "candidate_any3":
        thr = lambda c, n: c >= 1  # noqa: E731
    else:  # pragma: no cover
        raise ValueError(unit)
    out = defaultdict(dict)
    for (det, cand), grp in g.items():
        out[det][cand] = (grp[0]["task"], grp[0]["E"], _majority_label_sets(grp, thr))
    return out
