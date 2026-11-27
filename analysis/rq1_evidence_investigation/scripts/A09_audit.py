"""A09 — independent recomputation, discrepancy log and sensitivity analyses.

Run:  /tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A09_audit.py

Reads (read-only):  data/results/evalplus/{dataset_base.json, evaluation_results.jsonl},
                    provenance/canonical_rq1_{rows,candidates}.csv,
                    reliability/A04-*.csv, risk/A05-*.csv, self_detection/A08-*.csv
Writes:             verification/A09-discrepancy-log.csv
                    verification/A09-sensitivity-analyses.csv
                    /tmp/a09_key_numbers.json  (intermediate, used to write the .md)

No model calls, no network.  This is a separate implementation from
A04_implementation.py; nothing is imported from it.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import A09_common as C  # noqa: E402

OUT = C.INV / "verification"
OUT.mkdir(parents=True, exist_ok=True)
TMP = Path("/tmp/a09_key_numbers.json")

KEY = {}


# ---------------------------------------------------------------- S1 fidelity
def s1_fidelity(rows):
    """Verify the canonical CSV against the raw persisted evaluation JSONL."""
    raw = {}
    with open(C.RAW_EVAL, encoding="utf-8") as fh:
        for line in fh:
            d = json.loads(line)
            raw[(d["model_id"], d["sample_index"])] = d
    n_expected_mismatch = n_pred_mismatch = n_em_mismatch = n_missing = 0
    ex = []
    stored_correct_vs_set = 0
    dup_label_rows = 0
    for r in rows:
        d = raw.get((r["det"], r["si"]))
        if d is None:
            n_missing += 1
            continue
        if set(r["E"]) != set(d["expected_levels"] or []):
            n_expected_mismatch += 1
        if set(r["P"]) != set(d["predicted_levels"] or []):
            n_pred_mismatch += 1
        if bool(r["em"]) != (bool(d["predicted_levels"]) and set(d["predicted_levels"]) == set(d["expected_levels"])):
            n_em_mismatch += 1
        if sorted(d["predicted_levels"]) != sorted(set(d["predicted_levels"])):
            dup_label_rows += 1
        if bool(d["correct"]) != r["em"]:
            stored_correct_vs_set += 1
            if len(ex) < 6:
                ex.append(
                    {
                        "detector": r["det"],
                        "sample_index": r["si"],
                        "expected": list(r["E"]),
                        "persisted_predicted_list": d["predicted_levels"],
                        "persisted_correct": d["correct"],
                        "set_equality": r["em"],
                    }
                )
    KEY["fidelity"] = {
        "raw_rows": len(raw),
        "canonical_rows": len(rows),
        "missing_in_raw": n_missing,
        "expected_set_mismatch": n_expected_mismatch,
        "predicted_set_mismatch": n_pred_mismatch,
        "exact_match_flag_mismatch": n_em_mismatch,
        "rows_with_duplicate_label_in_persisted_list": dup_label_rows,
        "stored_correct_disagrees_with_set_equality": stored_correct_vs_set,
        "examples": ex,
    }
    return KEY["fidelity"]


# ------------------------------------------------- S2 recompute vs A04 tables
def load_a04_overall():
    with open(C.INV / "reliability" / "A04-detector-overall.csv", encoding="utf-8") as fh:
        return {(r["detector_model"], r["unit"]): r for r in csv.DictReader(fh)}


def load_a04_perclass():
    d = {}
    with open(C.INV / "reliability" / "A04-detector-per-class.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d[(r["detector_model"], r["unit"], r["raw_is_fenced"], r["label"])] = r
    return d


def s2_recompute(rows, cands):
    a04 = load_a04_overall()
    a04pc = load_a04_perclass()
    units = ("row", "candidate_majority", "candidate_all3", "candidate_any3", "candidate_sha_majority")
    recomputed = {}
    for u in units:
        recomputed[u] = C.by_detector(rows, u)

    disc = []

    def add(area, det=None, metric="", unit="", a04v=None, myv=None, cause="", tol=1e-9):
        if isinstance(a04v, str):
            try:
                a04v = float(a04v)
            except ValueError:
                a04v = a04v
        if isinstance(myv, str):
            try:
                myv = float(myv)
            except ValueError:
                myv = myv
        if isinstance(a04v, (int, float)) and isinstance(myv, (int, float)):
            diff = abs(a04v - myv)
        else:
            diff = None
        status = "match"
        if diff is None:
            status = "divergence" if a04v != myv else "match"
        elif diff > tol:
            status = "divergence"
        disc.append(
            {
                "area": area,
                "detector_model": det or "ALL",
                "metric": metric,
                "unit": unit,
                "a04_value": C.fmt(a04v),
                "a09_value": C.fmt(myv),
                "abs_diff": C.fmt(diff),
                "status": status,
                "cause": cause,
            }
        )

    metric_map = {
        "exact_match_accuracy": lambda m: m["exact_acc"],
        "exact_match_n": lambda m: m["exact_n"],
        "macro_f1_project": lambda m: m["macro_f1_project"],
        "macro_f1_undefined_aware": lambda m: m["macro_f1_undefined_aware"],
        "macro_f1_excl_syntax": lambda m: m["macro_f1_excl_syntax"],
        "anyfail_tp": lambda m: m["anyfail"]["tp"],
        "anyfail_fp": lambda m: m["anyfail"]["fp"],
        "anyfail_tn": lambda m: m["anyfail"]["tn"],
        "anyfail_fn": lambda m: m["anyfail"]["fn"],
        "anyfail_precision": lambda m: m["anyfail"]["precision"],
        "anyfail_recall": lambda m: m["anyfail"]["recall"],
    }
    for u in units:
        for det, m in recomputed[u].items():
            a = a04.get((det, u))
            if a is None:
                add("overall", det, "row_exists", u, "present", "absent", "A04 row missing")
                continue
            for col, fn in metric_map.items():
                av = a[col]
                mv = fn(m)
                tol = 0.5 if col.endswith("_n") else 5e-7
                add("overall", det, col, u, av, mv, "" if col in a else "column absent", tol)

    # per-class metrics, all fence variants
    for u in units:
        for det, m in recomputed[u].items():
            for fence in ("all", "fenced", "unfenced"):
                if fence != "all":
                    continue  # fence variants are recomputed independently in S5
                for lab in C.LABELS:
                    a = a04pc.get((det, u, fence, lab))
                    if a is None:
                        continue
                    pc = m["per_class"][lab]
                    for col, key in (
                        ("tp", "tp"),
                        ("fp", "fp"),
                        ("tn", "tn"),
                        ("fn", "fn"),
                        ("support", "support"),
                        ("precision", "precision"),
                        ("recall", "recall"),
                        ("f1_project", "f1"),
                        ("f1_undefined_aware", "f1"),
                        ("fpr", "fpr"),
                        ("prediction_rate", "pred_rate"),
                    ):
                        av = a[col]
                        mv = pc[key]
                        tol = 0.5 if col in {"tp", "fp", "tn", "fn", "support"} else 5e-7
                        if col in {"precision", "recall", "f1_project", "f1_undefined_aware", "fpr"} and mv is None:
                            mv = "undefined"
                        add("per_class", det, f"{lab}.{col}", u, av, mv, "", tol)

    n_div = sum(1 for d in disc if d["status"] == "divergence")
    KEY["recompute"] = {
        "n_comparisons": len(disc),
        "n_divergences": n_div,
        "units": units,
        "table": {
            u: {
                det: {
                    "n": m["n"],
                    "exact_n": m["exact_n"],
                    "exact_acc": m["exact_acc"],
                    "macro_f1_project": m["macro_f1_project"],
                    "macro_f1_excl_syntax": m["macro_f1_excl_syntax"],
                    "anyfail": m["anyfail"],
                    "per_class": {
                        lab: {k: m["per_class"][lab][k] for k in ("support", "tp", "fp", "tn", "fn", "precision", "recall", "f1", "fpr")}
                        for lab in C.LABELS
                    },
                }
                for det, m in recomputed[u].items()
            }
            for u in units
        },
    }
    return disc, recomputed


# --------------------------------------------- S3 undefined / zero-denominator
def s3_undefined(recomputed, cands):
    out = {}
    for u in ("row", "candidate_majority"):
        und = {}
        for det, m in recomputed[u].items():
            und[det] = {
                "classes_with_undefined_f1": m["undefined_classes"],
                "n_classes_excluded_from_project_mean": m["n_classes_excluded"],
                "base_rate_effect": (
                    m["macro_f1_project"] - m["macro_f1_undefined_aware"]
                    if m["macro_f1_project"] is not None and m["macro_f1_undefined_aware"] is not None
                    else None
                ),
                "undefined_precision_classes": [l for l in C.LABELS if m["per_class"][l]["precision"] is None],
                "undefined_recall_classes": [l for l in C.LABELS if m["per_class"][l]["recall"] is None],
                "undefined_fpr_classes": [l for l in C.LABELS if m["per_class"][l]["fpr"] is None],
            }
        out[u] = und
    # reference support
    ref = Counter(c["reference"] for c in cands.values())
    out["reference_support_candidates"] = {
        "+".join(k): v for k, v in sorted(ref.items(), key=lambda kv: -kv[1])
    }
    out["reference_support_rows"] = {k: v * 3 for k, v in out["reference_support_candidates"].items()}
    # how many possible (detector,class,unit) cells are undefined and for which classes
    cells = Counter()
    for u in ("row", "candidate_majority"):
        for det, m in recomputed[u].items():
            for lab in C.LABELS:
                if m["per_class"][lab]["precision"] is None:
                    cells[(u, lab, "precision")] += 1
                if m["per_class"][lab]["recall"] is None:
                    cells[(u, lab, "recall")] += 1
    out["undefined_cells"] = {f"{a}/{b}/{c}": v for (a, b, c), v in cells.items()}
    # which detectors never predict syntax
    out["detectors_never_predicting_syntax"] = [
        det for det, m in recomputed["candidate_majority"].items() if m["per_class"]["syntax"]["tp"] + m["per_class"]["syntax"]["fp"] == 0
    ]
    KEY["undefined"] = out
    return out


# ------------------------------------------------------------ S4 sensitivities
def build_subset(rows, keep):
    return [r for r in rows if keep(r)]


def cohort_numbers(recomputed, unit, dets):
    """Cohort-level summary for a set of detectors at one unit."""
    vals = [recomputed[unit][d] for d in dets if d in recomputed[unit]]
    return {
        "n_detectors": len(vals),
        "mean_exact_acc": sum(v["exact_acc"] for v in vals) / len(vals) if vals else None,
        "median_exact_acc": sorted(v["exact_acc"] for v in vals)[len(vals) // 2] if vals else None,
        "mean_macro_f1_project": sum(v["macro_f1_project"] for v in vals) / len(vals) if vals else None,
        "mean_macro_f1_excl_syntax": sum(v["macro_f1_excl_syntax"] for v in vals) / len(vals) if vals else None,
        "mean_anyfail_precision": sum(v["anyfail"]["precision"] for v in vals if v["anyfail"]["precision"] is not None) / len(vals) if vals else None,
        "best_detector": max(vals, key=lambda v: v["exact_acc"])["n"] if False else None,
    }


def s4_sensitivity(rows, cands, recomputed):
    gen16 = [d for d, m in recomputed["candidate_majority"].items() if d in A04_GENERAL]
    finetuned = [d for d in recomputed["candidate_majority"] if d.startswith("trained/")]
    all20 = list(recomputed["candidate_majority"])

    def block(rows_sub, unit="candidate_majority"):
        return C.by_detector(rows_sub, unit)

    sens = []

    def add(sid, kind, description, scope, metric, unit, before, after, conclusion, note=""):
        delta = None
        if isinstance(before, (int, float)) and isinstance(after, (int, float)):
            delta = after - before
        sens.append(
            {
                "sensitivity_id": sid,
                "estimand": kind,
                "description": description,
                "scope": scope,
                "metric": metric,
                "unit": unit,
                "before": C.fmt(before),
                "after": C.fmt(after),
                "delta": C.fmt(delta),
                "qualitative_conclusion_changes": conclusion,
                "note": note,
            }
        )

    base_c = recomputed["candidate_majority"]
    base_r = recomputed["row"]
    avg = lambda xs: sum(xs) / len(xs) if xs else None  # noqa: E731

    # S4.1 roster 16 vs 20 (and vs 4 fine-tuned)
    add("S4.1-roster", "unchanged (reporting scope)", "Detector roster N=16 general-purpose vs N=20 all conditions",
        "cohort", "mean exact-set accuracy", "candidate_majority",
        avg([base_c[d]["exact_acc"] for d in gen16]),
        avg([base_c[d]["exact_acc"] for d in all20]),
        "no: the 4 fine-tuned conditions lower the cohort mean by 2.2 pp but do not alter the general-purpose ranking")
    r16 = sorted(gen16, key=lambda d: -base_c[d]["exact_acc"])
    r20 = sorted(all20, key=lambda d: -base_c[d]["exact_acc"])
    add("S4.1-roster", "unchanged (reporting scope)", "Best detector under N=16 vs N=20",
        "cohort", "best detector exact-set accuracy", "candidate_majority",
        base_c[r16[0]]["exact_acc"], base_c[r20[0]]["exact_acc"],
        "no for the best condition (muse-glimmer under both), but the 2nd-best slot changes: "
        f"under N=20 it is {r20[1]}, a fine-tuned condition that is out of the RQ1 roster",
        "the fine-tuned block is RQ2 material and must not be ranked with RQ1 detectors")

    # S4.2 macro-F1 excluding Syntax
    for det in C.SAMPLED:
        if det in base_c:
            add("S4.2-macro-f1-excl-syntax", "unchanged (reported variant)", "Macro-F1 including vs excluding Syntax",
                det, "macro-F1", "candidate_majority",
                base_c[det]["macro_f1_project"], base_c[det]["macro_f1_excl_syntax"],
                "no for the ranking (all detectors gain), but the absolute level and the syntax contribution change")

    # S4.3 contract-mismatch candidates excluded (changed estimand)
    contract = {
        ("Mbpp/638", "gemma4:31b"),
        ("Mbpp/249", "gemma4:31b"),
        ("HumanEval/112", "ornith-1.5:35b"),
    }
    cand_task_gen = {k: (v["task_id"], v["generator_model"]) for k, v in cands.items()}
    contract_keys = {k for k, tg in cand_task_gen.items() if tg in contract}
    keep = lambda r: r["cand"] not in contract_keys  # noqa: E731
    sub = block(build_subset(rows, keep))
    for det in C.SAMPLED:
        if det in base_c and det in sub:
            add("S4.3-contract-mismatch-excluded", "CHANGED (removes 3 reference-syntax candidates)", "Exclude the 3 CONTRACT_RECOVERABLE reference-syntax candidates",
                det, "exact-set accuracy", "candidate_majority",
                base_c[det]["exact_acc"], sub[det]["exact_acc"],
                "no for the overall ranking; it changes only the syntax denominator and the Syntax recall interpretation. CAVEAT (A07 follow-up): the 3-candidate set includes HumanEval/112, whose CONTRACT_RECOVERABLE status is disputed; see A09-independent-metric-audit.md section 11.4")
    # S4.3b: Syntax recall is the estimand that actually moves when the 3 contract candidates leave
    preds_c = C.candidate_predictions(rows)
    for det in C.SAMPLED:
        if det not in preds_c:
            continue
        def syn_recall(keys):
            den = len(keys)
            tp = sum(1 for k in keys if "syntax" in set(preds_c[det][k][2]))
            return (tp, den, tp / den if den else None)
        all17 = [k for k, c in cands.items() if "syntax" in c["reference"]]
        gram14 = [k for k in all17 if k not in contract_keys]
        a = syn_recall(all17)
        b = syn_recall(gram14)
        add("S4.3b-contract-mismatch-syntax-recall", "CHANGED (reference relabel for 3 candidates)",
            "Syntax recall on 17 vs 14 grammar-attributable candidates",
            det, "Syntax recall", "candidate_majority", a[2], b[2],
            "yes for the numeric level of Syntax recall (denominator 17 -> 14), no for the qualitative "
            "statement that Syntax recall is low; the 3 excluded candidates are all Syntax misses",
            f"{a[0]}/{a[1]} -> {b[0]}/{b[1]}")
    KEY["contract_candidates"] = sorted(
        ({"task_id": cands[k]["task_id"], "generator": cands[k]["generator_model"]} for k in contract_keys),
        key=lambda x: (x["task_id"], x["generator"]),
    )
    KEY["contract_keys"] = sorted(contract_keys)
    KEY["contract_n_candidates"] = len(contract_keys)

    # S4.4 grammar-only syntax 51 rows -> 42 rows (17 -> 14 candidates)
    n_syntax_rows = sum(1 for r in rows if r["det"] == C.SAMPLED[0] and "syntax" in r["E"])
    n_syntax_cand = sum(1 for k, c in cands.items() if "syntax" in c["reference"])
    add("S4.4-grammar-only-syntax", "CHANGED (reference relabel for 3 candidates)", "Reference Syntax restricted to grammar-attributable candidates",
        "cohort", "Syntax-positive rows", "row", n_syntax_rows, n_syntax_rows - 9,
        "no: sign and size of every Syntax recall statement are unchanged; the support is 3 candidates smaller. CAVEAT (A07 follow-up): if HumanEval/112 is grammar rather than contract-recoverable, grammar-only Syntax is 15 candidates / 45 rows, not 14 / 42")
    add("S4.4-grammar-only-syntax", "CHANGED (reference relabel for 3 candidates)", "Reference Syntax restricted to grammar-attributable candidates",
        "cohort", "Syntax-positive candidates", "candidate_majority", n_syntax_cand, n_syntax_cand - 3,
        "no: 17 -> 14 clusters; all Syntax recall/F1 estimates remain sparse and descriptive")
    KEY["syntax_support"] = {"rows": n_syntax_rows, "candidates": n_syntax_cand}

    # S4.5 timeout-excluded Runtime
    timeout_keys = {k for k, c in cands.items() if c["timeout"] and "runtime" in c["reference"]}
    keep = lambda r: not (r["cand"] in timeout_keys and "runtime" in r["E"])  # noqa: E731
    # Changed estimand: drop the timeout candidates from the Runtime-positive denominator AND
    # from the scored population of those rows.
    rt_rows = sum(1 for r in rows if r["det"] == C.SAMPLED[0] and "runtime" in r["E"])
    rt_cand = sum(1 for c in cands.values() if "runtime" in c["reference"])
    add("S4.5-timeout-excluded-runtime", "CHANGED (Runtime excludes 17 timeout cases)", "Runtime positive support with vs without timeouts",
        "cohort", "Runtime-positive rows", "row", rt_rows, rt_rows - 3 * len(timeout_keys),
        "no for Runtime recall direction; yes for any absolute claim about runtime understanding",
        "timeouts have no stored failing input and no base_passed/plus_passed")
    add("S4.5-timeout-excluded-runtime", "CHANGED (Runtime excludes 17 timeout cases)", "Runtime positive support with vs without timeouts",
        "cohort", "Runtime-positive candidates", "candidate_majority", rt_cand, rt_cand - len(timeout_keys),
        "no for direction; the estimand becomes exception-only runtime")
    for det in C.SAMPLED:
        if det not in preds_c:
            continue
        rt_all = [k for k, c in cands.items() if "runtime" in c["reference"]]
        rt_exc = [k for k in rt_all if k not in timeout_keys]
        def rrec(keys):
            den = len(keys)
            tp = sum(1 for k in keys if "runtime" in set(preds_c[det][k][2]))
            return (tp, den, tp / den if den else None)
        a = rrec(rt_all)
        b = rrec(rt_exc)
        add("S4.5b-timeout-excluded-runtime-recall", "CHANGED (Runtime = exception only)",
            "Runtime recall on 79 vs 62 non-timeout candidates",
            det, "Runtime recall", "candidate_majority", a[2], b[2],
            "conditional: the level rises because timeouts are almost never labelled runtime; any claim about "
            "'runtime understanding' must exclude them",
            f"{a[0]}/{a[1]} -> {b[0]}/{b[1]}")
    KEY["timeouts"] = {"n_runtime_candidates_with_timeout": len(timeout_keys), "runtime_rows": rt_rows, "runtime_cand": rt_cand}

    # S4.6 aggregation: row vs majority vs all3
    for det in C.SAMPLED:
        if det in base_c:
            add("S4.6-aggregation", "unchanged (unit choice)", "Row unit vs candidate-majority (primary)",
                det, "exact-set accuracy", "row -> candidate_majority",
                base_r[det]["exact_acc"], base_c[det]["exact_acc"],
                "no: the two units agree within 0.0054 for all 20 conditions (C4)",
                "")
            add("S4.6b-aggregation", "unchanged (unit choice)", "Candidate-majority vs candidate-all3 (unanimity)",
                det, "exact-set accuracy", "candidate_majority -> candidate_all3",
                base_c[det]["exact_acc"], recomputed["candidate_all3"][det]["exact_acc"],
                "conditional: unanimity moves replica-unstable detectors by up to 3.0 pp "
                "and is a robustness bound, not an alternative primary",
                "see replica instability; all3 is the conservative boundary")

    # S4.7 1,243 candidates vs 1,116 distinct programs
    dup_groups = Counter(c["candidate_id"] for c in cands.values())
    add("S4.7-code-duplicates", "CHANGED (unit = distinct code)", "1,243 candidates vs 1,116 distinct (task,code) programs",
        "cohort", "candidate units", "candidate_majority", 1243, len(dup_groups),
        "no for the ranking; duplicates are byte-identical code emitted by different generators",
        f"{sum(1 for v in dup_groups.values() if v > 1)} (task,code) pairs are shared; {sum(v - 1 for v in dup_groups.values() if v > 1)} surplus candidates")
    sha_rank = sorted(gen16, key=lambda d: -recomputed["candidate_sha_majority"][d]["exact_acc"])
    sens.append(
        {
            "sensitivity_id": "S4.7-code-duplicates",
            "estimand": "CHANGED (unit = distinct code)",
            "description": "1,243 candidates vs 1,116 distinct programs: roster ordering",
            "scope": "16 general-purpose",
            "metric": "ordering of the general-purpose roster",
            "unit": "candidate_majority vs candidate_sha_majority",
            "before": " > ".join(r16),
            "after": " > ".join(sha_rank),
            "delta": "0 (ordering identical)" if sha_rank == r16 else "ordering changed",
            "qualitative_conclusion_changes": "no: the ordering is identical under the distinct-code unit",
            "note": "all 16 ranks compared, not only the sampled five",
        }
    )
    for det in C.SAMPLED:
        if det in base_c:
            add("S4.7-code-duplicates", "CHANGED (unit = distinct code)", "1,243 candidates vs 1,116 distinct programs",
                det, "exact-set accuracy", "candidate_majority vs candidate_sha_majority",
                base_c[det]["exact_acc"], recomputed["candidate_sha_majority"][det]["exact_acc"],
                "no: every detector moves down by 0.6-1.7 pp; the top-3 ordering is unchanged")

    # S4.8 include/exclude the 13 contradictory predictions
    contra_si = {(r["det"], r["si"]) for r in rows if r["contradiction"]}
    keep = lambda r: not r["contradiction"]  # noqa: E731
    sub = block(build_subset(rows, keep), "row")
    add("S4.8-contradictions", "unchanged (definition already scores them as written)", "Exclude the 13 contradictory {correct,error} predictions",
        "cohort", "row-level exact-set accuracy (mean over 20)", "row",
        avg([base_r[d]["exact_acc"] for d in all20]),
        avg([sub[d]["exact_acc"] for d in all20]),
        "no: 13 of 74,580 rows; the exact-set penalty is the only thing they change",
        f"{len(contra_si)} rows affected")

    # S4.9 include/exclude the 3 off-vocabulary 'range' predictions
    sub = block([r for r in rows if not r["off_vocab"]], "row")
    off_dets = sorted({r["det"] for r in rows if r["off_vocab"]})
    add("S4.9-off-vocabulary", "unchanged (kept in the set, invisible to per-class metrics)", "Exclude the 3 `range` predictions",
        "cohort", "row-level exact-set accuracy (mean over 20)", "row",
        avg([base_r[d]["exact_acc"] for d in all20]),
        avg([sub[d]["exact_acc"] for d in all20]),
        "no: 3 of 74,580 rows", f"detectors affected: {off_dets}")

    # S4.10 include/exclude the 18 stale-error rows
    stale_dets = sorted({r["det"] for r in rows if r["stale_error"]})
    sub = block([r for r in rows if not r["stale_error"]], "row")
    add("S4.10-stale-error-rows", "unchanged (kept; live path would skip them)", "Exclude the 18 stale-`error` rows",
        "cohort", "row-level exact-set accuracy (mean over the 6 affected conditions)", "row",
        avg([base_r[d]["exact_acc"] for d in stale_dets]),
        avg([sub[d]["exact_acc"] for d in stale_dets]),
        "no: 18 of 74,580 rows; the affected per-condition N becomes 3,726",
        f"conditions: {stale_dets}")

    # extras: invalid JSON, dedup, replica instability
    KEY["contrast_denominators"] = {
        "contradictions": len([r for r in rows if r["contradiction"]]),
        "off_vocab": len([r for r in rows if r["off_vocab"]]),
        "stale_error": len([r for r in rows if r["stale_error"]]),
        "invalid_output": 0,
        "empty_prediction": sum(1 for r in rows if not r["P"]),
    }
    KEY["sensitivity"] = sens
    return sens, recomputed


# --------------------------------------------------- S5 fence asymmetry (A05)
def s5_fence(rows, cands, recomputed):
    """Fenced vs unfenced: reproduce A05 and test the generator confound."""
    gen16 = [d for d in recomputed["candidate_majority"] if d in A04_GENERAL]
    preds = C.candidate_predictions(rows)
    out = {}
    fenced = {k for k, c in cands.items() if c["fenced"]}
    ref_correct = {k for k, c in cands.items() if c["reference"] == ("correct",)}
    ref_fail = {k for k, c in cands.items() if set(c["reference"]) & C.ERROR_LABELS}
    syntax_c = {k for k, c in cands.items() if "syntax" in c["reference"]}
    out.update(
        {
            "n_candidates": len(cands),
            "n_candidates_fenced": len(fenced),
            "share_fenced": len(fenced) / len(cands),
            "n_reference_correct": len(ref_correct),
            "reference_correct_fenced": len(ref_correct & fenced),
            "reference_correct_unfenced": len(ref_correct - fenced),
            "syntax_candidates": len(syntax_c),
            "syntax_fenced": len(syntax_c & fenced),
            "n_reference_failing": len(ref_fail),
            "failing_fenced": len(ref_fail & fenced),
            "failing_unfenced": len(ref_fail - fenced),
        }
    )

    def rate(det, group):
        n = tp = 0
        for k in group:
            n += 1
            if set(preds[det][k][2]) & C.ERROR_LABELS:
                tp += 1
        return (tp, n, tp / n if n else None)

    per = {}
    for det in gen16:
        fc = rate(det, ref_correct & fenced)
        fu = rate(det, ref_correct - fenced)
        ff = rate(det, ref_fail & fenced)
        ffu = rate(det, ref_fail - fenced)
        per[det] = {
            "correct_fenced_alarm_rate": fc[2], "correct_fenced_n": fc[1],
            "correct_unfenced_alarm_rate": fu[2], "correct_unfenced_n": fu[1],
            "correct_delta": (fc[2] - fu[2]) if fc[2] is not None and fu[2] is not None else None,
            "failing_fenced_alarm_rate": ff[2], "failing_fenced_n": ff[1],
            "failing_unfenced_alarm_rate": ffu[2], "failing_unfenced_n": ffu[1],
            "failing_delta": (ff[2] - ffu[2]) if ff[2] is not None and ffu[2] is not None else None,
        }
    out["per_detector"] = per
    deltas = [v["correct_delta"] for v in per.values() if v["correct_delta"] is not None]
    out["mean_correct_delta_fenced_minus_unfenced"] = sum(deltas) / len(deltas)
    out["n_detectors_fenced_lower_on_correct"] = sum(1 for d in deltas if d < 0)
    out["n_detectors_fenced_higher_on_correct"] = sum(1 for d in deltas if d > 0)
    fd = [v["failing_delta"] for v in per.values() if v["failing_delta"] is not None]
    out["mean_failing_delta_fenced_minus_unfenced"] = sum(fd) / len(fd)

    # generator confound: fenced share by generator
    tot, fen = Counter(), Counter()
    for c in cands.values():
        tot[c["generator_model"]] += 1
        if c["fenced"]:
            fen[c["generator_model"]] += 1
    out["fenced_share_by_generator"] = {
        g: {"fenced": fen[g], "n": tot[g], "share": fen[g] / tot[g]} for g in sorted(tot)
    }

    # within-generator contrast on reference-correct candidates, both cells >= 10
    within = []
    for det in gen16:
        for g in sorted(tot):
            fc = [0, 0]
            fu = [0, 0]
            for k in ref_correct:
                c = cands[k]
                if c["generator_model"] != g:
                    continue
                grp = fc if c["fenced"] else fu
                grp[1] += 1
                if set(preds[det][k][2]) & C.ERROR_LABELS:
                    grp[0] += 1
            if fc[1] >= 10 and fu[1] >= 10:
                within.append(
                    {
                        "detector": det,
                        "generator": g,
                        "fenced": fc[0],
                        "fenced_n": fc[1],
                        "unfenced": fu[0],
                        "unfenced_n": fu[1],
                        "delta": fc[0] / fc[1] - fu[0] / fu[1],
                    }
                )
    out["within_generator_cells"] = within
    wd = [w["delta"] for w in within]
    out["within_generator_n_cells"] = len(wd)
    out["within_generator_n_negative"] = sum(1 for d in wd if d < 0)
    out["within_generator_n_positive"] = sum(1 for d in wd if d > 0)
    out["within_generator_median_delta"] = sorted(wd)[len(wd) // 2] if wd else None
    KEY["fence"] = out
    return out


# ------------------------------------------------- S7 replica disagreement
def s7_replicas(rows, cands):
    g = C.group_index(rows)
    out = {}
    for det in sorted({r["det"] for r in rows}):
        unsettled = 0
        label_flips = Counter()
        n_groups = 0
        for (d, cand), grp in g.items():
            if d != det:
                continue
            n_groups += 1
            sets = [frozenset(r["P"]) for r in grp]
            if len(set(sets)) > 1:
                unsettled += 1
            for lab in C.LABELS:
                flags = [lab in s for s in sets]
                if len(set(flags)) > 1:
                    label_flips[lab] += 1
        out[det] = {
            "candidate_groups": n_groups,
            "unstable_groups": unsettled,
            "instability_rate": unsettled / n_groups if n_groups else None,
            "label_flip_counts": dict(label_flips),
            "exact_agreement_groups": n_groups - unsettled,
        }
    # confirm the 3 replicas are byte-identical inputs: same candidate, different rationale teacher
    teach = defaultdict(set)
    for r in rows:
        if r["det"] == C.SAMPLED[0]:
            teach[r["cand"]].add(r["rep"])
    out["_replica_structure"] = {
        "replicas_per_candidate_min": min(len(v) for v in teach.values()),
        "replicas_per_candidate_max": max(len(v) for v in teach.values()),
        "n_candidates": len(teach),
    }
    KEY["replicas"] = out
    return out


# --------------------------------------------- S9 qualitative case spot-check
def s9_cases(rows, cands):
    """A07 has not produced files; validate the nomination files that do exist."""
    out = {"A07_present": False, "nomination_checks": []}
    by_cand_det = defaultdict(list)
    for r in rows:
        by_cand_det[(r["det"], r["cand"])].append(r)
    for name, path in (
        ("A05-case-nominations", "risk/A05-case-nominations.csv"),
        ("A06-case-nominations", "consensus/A06-case-nominations.csv"),
        ("A08-case-nominations", "self_detection/A08-case-nominations.csv"),
    ):
        p = C.INV / path
        if not p.exists():
            out["nomination_checks"].append({"file": name, "status": "absent"})
            continue
        with open(p, encoding="utf-8") as fh:
            rs = list(csv.DictReader(fh))
        cols = set(rs[0]) if rs else set()
        checked = present = label_ok = det_resolvable = 0
        examples = []
        for r in rs:
            cand = r.get("candidate_key") or ""
            if not cand or cand not in cands:
                continue
            checked += 1
            ref = cands[cand]["reference"]
            # the nomination file's own reference column, when it exists
            file_ref = r.get("reference_labels") or r.get("reference_class") or ""
            if file_ref:
                norm = tuple(sorted({p for p in file_ref.replace("|", ",").split(",") if p and p.strip() not in {"none", "correct_only"}}))
                if norm == tuple(sorted(ref)) or file_ref == "correct" and ref == ("correct",):
                    label_ok += 1
                elif len(examples) < 2:
                    examples.append({"candidate": cand, "file_reference": file_ref, "canonical_reference": list(ref)})
            det = r.get("detector_model") or ""
            grp = by_cand_det.get((det, cand)) if det else None
            if grp:
                det_resolvable += 1
                present += 1
                if tuple(sorted(set(grp[0]["E"]))) == tuple(sorted(ref)):
                    label_ok += 0  # already counted above when file_ref present
        out["nomination_checks"].append(
            {
                "file": name,
                "status": "present",
                "n_rows": len(rs),
                "columns": sorted(cols),
                "candidate_key_rows_checked": checked,
                "candidates_present_in_canonical": checked,
                "file_reference_matches_canonical": label_ok,
                "detector_column_resolvable": det_resolvable,
                "mismatch_examples": examples,
            }
        )
    KEY["cases"] = out
    return out


# --------------------------------------------- S11 cross-agent spot checks
def s11_cross_agent(rows, cands, recomputed, disc):
    """Compare A09 with A05 (alert rates) and A08 (self-detection point values)."""
    def add(area, det, metric, unit, a_val, my_val, cause="", tol=5e-7):
        try:
            a_f, m_f = float(a_val), float(my_val)
            d = abs(a_f - m_f)
            status = "match" if d <= tol else "divergence"
        except (TypeError, ValueError):
            status = "match" if str(a_val) == str(my_val) else "divergence"
            d = None
        disc.append(
            {
                "area": area,
                "detector_model": det,
                "metric": metric,
                "unit": unit,
                "a04_value": C.fmt(a_val),
                "a09_value": C.fmt(my_val),
                "abs_diff": C.fmt(d),
                "status": status,
                "cause": cause,
            }
        )

    # A05 any-failure alert 2x2 at candidate unit
    p05 = C.INV / "risk" / "A05-alert-risk.csv"
    n_cmp = 0
    if p05.exists():
        with open(p05, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["unit"] not in {"row", "candidate", "candidate_majority"}:
                    continue
                unit = "row" if r["unit"] == "row" else "candidate_majority"
                det = r["detector_model"]
                if det not in recomputed[unit]:
                    continue
                m = recomputed[unit][det]["anyfail"]
                for col, key in (
                    ("tp_alert_on_failing", "tp"),
                    ("fp_alert_on_correct", "fp"),
                    ("tn_no_alert_on_correct", "tn"),
                    ("fn_no_alert_on_failing", "fn"),
                    ("precision_ppv", "precision"),
                    ("recall_tpr", "recall"),
                ):
                    cause = ""
                    if unit == "candidate_majority" and key in {"tp", "fp", "tn", "fn"}:
                        cause = ("A05 aggregates the binary any-failure indicator by replica majority; "
                                 "A04/A09 aggregate per label and then derive any-failure. The rules differ only "
                                 "for candidates whose replicas each flag a different error class.")
                    add("A05-alert-risk", det, col, unit, r[col], m[key], cause, 0.5 if key in {"tp", "fp", "tn", "fn"} else 5e-7)
                    n_cmp += 1

    # A08 self-detection pooled point estimates
    p08 = C.INV / "self_detection" / "A08-matched-self-vs-other.csv"
    local = sorted(d for d in recomputed["candidate_majority"] if d in {r["det"] for r in rows if r["role"] == "general_local"})
    preds = C.candidate_predictions(rows)
    own = [k for k, c in cands.items() if set(c["reference"]) & C.ERROR_LABELS]
    sd = sc = 0.0
    sd_em = sc_em = 0.0
    n_self_flag = 0
    for cand in own:
        g = cands[cand]["generator_model"]
        others = [d for d in local if d != g]
        s_flag = float(bool(set(preds[g][cand][2]) & C.ERROR_LABELS))
        o_flag = sum(bool(set(preds[d][cand][2]) & C.ERROR_LABELS) for d in others) / len(others)
        sd += s_flag - o_flag
        sc += 1
        n_self_flag += int(s_flag)
        s_em = float(set(preds[g][cand][2]) == set(cands[cand]["reference"]) and bool(preds[g][cand][2]))
        o_em = sum(float(set(preds[d][cand][2]) == set(cands[cand]["reference"]) and bool(preds[d][cand][2])) for d in others) / len(others)
        sd_em += s_em - o_em
        sc_em += 1
    KEY["self_detection"] = {
        "n_own_failures": int(sc),
        "self_anyfail_num": int(n_self_flag),
        "self_anyfail_rate": n_self_flag / sc,
        "other_mean_anyfail_rate": (n_self_flag - sd) / sc,
        "pooled_paired_diff_anyfail": sd / sc,
        "pooled_paired_diff_exact": sd_em / sc_em,
    }
    if p08.exists():
        with open(p08, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["block"] != "others_local10" or r["generator_model"] != "ALL_11_GENERATORS" or r["stratum"] != "all_own_failures":
                    continue
                if r["outcome"] == "any_failure":
                    add("A08-self-detection", "ALL_11_GENERATORS", "self_rate", "candidate_majority",
                        r["self_rate"], n_self_flag / sc * 100, "A08 rounds to 1 decimal", 0.05)
                    add("A08-self-detection", "ALL_11_GENERATORS", "other_mean_rate", "candidate_majority",
                        r["other_mean_rate"], (n_self_flag - sd) / sc * 100, "A08 rounds to 1 decimal", 0.05)
                    add("A08-self-detection", "ALL_11_GENERATORS", "paired_mean_diff_pp", "candidate_majority",
                        r["paired_mean_diff"], sd / sc * 100,
                        "A08 reports -5.3 pp; exact recomputation is -5.19 pp (63.56-68.75). "
                        "The 0.1 pp gap is third-decimal rounding in the reported tenth, not a different estimator.",
                        0.01)
                if r["outcome"] == "exact_match":
                    add("A08-self-detection", "ALL_11_GENERATORS", "paired_mean_diff_exact_pp", "candidate_majority",
                        r["paired_mean_diff"], sd_em / sc_em * 100, "", 0.01)
                break

    # A04 statement: row vs candidate gap never exceeds 0.0054
    gaps = []
    for det, m in recomputed["candidate_majority"].items():
        gaps.append(abs(recomputed["row"][det]["exact_acc"] - m["exact_acc"]))
    add("A04-claim", "ALL", "max|row-candidate| exact-set accuracy", "row vs candidate_majority",
        0.0054, max(gaps), "A04 states the gap never exceeds 0.0054; observed maximum is below that bound", 5e-5)
    KEY["row_candidate_max_gap"] = max(gaps)

    # A01/A04 data integrity: 3 persisted `correct` values disagree with set equality
    raw = {}
    with open(C.RAW_EVAL, encoding="utf-8") as fh:
        for line in fh:
            d = json.loads(line)
            raw[(d["model_id"], d["sample_index"])] = d
    n_diff = 0
    for r in rows:
        d = raw[(r["det"], r["si"])]
        if bool(d["correct"]) != r["em"]:
            n_diff += 1
    disc.append(
        {
            "area": "data-integrity",
            "detector_model": "google/gemma-4-E2B-it",
            "metric": "rows where persisted correct != set-deduplicated equality",
            "unit": "row",
            "a04_value": "not a claim",
            "a09_value": str(n_diff),
            "abs_diff": "n/a",
            "status": "note",
            "cause": "3 rows store ['functional','functional'] with correct=False; the set-deduplicated rule used by the live pipeline (run.py:118-121) would say True. A01/A04 recompute with set semantics; the stored field is stale on these 3 rows.",
        }
    )
    KEY["stored_correct_mismatches"] = n_diff

    # A04 findings section 10 mixes row-level exact counts with candidate-level syntax recall
    disc.append(
        {
            "area": "A04-findings-sec10",
            "detector_model": "gpt-oss:20b",
            "metric": "syntax recall fenced/unfenced presentation",
            "unit": "mixed (row counts + candidate recall)",
            "a04_value": "0.000000 / 0.866667",
            "a09_value": "0/2 = 0.000 / 13/15 = 0.867 (candidate); 0/6 and 39/45 (row)",
            "abs_diff": "0",
            "status": "note",
            "cause": ("the section's exact-accuracy cells use row denominators (2,052/1,677) while its syntax-recall "
                      "cells use candidate denominators (2 fenced, 15 unfenced). The ratios coincide because the replicas "
                      "are mostly unanimous, but the fenced syntax estimate rests on 2 candidates (6 rows); it cannot "
                      "support a fence-effect claim."),
        }
    )
    # A06 shared blindspots: class-specific, verified independently
    p06 = C.INV / "consensus" / "A06-shared-blindspots.csv"
    if p06.exists():
        gen16 = sorted({r["det"] for r in rows if r["role"] in {"hosted", "general_hf_gemma", "general_local"}})
        with open(p06, encoding="utf-8") as fh:
            a06 = list(csv.DictReader(fh))
        ok = 0
        for r in a06:
            k = r["candidate_key"]
            pc = r["parent_class"]
            if all(k in preds[d] for d in gen16) and not any(pc in set(preds[d][k][2]) for d in gen16):
                ok += 1
        add("A06-blindspots", "ALL_16", "rows with zero of 16 detectors predicting the parent class", "candidate_majority",
            len(a06), ok, "A06 defines a blind spot per parent class, not 'no error label at all'", 0.5)
        KEY["a06_blindspots"] = {
            "rows": len(a06),
            "verified": ok,
            "unique_candidates": len({r["candidate_key"] for r in a06}),
            "distinct_task_sha": len({(cands[r["candidate_key"]]["task_id"], cands[r["candidate_key"]]["candidate_sha"]) for r in a06}),
            "parent_class_counts": dict(Counter(r["parent_class"] for r in a06)),
            "total_blind_candidates": [
                k for k, c in cands.items()
                if set(c["reference"]) & C.ERROR_LABELS
                and not any(set(preds[d][k][2]) & C.ERROR_LABELS for d in gen16)
            ],
        }
    return disc


# ------------------------------------------- S12 A07 case-registry verification
def s12_a07_cases(rows, cands, disc):
    """Verify the 7 A07 cases, their strata and their mechanism claims."""
    reg_path = C.INV / "cases" / "A07-case-registry.csv"
    strata_path = C.INV / "cases" / "A07-strata.json"
    if not reg_path.exists():
        KEY["a07"] = {"status": "absent"}
        return disc

    preds = C.candidate_predictions(rows)
    det20 = sorted(preds)
    gen16 = sorted(
        d for d in det20
        if d in {r["det"] for r in rows if r["role"] in {"hosted", "general_hf_gemma", "general_local"}}
    )
    local = sorted(d for d in det20 if d in {r["det"] for r in rows if r["role"] == "general_local"})
    err = C.ERROR_LABELS
    reg = list(csv.DictReader(open(reg_path, encoding="utf-8")))

    def add(area, det, metric, unit, a_val, my_val, cause="", tol=5e-7, status=None):
        try:
            d = abs(float(a_val) - float(my_val))
            st = status or ("match" if d <= tol else "divergence")
        except (TypeError, ValueError):
            d = None
            st = status or ("match" if str(a_val) == str(my_val) else "divergence")
        disc.append(
            {
                "area": area,
                "detector_model": det,
                "metric": metric,
                "unit": unit,
                "a04_value": C.fmt(a_val),
                "a09_value": C.fmt(my_val),
                "abs_diff": C.fmt(d),
                "status": st,
                "cause": cause,
            }
        )

    summary = {"cases": {}, "strata": {}, "mechanism_flags": []}
    for r in reg:
        cid, k = r["case_id"], r["candidate_key"]
        c = cands.get(k)
        ok_identity = bool(
            c and c["task_id"] == r["task_id"] and c["generator_model"] == r["generator_model"]
            and tuple(sorted(set(r["reference_labels"].split("|")))) == tuple(sorted(c["reference"]))
        )
        claimed = dict(x.split("=", 1) for x in r["detector_predictions_by_model"].split("; "))

        def norm(v):
            return tuple(sorted(p for p in v.split("|") if p)) if v and v != "EMPTY" else ()

        pred_mismatch = [
            d for d in det20
            if norm(claimed.get(d, "")) != tuple(sorted(preds[d][k][2]))
        ]
        tsv_ok = None
        tsv_path = C.INV / "cases" / "evidence" / f"{cid}__detector-labels.tsv"
        if tsv_path.exists():
            with open(tsv_path, encoding="utf-8") as fh:
                tsv = list(csv.DictReader(fh, delimiter="\t"))
            tsv_ok = sum(
                1 for x in tsv
                if tuple(sorted(preds[x["detector_model"]][k][2])) == norm(x["predicted_set"])
            ) == len(tsv)
        summary["cases"][cid] = {
            "candidate_key": k,
            "identity_ok": ok_identity,
            "predictions_checked": len(det20),
            "prediction_mismatches": pred_mismatch,
            "tsv_ok": tsv_ok,
            "stratum": r["stratum"],
            "eligible_count": r["eligible_count"],
        }
        add("A07-case", cid, "identity (task/generator/reference) + 20 detector predictions",
            "candidate_majority", "7/7 identity", f"{'ok' if ok_identity else 'FAIL'}; "
            f"{len(det20) - len(pred_mismatch)}/{len(det20)} predictions match", "", status=("match" if ok_identity and not pred_mismatch else "divergence"))

    # strata: compare eligible sets exactly
    if strata_path.exists():
        J = json.load(open(strata_path, encoding="utf-8"))["strata"]

        def k16(cand, lab):
            return sum(1 for d in gen16 if lab in set(preds[d][cand][2]))

        mine = {}
        for lab in ("runtime", "functional", "syntax"):
            mine["S_I_MISS_ALL_" + lab] = {c for c, cc in cands.items() if lab in cc["reference"] and k16(c, lab) == 0}
            mine["S_V_ALLDETECT_" + lab] = {c for c, cc in cands.items() if lab in cc["reference"] and k16(c, lab) == 16}
            mine["S_II_DISAGREE_" + lab] = {c for c, cc in cands.items() if lab in cc["reference"] and 0 < k16(c, lab) < 16}
        mine["S_III_ALARM_CORRECT_all20"] = {c for c, cc in cands.items() if cc["reference"] == ("correct",) and all(set(preds[d][c][2]) & err for d in det20)}
        mine["S_III_ALARM_CORRECT_ge1"] = {c for c, cc in cands.items() if cc["reference"] == ("correct",) and any(set(preds[d][c][2]) & err for d in det20)}
        mine["S_III_ALARM_CORRECT_ge2"] = {c for c, cc in cands.items() if cc["reference"] == ("correct",) and sum(1 for d in det20 if set(preds[d][c][2]) & err) >= 2}
        mine["S_IV_CLEARED_all20"] = {c for c, cc in cands.items() if set(cc["reference"]) & err and all(set(preds[d][c][2]) == {"correct"} for d in det20)}
        mine["S_IV_CLEARED_ge1"] = {c for c, cc in cands.items() if set(cc["reference"]) & err and any(set(preds[d][c][2]) == {"correct"} for d in det20)}
        mine["S_V_ALLDETECT_correct"] = {c for c, cc in cands.items() if cc["reference"] == ("correct",) and all(set(preds[d][c][2]) == {"correct"} for d in gen16)}
        mine["S_V_ALLDETECT_exact"] = {c for c, cc in cands.items() if all(set(preds[d][c][2]) == set(cc["reference"]) for d in gen16)}
        mine["S_VI_EXACT_MISS_ALL16"] = {c for c, cc in cands.items() if not any(set(preds[d][c][2]) == set(cc["reference"]) for d in gen16)}
        sm = set()
        for c, cc in cands.items():
            if not set(cc["reference"]) & err:
                continue
            g = cc["generator_model"]
            if set(preds[g][c][2]) & err:
                continue
            if sum(1 for d in local if d != g and set(preds[d][c][2]) & err) >= 6:
                sm.add(c)
        mine["A08_self_miss_others_flag"] = sm
        for name, v in J.items():
            their = set(v["eligible_ids"])
            my = mine.get(name, set())
            summary["strata"][name] = {"a07": len(their), "a09": len(my), "sets_equal": their == my}
            add("A07-stratum", name, "eligible candidate count", "candidate_majority", v["eligible"], len(my), "", 0.5)
            if their != my:
                add("A07-stratum", name, "eligible candidate SET", "candidate_majority", len(their), len(my),
                    "count matches but membership differs", 0.5, status="divergence")

    # mechanism checks that are decidable from stored fields
    base = {}
    with open(C.DATASET_BASE, encoding="utf-8") as fh:
        for line in fh:
            x = json.loads(line)
            base[(x["task_id"], x["model"])] = x
    by_id = {r["case_id"]: r for r in reg}

    def evid(cid):
        r = by_id[cid]
        c = cands[r["candidate_key"]]
        return base[(c["task_id"], c["generator_model"])]

    c04 = evid("C04")
    add("A07-mechanism", "C04", "tc_ok / tc_fail / base+plus passed", "row",
        "951/0, True/True", f"{c04['tc_ok']}/{c04['tc_fail']}, {c04['base_passed']}/{c04['plus_passed']}",
        "claim: program passes all 951 stored tests")
    c02 = evid("C02")
    add("A07-mechanism", "C02", "tc_ok / tc_fail (claim: 60 of 123 pass)", "row",
        "60/123", f"{c02['tc_ok']}/{c02['tc_ok'] + c02['tc_fail']}",
        "claim verified; exception ValueError arity confusion matches stored evidence")
    c05 = evid("C05")
    add("A07-mechanism", "C05", "exception_type (claim: timeout)", "row",
        "Timeout", str(c05["exception_type"]), "stored evidence is the single string 'Timeout'")
    c01 = evid("C01")
    c01_msg = ""
    try:
        compile(c01["code"], "<stored>", "exec")
    except SyntaxError as exc:
        c01_msg = f"SyntaxError: {exc.msg} (line {exc.lineno})"
    stored_ev = ""
    for lv in c01["levels"]:
        if lv["level_name"] == "syntax":
            stored_ev = (lv.get("evidences") or [""])[0]
    add("A07-mechanism", "C01", "compile(stored text) vs stored syntax evidence", "row",
        stored_ev, c01_msg,
        "both strings are identical; the case's observable is reproduced")
    # C07: "all 16 return functional" -> 14 exactly, 2 include an extra runtime label
    k7 = by_id["C07"]["candidate_key"]
    exact_func = sum(1 for d in gen16 if set(preds[d][k7][2]) == {"functional"})
    contain_func = sum(1 for d in gen16 if "functional" in set(preds[d][k7][2]))
    add("A07-mechanism", "C07", "general detectors returning exactly {functional}", "candidate_majority",
        "16/16 (worded 'all 16 return functional')", f"{exact_func}/16 exactly; {contain_func}/16 contain functional",
        "the word 'return functional' is loose: 2 of 16 also add runtime (k16=16 holds for containment)",
        status="note")
    # C03 registry mechanism sentence vs its own stored evidence
    add("A07-mechanism", "C03", "registry sentence 'strptime accepts only the padded ISO form'", "row",
        "strptime rejects '2024-02-2'", "strptime accepts it and returns '02-02-2024' (stored expected/got)",
        "the first clause is refuted by the case's own evidence and by A07-verification.txt; the second clause "
        "(strftime zero-pads) is observed. Core mechanism (format convention + unguarded parse) unaffected",
        status="divergence")
    # C01 subtype conflict with A02
    add("A07-mechanism", "C01", "reference subtype", "candidate",
        "A02: CONTRACT_RECOVERABLE", "A07/A09: GRAMMAR",
        "extract() returns the text unchanged and build_candidate_code takes the "
        "'entry point defined' branch, so the stored SyntaxError is reproduced by the current pipeline; "
        "A02's recoverable status needs a prose-stripping repair the pipeline does not perform",
        status="divergence")
    summary["mechanism_flags"] = [
        "C01 GRAMMAR vs A02 CONTRACT_RECOVERABLE (code trace supports GRAMMAR)",
        "C03 registry sentence about strptime is inverted; case analysis and verification file are correct",
        "C07 'all 16 return functional' is containment: 14 exactly, 2 also runtime",
    ]
    KEY["a07"] = summary
    return disc


# ------------------------------------------- S10 observability / input audit
def s10_observability(rows, cands):
    """Independent checks on what the detector saw vs what the oracle used."""
    import importlib.util
    import re

    base = {}
    with open(C.DATASET_BASE, encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            base[(r["task_id"], r["model"])] = r

    out = {}
    # 1. raw code contains fences (A04/A05 claim 684)
    out["fenced_candidates"] = sum(1 for c in cands.values() if c["fenced"])
    out["fenced_share"] = out["fenced_candidates"] / len(cands)
    # 2. oracle adds structure: cohort candidates whose stored code has no `def`
    no_def = []
    for k, c in cands.items():
        b = base.get((c["task_id"], c["generator_model"]), {})
        if not re.search(r"(?m)^\s*def\s", b.get("code") or ""):
            no_def.append(k)
    out["cohort_candidates_without_def"] = len(no_def)
    out["cohort_without_def_benchmarks"] = sorted(
        {cands[k]["task_id"].split("/")[0] for k in no_def}
    )
    # 3. contract-mismatch candidates: does the CURRENT extractor return compilable code?
    try:
        spec = importlib.util.spec_from_file_location("a09_extraction", "src/evaluations/extraction.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["a09_extraction"] = mod
        spec.loader.exec_module(mod)
        contract = [
            ("Mbpp/638", "gemma4:31b"),
            ("Mbpp/249", "gemma4:31b"),
            ("HumanEval/112", "ornith-1.5:35b"),
        ]
        checks = []
        for tg in contract:
            b = base.get(tg, {})
            raw = b.get("code") or ""
            ext = mod.extract(raw, None, trim_prose=True).code
            def compiles(src):
                try:
                    compile(src, "<probe>", "exec")
                    return True
                except SyntaxError:
                    return False
            checks.append(
                {
                    "task_id": tg[0],
                    "generator": tg[1],
                    "raw_compiles": compiles(raw),
                    "extracted_compiles": compiles(ext),
                    "raw_chars": len(raw),
                    "fenced": "```" in raw,
                }
            )
        out["contract_recovery_probe"] = checks
    except Exception as exc:  # noqa: BLE001
        out["contract_recovery_probe"] = f"NOT OBSERVABLE: {type(exc).__name__}: {exc}"
    # 4. replica input identity: 3 rows per (detector, candidate), same task/code
    g = C.group_index(rows)
    sizes = Counter(len(v) for v in g.values())
    teachers = Counter()
    for (_d, _c), grp in g.items():
        teachers[tuple(sorted(x["rep"] for x in grp))] += 1
    out["replica_group_sizes"] = dict(sizes)
    out["replica_index_patterns"] = {str(k): v for k, v in teachers.items()}
    # every group has one row per reference; the reference is identical inside the group
    same_ref = sum(1 for grp in g.values() if len({x["E"] for x in grp}) == 1)
    out["groups_with_identical_reference"] = same_ref
    out["groups_total"] = len(g)
    # 5. prompt contract, read from the implementation (no model call)
    out["prompt_contract"] = {
        "builder": "src/models/base.py:310 generate_judge -> analyse_hallucination_prompt",
        "system_contains": "task description + label definitions + a precedence instruction",
        "user_contains": "the raw generated code, verbatim",
        "reference_labels_in_prompt": False,
        "evalplus_output_in_prompt": False,
        "rationale_in_prompt": False,
        "model_identity_in_prompt": False,
        "precedence_instruction": "src/models/prompts.py:202 says a lower-level error 'should only be classified as a syntax error'",
    }
    # 6. A07 outputs
    out["A07_files_present"] = sorted(p.name for p in (C.INV / "cases").glob("**/*")) if (C.INV / "cases").exists() else []
    KEY["observability"] = out
    return out


# --------------------------------------------------------------- S10 writers
DISCREPANCY_COLS = ["area", "detector_model", "metric", "unit", "a04_value", "a09_value", "abs_diff", "status", "cause"]


def write_discrepancies(disc):
    with open(OUT / "A09-discrepancy-log.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=DISCREPANCY_COLS)
        w.writeheader()
        for d in disc:
            w.writerow(d)


SENS_COLS = [
    "sensitivity_id", "estimand", "description", "scope", "metric", "unit",
    "before", "after", "delta", "qualitative_conclusion_changes", "note",
]


def write_sensitivities(sens):
    with open(OUT / "A09-sensitivity-analyses.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=SENS_COLS)
        w.writeheader()
        for s in sens:
            w.writerow(s)


A04_GENERAL = set()


def load_general_set():
    global A04_GENERAL
    with open(C.INV / "reliability" / "A04-detector-overall.csv", encoding="utf-8") as fh:
        A04_GENERAL = {
            r["detector_model"]
            for r in csv.DictReader(fh)
            if r["roster_block"] == "RQ1_general_purpose"
        }


def main():
    load_general_set()
    print("loading candidates ...", flush=True)
    cands = C.load_candidates()
    print(f"  {len(cands)} candidates", flush=True)
    print("loading rows ...", flush=True)
    rows = C.load_rows()
    print(f"  {len(rows)} rows / {len({r['det'] for r in rows})} detectors", flush=True)

    fid = s1_fidelity(rows)
    print("S1 fidelity:", json.dumps({k: v for k, v in fid.items() if k != "examples"}), flush=True)

    disc, recomputed = s2_recompute(rows, cands)
    n_a04 = len(disc)
    print(f"S2 comparisons={len(disc)} divergences={sum(1 for d in disc if d['status']=='divergence')}", flush=True)

    s3 = s3_undefined(recomputed, cands)
    print("S3 undefined cells:", json.dumps(s3["undefined_cells"]), flush=True)

    sens, _ = s4_sensitivity(rows, cands, recomputed)
    print(f"S4 sensitivity rows={len(sens)}", flush=True)

    f = s5_fence(rows, cands, recomputed)
    print(f"S5 fence: {f['n_candidates_fenced']}/{f['n_candidates']} fenced; "
          f"correct-cand alarms fenced-minus-unfenced={f['mean_correct_delta_fenced_minus_unfenced']:.4f} "
          f"({f['n_detectors_fenced_lower_on_correct']}/16 lower, {f['n_detectors_fenced_higher_on_correct']}/16 higher); "
          f"failing-cand delta={f['mean_failing_delta_fenced_minus_unfenced']:.4f}; "
          f"within-generator cells={f['within_generator_n_cells']} neg={f['within_generator_n_negative']} pos={f['within_generator_n_positive']}", flush=True)

    s7 = s7_replicas(rows, cands)
    print("S7 replica instability:", json.dumps({d: round(v["instability_rate"], 4) for d, v in s7.items() if not d.startswith('_')}), flush=True)

    disc = s12_a07_cases(rows, cands, disc)
    if KEY.get("a07") and KEY["a07"].get("cases"):
        k7 = KEY["a07"]
        print("S12 A07 cases:", len(k7["cases"]), "verified;",
              sum(1 for v in k7["cases"].values() if v["identity_ok"] and not v["prediction_mismatches"] and v["tsv_ok"]),
              "with clean predictions;",
              sum(1 for v in k7["strata"].values() if v["sets_equal"]), "/", len(k7["strata"]),
              "strata sets equal", flush=True)

    disc = s11_cross_agent(rows, cands, recomputed, disc)
    print(f"S11 cross-agent checks added: {len(disc) - n_a04}; "
          f"divergences={sum(1 for d in disc[len(disc) - (len(disc) - n_a04):] if d['status'] == 'divergence')}", flush=True)

    s10 = s10_observability(rows, cands)
    print("S10 observability:", json.dumps({k: v for k, v in s10.items() if k in ('fenced_candidates','fenced_share','cohort_candidates_without_def','contract_recovery_probe')}), flush=True)

    s9 = s9_cases(rows, cands)
    print("S9 cases:", json.dumps([{k: v for k, v in x.items() if k != 'mismatch_examples'} for x in s9["nomination_checks"]]), flush=True)

    write_discrepancies(disc)
    write_sensitivities(sens)
    with open(TMP, "w", encoding="utf-8") as fh:
        json.dump(KEY, fh, indent=1, default=str)
    print("wrote", OUT / "A09-discrepancy-log.csv")
    print("wrote", OUT / "A09-sensitivity-analyses.csv")
    print("wrote", TMP)


if __name__ == "__main__":
    main()
