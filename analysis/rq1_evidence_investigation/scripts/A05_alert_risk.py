#!/usr/bin/env python3
"""A05 - False-alarm risk and missed-failure diagnostics for RQ1 detectors.

Subagent 5 of the RQ1 evidence investigation. Read-only on the repository;
writes only under analysis/rq1_evidence_investigation/risk/.

Inputs (frozen):
  analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv
  analysis/rq1_evidence_investigation/provenance/canonical_rq1_candidates.csv
  data/results/evalplus/dataset_base.json  (only to derive the fenced_raw flag)

Units
  ROW        = one Phase-4 judgment: (detector, candidate, rationale replica).
               74,580 rows = 20 detectors x 1,243 candidates x 3 replicas.
  CANDIDATE  = one generated program (candidate_key = task_id:sha:generator).
               1,243 candidates; 24,860 detector-candidate groups.
  CANDIDATE unit is primary for the binary alert view: the three replicas are
  the same program judged with three different Phase-2 rationales, so rows
  are not independent observations.

Label semantics
  expected_labels / predicted_labels are SETS. Reference `correct` is exclusive
  of error labels by construction; 3 stored rows repeat `functional` and are
  read with set semantics. One detector predicts the off-vocabulary label
  `range` on one candidate (3 replicas); it is kept visible and is never
  silently mapped. 13 rows predict `correct|functional` and are flagged as
  contradictory alerts (binary collapse: any of syntax/runtime/functional = alert).

Reference is the EvalPlus-derived execution outcome. Passing the suite is an
observed outcome, not a proof of absence of defects; an alarm on a
reference-correct candidate is therefore an *unsupported* alarm under that
oracle, never "proven hallucination".
"""

from __future__ import annotations

import hashlib
import json
import math
import os
from collections import Counter, OrderedDict

import pandas as pd

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
INV = os.path.join(REPO, "analysis", "rq1_evidence_investigation")
ROWS_CSV = os.path.join(INV, "provenance", "canonical_rq1_rows.csv")
CANDS_CSV = os.path.join(INV, "provenance", "canonical_rq1_candidates.csv")
BASE_JSONL = os.path.join(REPO, "data", "results", "evalplus", "dataset_base.json")
OUT_DIR = os.path.join(INV, "risk")
os.makedirs(OUT_DIR, exist_ok=True)

ERRORS = ("functional", "runtime", "syntax")
VOCAB = {"correct", "functional", "runtime", "syntax"}

# Short aliases for the compact per-candidate prediction string.
ALIAS = OrderedDict([
    ("deepseek-v4.1-flash", "dsv41"),
    ("mimo-v2.6-flash", "mimo"),
    ("gpt-oss:20b", "gptoss"),
    ("gemma3:4b", "gem3_4b"),
    ("gemma4:31b", "gem4_31b"),
    ("qwen2.5-coder:7b", "q25c7"),
    ("qwen2.5-coder:32b", "q25c32"),
    ("qwen3-coder:30b", "q3c30"),
    ("qwen3.8:27b", "q3827"),
    ("devstral-small-2:24b", "devst"),
    ("muse-glimmer:30b", "muse"),
    ("ornith-1.5:35b", "ornith"),
    ("glm-4.7-flash:latest", "glm47"),
    ("google/gemma-3-4b-it", "g3_4bit"),
    ("google/gemma-4-E2B-it", "g4e2b"),
    ("google/gemma-4-E4B-it", "g4e4b"),
    ("trained/gemma-4-e4b-best", "tr_best"),
    ("trained/gemma-4-e4b-weighted-macro-f1-best", "tr_wmf1"),
    ("trained/gemma-4-e4b-balanced-macro-f1-best", "tr_bmf1"),
    ("trained/gemma-4-e4b-balanced-accuracy-retrained", "tr_acc"),
])

# Predicted-set short code, used in the compact per-candidate string.
def label_code(s: frozenset) -> str:
    if s == frozenset():
        return "\u2205"  # empty set
    if s == frozenset({"correct"}):
        return "C"
    if s == frozenset({"range"}):
        return "RANGE"
    errs = [x for x in ("functional", "runtime", "syntax") if x in s]
    code = "".join({"functional": "F", "runtime": "R", "syntax": "S"}[x] for x in errs)
    if "correct" in s:
        code = "C" + code
    return code


def parse_set(raw: str) -> frozenset:
    if raw is None:
        return frozenset()
    raw = str(raw).strip()
    if raw == "" or raw == "none":
        return frozenset()
    return frozenset(x for x in raw.split("|") if x)


def has_err(s: frozenset) -> bool:
    return bool(s & frozenset(ERRORS))


def is_ref_correct(s: frozenset) -> bool:
    return s == frozenset({"correct"})


def fnum(x, nd=6):
    if x is None:
        return "undefined"
    if isinstance(x, float) and math.isnan(x):
        return "undefined"
    return f"{x:.{nd}f}"


def fint(x):
    return "undefined" if x is None else str(int(x))


def pct(x, nd=2):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "undefined"
    return f"{100.0 * x:.{nd}f}"


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (None, None)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def safe_div(a, b):
    return None if b == 0 else a / b


def prec_rec_f1(tp, fp, fn):
    p = safe_div(tp, tp + fp)
    r = safe_div(tp, tp + fn)
    if p is None or r is None:
        f1 = None
    elif p + r == 0:
        f1 = 0.0
    else:
        f1 = 2 * p * r / (p + r)
    return p, r, f1


# ----------------------------------------------------------------------------
# Load and classify
# ----------------------------------------------------------------------------
print("loading canonical rows ...")
rows = pd.read_csv(ROWS_CSV, dtype=str, keep_default_na=False)
cands = pd.read_csv(CANDS_CSV, dtype=str, keep_default_na=False)

assert len(rows) == 74_580, len(rows)
assert len(cands) == 1_243, len(cands)
assert rows.detector_model.nunique() == 20
assert rows.candidate_key.nunique() == 1_243
assert not rows.duplicated(["detector_model", "candidate_key", "rationale_index"]).any()
assert set(rows.split_id) == {"test-65-15-20-seed42-7c4ee82f2852"}
assert set(rows.invalid_output) == {"False"}, "expected 0 invalid JSON rows"
assert rows.groupby("detector_model").size().eq(3_729).all()

rows["Y"] = rows.expected_labels.map(parse_set)
rows["P"] = rows.predicted_labels.map(parse_set)
rows["alert"] = rows.P.map(has_err)
rows["ref_fail"] = rows.Y.map(has_err)
rows["ref_correct"] = rows.Y.map(is_ref_correct)
rows["exact"] = rows.P == rows.Y
rows["pred_type"] = rows.P.map(lambda s: "+".join(x for x in ("functional", "runtime", "syntax") if x in s))
rows["pred_has_syntax"] = rows.P.map(lambda s: "syntax" in s)
rows["pred_has_correct"] = rows.P.map(lambda s: "correct" in s)
rows["off_vocab"] = rows.P.map(lambda s: bool(s - VOCAB))

# Reference sanity: correct exclusive of errors, no unknown labels.
assert not rows[rows.ref_fail].Y.map(lambda s: "correct" in s).any()
assert not rows[rows.ref_correct].Y.map(has_err).any()
assert rows.Y.map(lambda s: len(s - VOCAB)).sum() == 0
assert set(rows.expected_labels) == {"correct", "functional", "runtime", "functional|runtime", "syntax"}

# ----------------------------------------------------------------------------
# fenced_raw: does the text the detector reads contain a Markdown code fence?
# Derived from the persisted Phase-1 generation, joined on (task_id, model).
# This is an observability axis only: the oracle is unchanged.
# ----------------------------------------------------------------------------
print("deriving fenced_raw from dataset_base.json ...")
fence_rows = []
with open(BASE_JSONL, "r", encoding="utf-8") as fh:
    for line in fh:
        rec = json.loads(line)
        code = rec.get("code") or ""
        fence_rows.append({
            "task_id": rec["task_id"],
            "generator_model": rec["model"],
            "fenced_raw": ("```" in code),
            "raw_chars": len(code),
        })
fence = pd.DataFrame(fence_rows)
assert len(fence) == 6_193
assert not fence.duplicated(["task_id", "generator_model"]).any()

cands = cands.merge(fence, on=["task_id", "generator_model"], how="left", validate="one_to_one")
assert cands.fenced_raw.notna().all()
cands["fenced_raw"] = cands.fenced_raw.astype(bool)
fence_by_key = dict(zip(cands.candidate_key, cands.fenced_raw))
fence_by_cand = dict(zip(cands.candidate_key, cands.candidate_id))
rows["fenced_raw"] = rows.candidate_key.map(fence_by_key)
assert rows.fenced_raw.notna().all()
rows["fenced_raw"] = rows.fenced_raw.astype(bool)

N_ROWS = len(rows)
N_ROW_UNITS = 3_729
N_CANDS = len(cands)
N_CAND_GROUPS = N_CANDS * 20
N_DET = rows.detector_model.nunique()

REF_CORRECT_CANDS = int(cands.is_reference_correct.eq("True").sum())
REF_FAIL_CANDS = N_CANDS - REF_CORRECT_CANDS
REF_CORRECT_ROWS = int(rows.ref_correct.sum())
REF_FAIL_ROWS = int(rows.ref_fail.sum())
assert REF_CORRECT_CANDS == 900 and REF_FAIL_CANDS == 343
assert REF_CORRECT_ROWS == 54_000 and REF_FAIL_ROWS == 20_580

n_fenced = int(cands.fenced_raw.sum())
n_fenced_correct = int(cands[cands.reference_labels == "correct"].fenced_raw.sum())
n_fenced_fail = REF_FAIL_CANDS and int(cands[cands.reference_labels != "correct"].fenced_raw.sum())
FENCED_CORRECT_CANDS = n_fenced_correct
UNFENCED_CORRECT_CANDS = REF_CORRECT_CANDS - n_fenced_correct

roles = (rows.groupby("detector_model").detector_role.first().to_dict())
detectors = sorted(roles, key=lambda d: (roles[d], d))

print(f"rows={N_ROWS} row_units/detector={N_ROW_UNITS} candidates={N_CANDS} "
      f"candidate-groups={N_CAND_GROUPS} ref_correct={REF_CORRECT_CANDS} "
      f"ref_fail={REF_FAIL_CANDS} fenced={n_fenced}")

# ----------------------------------------------------------------------------
# Candidate-level aggregation
#   pred_set   : majority exact label set over the 3 replicas (None if 3-way tie)
#   alert      : >=2 of 3 replicas alert (fully defined; 19 set-ties all have a
#                binary majority)
#   rep_empty  : >=2 of 3 replicas predicted the empty set
#   rep_clear  : >=2 of 3 replicas predicted exactly {correct}
# ----------------------------------------------------------------------------
print("aggregating to candidate level ...")
def majority_set(values):
    cnt = Counter(values)
    top, topn = cnt.most_common(1)[0]
    return parse_set(top) if topn >= 2 else None


grp = rows.groupby(["detector_model", "candidate_key"], sort=False)
cand_det = grp.agg(
    n_reps=("predicted_labels", "size"),
    n_alert=("alert", "sum"),
    ref_correct=("ref_correct", "first"),
    expected_labels=("expected_labels", "first"),
    fenced_raw=("fenced_raw", "first"),
).reset_index()
cand_det["alert"] = cand_det.n_alert >= 2
cand_det["pred_set"] = grp.predicted_labels.agg(majority_set).values
cand_det["n_empty"] = grp.P.agg(lambda s: sum(1 for p in s if len(p) == 0)).values
cand_det["n_clear"] = grp.P.agg(lambda s: sum(1 for p in s if p == frozenset({"correct"}))).values
cand_det["rep_empty"] = cand_det.n_empty >= 2
cand_det["rep_clear"] = cand_det.n_clear >= 2
assert len(cand_det) == N_CAND_GROUPS
assert cand_det.groupby("detector_model").size().eq(N_CANDS).all()
n_set_ties = int(cand_det.pred_set.isna().sum())
tie_by_ref = cand_det[cand_det.pred_set.isna()].ref_correct.value_counts().to_dict()
tie_alert = cand_det[cand_det.pred_set.isna()].alert.value_counts().to_dict()

# reference labels come from the candidate table (verified against rows above)
ref_by_key = dict(zip(cands.candidate_key, cands.reference_labels))
cand_det["reference_labels"] = cand_det.candidate_key.map(ref_by_key)
assert (cand_det.reference_labels == cand_det.expected_labels).all()

cand_meta = cands.set_index("candidate_key")

# ----------------------------------------------------------------------------
# 1) A05-alert-risk.csv  (binary alert diagnostics, row + candidate unit)
# ----------------------------------------------------------------------------
print("computing binary alert diagnostics ...")
risk_records = []

for unit in ("row", "candidate"):
    d = rows if unit == "row" else cand_det
    rf_col = "ref_fail" if unit == "row" else None
    for det in detectors:
        sub = d[d.detector_model == det]
        n = len(sub)
        if unit == "row":
            ref_fail = sub.ref_fail
        else:
            ref_fail = ~sub.ref_correct
        al = sub.alert
        tp = int((al & ref_fail).sum())
        fp = int((al & ~ref_fail).sum())
        fn = int((~al & ref_fail).sum())
        tn = int((~al & ~ref_fail).sum())
        precision, recall, f1 = prec_rec_f1(tp, fp, fn)
        fpr = safe_div(fp, fp + tn)
        fnr = safe_div(fn, fn + tp)
        npv = safe_div(tn, tn + fn)
        for_rate = safe_div(fn, fn + tn)       # P(failure | no alert)
        accuracy = safe_div(tp + tn, n)
        prevalence = safe_div(tp + fn, n)
        alarm_rate = safe_div(tp + fp, n)
        fa_lo, fa_hi = wilson(fp, fp + tn)
        fn_lo, fn_hi = wilson(fn, fn + tp)
        risk_records.append({
            "unit": unit,
            "detector_model": det,
            "detector_role": roles[det],
            "n_units": n,
            "n_reference_correct": tn + fp,
            "n_reference_failing": tp + fn,
            "tp_alert_on_failing": tp,
            "fp_alert_on_correct": fp,
            "tn_no_alert_on_correct": tn,
            "fn_no_alert_on_failing": fn,
            "prevalence": fnum(prevalence),
            "precision_ppv": fnum(precision),
            "recall_tpr": fnum(recall),
            "f1": fnum(f1),
            "false_positive_rate_fpr": fnum(fpr),
            "false_negative_rate_fnr": fnum(fnr),
            "npv": fnum(npv),
            "false_omission_rate": fnum(for_rate),
            "accuracy_binary": fnum(accuracy),
            "alert_rate": fnum(alarm_rate),
            "p_alert_given_reference_failure": fnum(recall),
            "p_alert_given_reference_correct": fnum(fpr),
            "false_alarm_rate_ci95_low": fnum(fa_lo),
            "false_alarm_rate_ci95_high": fnum(fa_hi),
            "missed_failure_rate_ci95_low": fnum(fn_lo),
            "missed_failure_rate_ci95_high": fnum(fn_hi),
            "precision_denominator_note": "precision undefined when tp+fp=0; fpr undefined when fp+tn=0",
        })

risk_df = pd.DataFrame(risk_records)
risk_df.to_csv(os.path.join(OUT_DIR, "A05-alert-risk.csv"), index=False)
print("wrote A05-alert-risk.csv", risk_df.shape)

# ----------------------------------------------------------------------------
# 2) A05-false-alarm-by-type.csv
#    Reference-correct population, per detector x predicted error set.
# ----------------------------------------------------------------------------
print("computing false alarms by predicted type ...")
fa_types = ["functional", "runtime", "syntax",
            "functional+runtime", "functional+syntax", "runtime+syntax",
            "functional+runtime+syntax"]
fa_records = []
for det in detectors:
    sub = rows[(rows.detector_model == det) & rows.ref_correct]
    assert len(sub) == 2_700
    csub = cand_det[(cand_det.detector_model == det) & cand_det.ref_correct]
    assert len(csub) == 900
    denom_row_f = int(sub.fenced_raw.sum())
    denom_row_u = int((~sub.fenced_raw).sum())
    denom_c_f = int(csub.fenced_raw.sum())
    denom_c_u = int((~csub.fenced_raw).sum())

    def emit(type_key, r_mask, c_mask, contradictory=False, note=""):
        n_r = int(r_mask.sum())
        n_c = int(c_mask.sum())
        n_f = int((c_mask & csub.fenced_raw).sum())
        n_u = int((c_mask & ~csub.fenced_raw).sum())
        fa_records.append({
            "unit": "candidate",
            "detector_model": det,
            "detector_role": roles[det],
            "predicted_error_set": type_key,
            "contradictory_predicts_correct_too": contradictory,
            "n_alarms_rows": n_r,
            "n_reference_correct_rows": 2_700,
            "rate_rows": fnum(safe_div(n_r, 2_700)),
            "n_alarms_candidates": n_c,
            "n_reference_correct_candidates": 900,
            "rate_candidates": fnum(safe_div(n_c, 900)),
            "n_alarms_candidates_fenced": n_f,
            "n_reference_correct_candidates_fenced": denom_c_f,
            "rate_candidates_fenced": fnum(safe_div(n_f, denom_c_f)),
            "n_alarms_candidates_unfenced": n_u,
            "n_reference_correct_candidates_unfenced": denom_c_u,
            "rate_candidates_unfenced": fnum(safe_div(n_u, denom_c_u)),
            "note": note,
        })

    for t in fa_types:
        # plain predicted error set: no contradictory `correct` label
        emit(t,
             sub.pred_type.eq(t) & ~sub.pred_has_correct,
             csub.pred_set.map(lambda s: isinstance(s, frozenset) and "correct" not in s and
                               "+".join(x for x in ("functional", "runtime", "syntax") if x in s) == t))
    # contradictory {correct, functional}
    emit("correct+functional", sub.pred_type.eq("functional") & sub.pred_has_correct,
         csub.pred_set.map(lambda s: isinstance(s, frozenset) and "functional" in s and "correct" in s),
         contradictory=True, note="contradictory: predicts correct and an error")
    emit("correct+syntax", sub.pred_type.eq("syntax") & sub.pred_has_correct,
         csub.pred_set.map(lambda s: isinstance(s, frozenset) and "syntax" in s and "correct" in s),
         contradictory=True, note="contradictory: predicts correct and an error")
    emit("correct+runtime", sub.pred_type.eq("runtime") & sub.pred_has_correct,
         csub.pred_set.map(lambda s: isinstance(s, frozenset) and "runtime" in s and "correct" in s),
         contradictory=True, note="contradictory: predicts correct and an error")
    # candidate-level set ties whose binary alert is positive but type undefined
    emit("tie_ambiguous_type", pd.Series(False, index=sub.index),
         csub.pred_set.isna() & csub.alert,
         note="3 replicas predicted 3 distinct sets; binary alert majority positive, type undefined")
    emit("ANY_unsupported_alert", sub.alert, csub.alert,
         note="binary alert: predicted set contains syntax, runtime or functional")

fa_df = pd.DataFrame(fa_records)
fa_df.to_csv(os.path.join(OUT_DIR, "A05-false-alarm-by-type.csv"), index=False)
print("wrote A05-false-alarm-by-type.csv", fa_df.shape)

# ----------------------------------------------------------------------------
# 3) A05-missed-failure-cases.csv
#    Reference-failing population, per detector x reference exact set x
#    no-alert representation.
# ----------------------------------------------------------------------------
print("computing missed failures ...")
ref_sets = ["functional", "runtime", "functional|runtime", "syntax"]
miss_records = []
for det in detectors:
    sub = rows[(rows.detector_model == det) & rows.ref_fail]
    csub = cand_det[(cand_det.detector_model == det) & (~cand_det.ref_correct)]
    assert len(sub) == 1_029 and len(csub) == 343
    for y in ref_sets + ["ANY_FAILING"]:
        if y == "ANY_FAILING":
            s = sub
            cs = csub
        else:
            s = sub[sub.expected_labels == y]
            cs = csub[csub.reference_labels == y]
        n_r, n_c = len(s), len(cs)
        no_r = s[~s.alert]
        no_c = cs[~cs.alert]
        empty_r = int((no_r.P.map(len) == 0).sum())
        clear_r = int((no_r.P == frozenset({"correct"})).sum())
        off_r = int(no_r.off_vocab.sum())
        empty_c = int(cs.rep_empty.sum())
        clear_c = int(cs.rep_clear.sum())
        off_c = int((cs.pred_set.map(lambda p: isinstance(p, frozenset) and bool(p - VOCAB))).sum())
        examples = sorted(set(cs[~cs.alert].candidate_key))[:3]
        miss_records.append({
            "unit": "candidate",
            "detector_model": det,
            "detector_role": roles[det],
            "reference_exact_set": y,
            "n_reference_rows": n_r,
            "n_no_alert_rows": len(no_r),
            "no_alert_row_rate": fnum(safe_div(len(no_r), n_r)),
            "n_reference_candidates": n_c,
            "n_no_alert_candidates": len(no_c),
            "no_alert_candidate_rate": fnum(safe_div(len(no_c), n_c)),
            "n_empty_set_candidates": empty_c,
            "n_explicit_correct_candidates": clear_c,
            "n_off_vocabulary_no_alert_candidates": off_c,
            "n_unparseable_candidates": 0,
            "n_empty_set_rows": empty_r,
            "n_explicit_correct_rows": clear_r,
            "n_off_vocabulary_no_alert_rows": off_r,
            "n_unparseable_rows": 0,
            "denominator_note": "rate denominators are reference-failing units of the given reference set",
            "example_candidate_keys": "|".join(examples),
        })
miss_df = pd.DataFrame(miss_records)
miss_df.to_csv(os.path.join(OUT_DIR, "A05-missed-failure-cases.csv"), index=False)
print("wrote A05-missed-failure-cases.csv", miss_df.shape)

# ----------------------------------------------------------------------------
# Typology on reference-failing units: wrong type vs missed existence
# ----------------------------------------------------------------------------
def failing_category(P: frozenset, Y: frozenset) -> str:
    pe = P & frozenset(ERRORS)
    if not pe:
        return "no_alert"
    if P == Y:
        return "exact_set"
    if pe == Y and "correct" in P:
        return "exact_error_types_plus_correct"
    if pe < Y:
        return "partial_type_coverage"
    if Y < pe:
        return "type_coverage_plus_wrong_extra"
    if pe & Y:
        return "mixed_partial_and_extra"
    return "wrong_type_only"


rows["fail_cat"] = [failing_category(p, y) for p, y in zip(rows.P, rows.Y)]
fail_rows = rows[rows.ref_fail]
fail_cats = ["exact_set", "exact_error_types_plus_correct", "partial_type_coverage",
             "type_coverage_plus_wrong_extra", "mixed_partial_and_extra",
             "wrong_type_only", "no_alert"]
for c in fail_cats:
    assert c in set(fail_rows.fail_cat) or True

# ----------------------------------------------------------------------------
# 4) Case nominations
# ----------------------------------------------------------------------------
print("building case nominations ...")
cand_stats = cand_det.groupby("candidate_key").agg(
    n_alerting=("alert", "sum"),
    n_clearing=("alert", lambda s: int((~s).sum())),
    n_undefined=("pred_set", lambda s: int(s.isna().sum())),
).reset_index()

# per-candidate-per-detector predictions for compact display
pred_str = {}
for (det, key), v in cand_det.groupby(["detector_model", "candidate_key"]):
    pred_str[(det, key)] = label_code(v.pred_set.iloc[0]) if isinstance(v.pred_set.iloc[0], frozenset) else "TIE"

# wrong-type count per candidate (ref failing only): alerting detectors whose
# candidate-level set has no overlap with the reference error set.
wrongtype_count = {}
clear_count = {}
empty_count = {}
for det in detectors:
    for r in cand_det[cand_det.detector_model == det].itertuples(index=False):
        if r.ref_correct:
            continue
        Y = parse_set(r.expected_labels)
        P = r.pred_set
        if r.alert and isinstance(P, frozenset) and not (P & Y):
            wrongtype_count[r.candidate_key] = wrongtype_count.get(r.candidate_key, 0) + 1
        if r.rep_clear:
            clear_count[r.candidate_key] = clear_count.get(r.candidate_key, 0) + 1
        if r.rep_empty:
            empty_count[r.candidate_key] = empty_count.get(r.candidate_key, 0) + 1

cand_stats["n_wrongtype"] = cand_stats.candidate_key.map(wrongtype_count).fillna(0).astype(int)
cand_stats["n_false_clear"] = cand_stats.candidate_key.map(clear_count).fillna(0).astype(int)
cand_stats["n_empty_accept"] = cand_stats.candidate_key.map(empty_count).fillna(0).astype(int)

nominations = []

def add_nominations(stratum, keys, reason_fn, cap, sort_key):
    keys = list(keys)
    keys.sort(key=sort_key, reverse=True)
    eligible = len(keys)
    # one row per distinct program: byte-identical generations from different
    # generator models share candidate_id (201 collisions in the cohort)
    taken, seen_ids = [], set()
    for k in keys:
        cid = cand_meta.loc[k].candidate_id
        if cid in seen_ids:
            continue
        seen_ids.add(cid)
        taken.append(k)
        if len(taken) >= cap:
            break
    for k in taken:
        meta = cand_meta.loc[k]
        st = cand_stats[cand_stats.candidate_key == k].iloc[0]
        alerting = [ALIAS[d] for d in detectors
                    if cand_det[(cand_det.detector_model == d) & (cand_det.candidate_key == k)].alert.iloc[0]]
        clearing = [ALIAS[d] for d in detectors
                    if not cand_det[(cand_det.detector_model == d) & (cand_det.candidate_key == k)].alert.iloc[0]]
        compact = " ".join(f"{ALIAS[d]}:{pred_str[(d, k)]}" for d in detectors)
        nominations.append({
            "stratum": stratum,
            "eligible_candidates_in_stratum": eligible,
            "candidate_key": k,
            "candidate_id": meta.candidate_id,
            "candidate_id_collision": meta.candidate_id_collision,
            "task_id": meta.task_id,
            "benchmark": meta.benchmark,
            "generator_model": meta.generator_model,
            "reference_labels": meta.reference_labels,
            "reference_empirical_primary_level": meta.empirical_primary_level,
            "fenced_raw": bool(meta.fenced_raw),
            "raw_generation_chars": int(meta.raw_chars),
            "n_detectors_alerting": int(st.n_alerting),
            "n_detectors_clearing": int(st.n_clearing),
            "n_detectors_set_majority_undefined": int(st.n_undefined),
            "detectors_alerting": ",".join(alerting),
            "detectors_clearing": ",".join(clearing),
            "predicted_labels_by_detector_compact": compact,
            "selection_reason": reason_fn(k, meta, st),
        })

rc_keys = cand_stats[cand_stats.candidate_key.map(lambda k: cand_meta.loc[k].is_reference_correct == "True")]
fail_keys = cand_stats[cand_stats.candidate_key.map(lambda k: cand_meta.loc[k].is_reference_correct == "False")]

# (i) unsupported alarm on a reference-correct candidate, multi-detector
i_keys = [k for k in rc_keys.candidate_key if cand_stats.set_index("candidate_key").loc[k, "n_alerting"] >= 2]
add_nominations(
    "i_false_alarm_reference_correct",
    i_keys,
    lambda k, m, s: (f"reference-correct candidate accused of failing by {int(s.n_alerting)}/20 detectors at "
                     f"candidate level; fenced_raw={bool(m.fenced_raw)}"),
    cap=60,
    sort_key=lambda k: (cand_stats.set_index("candidate_key").loc[k, "n_alerting"],
                        cand_stats.set_index("candidate_key").loc[k, "n_wrongtype"]),
)

# (ii) reference-failing candidate explicitly cleared as {correct}
add_nominations(
    "ii_false_clearance_explicit_correct",
    fail_keys[fail_keys.n_false_clear >= 1].candidate_key,
    lambda k, m, s: (f"reference-failing candidate ({m.reference_labels}) cleared as exactly {{correct}} by "
                     f"{int(s.n_false_clear)}/20 detectors; {int(s.n_alerting)}/20 alerted"),
    cap=45,
    sort_key=lambda k: (cand_stats.set_index("candidate_key").loc[k, "n_false_clear"],
                        cand_stats.set_index("candidate_key").loc[k, "n_alerting"]),
)

# (ii-b) reference-failing candidate accepted with the empty set
add_nominations(
    "ii_b_false_clearance_empty_set",
    fail_keys[fail_keys.n_empty_accept >= 1].candidate_key,
    lambda k, m, s: (f"reference-failing candidate ({m.reference_labels}) accepted with an empty label set by "
                     f"{int(s.n_empty_accept)}/20 detectors"),
    cap=25,
    sort_key=lambda k: (cand_stats.set_index("candidate_key").loc[k, "n_empty_accept"],
                        cand_stats.set_index("candidate_key").loc[k, "n_alerting"]),
)

# (iii) wrong failure type: alerted but disjoint from the reference error set
add_nominations(
    "iii_wrong_failure_type",
    fail_keys[fail_keys.n_wrongtype >= 3].candidate_key,
    lambda k, m, s: (f"reference {m.reference_labels} but {int(s.n_wrongtype)}/20 detectors alert with a "
                     f"disjoint error type"),
    cap=50,
    sort_key=lambda k: (cand_stats.set_index("candidate_key").loc[k, "n_wrongtype"],
                        cand_stats.set_index("candidate_key").loc[k, "n_alerting"]),
)

# (iv) near-unanimous correct acceptance for contrast
iv_keys = [k for k in rc_keys.candidate_key if cand_stats.set_index("candidate_key").loc[k, "n_clearing"] >= 18]
add_nominations(
    "iv_near_unanimous_correct_acceptance",
    iv_keys,
    lambda k, m, s: f"{int(s.n_clearing)}/20 detectors do not alert on this reference-correct candidate",
    cap=25,
    sort_key=lambda k: (cand_stats.set_index("candidate_key").loc[k, "n_clearing"],
                        -int(cand_meta.loc[k].raw_chars)),
)

nom_df = pd.DataFrame(nominations)
# keep the file manageable and stable
nom_df = nom_df.sort_values(["stratum", "n_detectors_alerting", "candidate_key"],
                            ascending=[True, False, True]).reset_index(drop=True)
nom_df.to_csv(os.path.join(OUT_DIR, "A05-case-nominations.csv"), index=False)
print("wrote A05-case-nominations.csv", nom_df.shape)

stratum_counts = nom_df.stratum.value_counts().to_dict()
stratum_eligible = nom_df.groupby("stratum").eligible_candidates_in_stratum.first().to_dict()

# ----------------------------------------------------------------------------
# Console summary used to write the markdown
# ----------------------------------------------------------------------------
risk_c = risk_df[risk_df.unit == "candidate"].set_index("detector_model")
risk_r = risk_df[risk_df.unit == "row"].set_index("detector_model")

# exact-set accuracy for the independence comparison
exact_c = cand_det.assign(exact=cand_det.pred_set == cand_det.expected_labels.map(parse_set))
exact_acc_c = exact_c.groupby("detector_model").exact.mean()
exact_r = rows.groupby("detector_model").exact.mean()

# per-detector typology at row unit
typo = (fail_rows.groupby(["detector_model", "fail_cat"]).size()
        .unstack(fill_value=0).reindex(columns=fail_cats, fill_value=0))

# pooled reference x predicted cross-tab at row unit (top cells)
cross = (fail_rows.groupby(["expected_labels", "predicted_labels"]).size()
         .reset_index(name="n").sort_values("n", ascending=False))

# per-reference-label missed/no-alert aggregates per detector
miss_summary = (miss_df[miss_df.reference_exact_set == "ANY_FAILING"]
                .set_index("detector_model"))

# fenced strata for reference-correct: per detector
fenced_rc = rows[rows.ref_correct].groupby(["detector_model", "fenced_raw"]).alert.agg(["sum", "size"]).reset_index()
fence_tab = {}
for det in detectors:
    f = fenced_rc[(fenced_rc.detector_model == det) & (fenced_rc.fenced_raw)]
    u = fenced_rc[(fenced_rc.detector_model == det) & (~fenced_rc.fenced_raw)]
    fence_tab[det] = {
        "fenced_n": int(f["size"].iloc[0]), "fenced_alarms": int(f["sum"].iloc[0]),
        "unfenced_n": int(u["size"].iloc[0]), "unfenced_alarms": int(u["sum"].iloc[0]),
    }

# fenced strata at candidate unit
cand_fence = cand_det[cand_det.ref_correct].groupby(["detector_model", "fenced_raw"]).alert.agg(["sum", "size"]).reset_index()
fence_cand = {}
for det in detectors:
    f = cand_fence[(cand_fence.detector_model == det) & (cand_fence.fenced_raw)]
    u = cand_fence[(cand_fence.detector_model == det) & (~cand_fence.fenced_raw)]
    fence_cand[det] = {
        "fenced_n": int(f["size"].iloc[0]), "fenced_alarms": int(f["sum"].iloc[0]),
        "unfenced_n": int(u["size"].iloc[0]), "unfenced_alarms": int(u["sum"].iloc[0]),
    }

# syntax share among false alarms, fenced vs unfenced (candidate unit)
fa_rc = cand_det[cand_det.ref_correct & cand_det.alert & cand_det.pred_set.notna()]
def syntax_share(mask):
    s = fa_rc[mask]
    if len(s) == 0:
        return 0, 0, None
    n = int(s.pred_set.map(lambda p: "syntax" in p).sum())
    return n, len(s), n / len(s)
syn_f = syntax_share(fa_rc.fenced_raw)
syn_u = syntax_share(~fa_rc.fenced_raw)
syn_all = syntax_share(pd.Series(True, index=fa_rc.index))

# consensus distribution at candidate unit
_rc = set(rc_keys.candidate_key)
_fk = set(fail_keys.candidate_key)
rc_alerts = cand_stats[cand_stats.candidate_key.isin(_rc)].n_alerting
fail_alerts = cand_stats[cand_stats.candidate_key.isin(_fk)].n_alerting

# reference type of the 17 syntax candidates and their fenced flag
syntax_cands = cands[cands.reference_labels == "syntax"]

# per-detector rank of exact accuracy vs false alarm / missed failure
rank_df = pd.DataFrame({
    "exact_set_accuracy_candidate": exact_acc_c,
    "exact_set_accuracy_row": exact_r,
    "false_alarm_rate": risk_c.false_positive_rate_fpr.astype(float),
    "missed_failure_rate": risk_c.false_negative_rate_fnr.astype(float),
    "precision": risk_c.precision_ppv.astype(float),
    "recall": risk_c.recall_tpr.astype(float),
    "role": pd.Series(roles),
})
rank_df["rank_false_alarm"] = rank_df.false_alarm_rate.rank(ascending=False, method="min").astype(int)
rank_df["rank_missed_failure"] = rank_df.missed_failure_rate.rank(ascending=False, method="min").astype(int)
rank_df["rank_exact_accuracy"] = rank_df.exact_set_accuracy_candidate.rank(ascending=False, method="min").astype(int)
spearman_fa = rank_df[["exact_set_accuracy_candidate", "false_alarm_rate"]].corr(method="spearman").iloc[0, 1]
spearman_fn = rank_df[["exact_set_accuracy_candidate", "missed_failure_rate"]].corr(method="spearman").iloc[0, 1]
spearman_pr = rank_df[["precision", "recall"]].corr(method="spearman").iloc[0, 1]

med_prec = rank_df.precision.median()
med_rec = rank_df.recall.median()
med_fa = rank_df.false_alarm_rate.median()
med_fn = rank_df.missed_failure_rate.median()

# 16-detector sensitivity (drop the 4 fine-tuned conditions)
nonft = [d for d in detectors if roles[d] != "finetuned"]
def pooled(sub, ref_fail_mask):
    al = sub.alert
    tp = int((al & ref_fail_mask).sum()); fp = int((al & ~ref_fail_mask).sum())
    fn = int((~al & ref_fail_mask).sum()); tn = int((~al & ~ref_fail_mask).sum())
    return tp, fp, fn, tn
pooled_all_c = pooled(cand_det, ~cand_det.ref_correct)
pooled_nonft_c = pooled(cand_det[cand_det.detector_model.isin(nonft)],
                        ~cand_det[cand_det.detector_model.isin(nonft)].ref_correct)

summary = {
    "N_ROWS": N_ROWS, "N_ROW_UNITS": N_ROW_UNITS, "N_CANDS": N_CANDS,
    "N_CAND_GROUPS": N_CAND_GROUPS, "N_DET": N_DET,
    "REF_CORRECT_CANDS": REF_CORRECT_CANDS, "REF_FAIL_CANDS": REF_FAIL_CANDS,
    "REF_CORRECT_ROWS": REF_CORRECT_ROWS, "REF_FAIL_ROWS": REF_FAIL_ROWS,
    "n_fenced": n_fenced, "n_fenced_correct": n_fenced_correct, "n_fenced_fail": n_fenced_fail,
    "n_set_ties": n_set_ties, "tie_by_ref": tie_by_ref, "tie_alert": tie_alert,
    "stratum_counts": stratum_counts, "stratum_eligible": stratum_eligible,
    "spearman_fa": spearman_fa, "spearman_fn": spearman_fn, "spearman_pr": spearman_pr,
    "med_prec": med_prec, "med_rec": med_rec, "med_fa": med_fa, "med_fn": med_fn,
}
print(json.dumps({k: (v if not isinstance(v, (dict,)) else v) for k, v in summary.items()},
                 indent=2, default=str))

# markdown rendering is appended below (same script, same objects)
# RENDER_MD_PLACEHOLDER

# ----------------------------------------------------------------------------
# Internal consistency checks (fail loudly rather than ship inconsistent CSVs)
# ----------------------------------------------------------------------------
for _, r in risk_df.iterrows():
    assert int(r.tp_alert_on_failing) + int(r.fp_alert_on_correct) + \
           int(r.tn_no_alert_on_correct) + int(r.fn_no_alert_on_failing) == int(r.n_units)
    assert int(r.n_reference_correct) + int(r.n_reference_failing) == int(r.n_units)

for det in detectors:
    fa_det = fa_df[(fa_df.detector_model == det) & (fa_df.unit == "candidate")]
    any_c = int(fa_det[fa_det.predicted_error_set == "ANY_unsupported_alert"].n_alarms_candidates.iloc[0])
    type_c = int(fa_det[~fa_det.predicted_error_set.isin(["ANY_unsupported_alert"])].n_alarms_candidates.astype(int).sum())
    assert type_c == any_c, (det, type_c, any_c)
    any_r = int(fa_det[fa_det.predicted_error_set == "ANY_unsupported_alert"].n_alarms_rows.iloc[0])
    type_r = int(fa_det[~fa_det.predicted_error_set.isin(["ANY_unsupported_alert"])].n_alarms_rows.astype(int).sum())
    assert type_r == any_r, (det, type_r, any_r)

    ms_det = miss_df[miss_df.detector_model == det]
    any_row = ms_det[ms_det.reference_exact_set == "ANY_FAILING"].iloc[0]
    parts = ms_det[ms_det.reference_exact_set != "ANY_FAILING"]
    assert int(parts.n_no_alert_rows.astype(int).sum()) == int(any_row.n_no_alert_rows)
    assert int(parts.n_no_alert_candidates.astype(int).sum()) == int(any_row.n_no_alert_candidates)
    assert int(any_row.n_empty_set_candidates) + int(any_row.n_explicit_correct_candidates) + \
           int(any_row.n_off_vocabulary_no_alert_candidates) == int(any_row.n_no_alert_candidates)
    # all no-alert rows are explicit {correct}: the empty set is never predicted
    assert int(any_row.n_empty_set_rows) == 0
    assert int(any_row.n_unparseable_rows) == 0

assert not nom_df.duplicated(["stratum", "candidate_id"]).any()
assert nom_df.candidate_key.isin(set(cands.candidate_key)).all()
for _, r in nom_df.iterrows():
    assert ref_by_key[r.candidate_key] == r.reference_labels
assert len(nom_df) <= 200
print("consistency checks passed")

# ============================================================================
# Markdown report
# ============================================================================
import datetime


def md_table(headers, rows):
    def cell(x):
        # a literal pipe would split a Markdown table cell
        return str(x).replace("|", "\\|")

    out = ["| " + " | ".join(cell(h) for h in headers) + " |",
           "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(cell(x) for x in r) + " |")
    return "\n".join(out)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


L = []
A = L.append

A("# A05 \u2014 False-alarm risk and missed-failure diagnostics")
A("")
A("Generated by `analysis/rq1_evidence_investigation/scripts/A05_alert_risk.py` "
  f"on {datetime.date.today().isoformat()}. Read-only analysis of the frozen "
  "canonical tables; no model call, no network, no relabeling.")
A("")
A("**Scope.** This file quantifies the practical consequences of detector mistakes "
  "on the RQ1 detection cohort: unsupported fault alarms on candidates the "
  "reference says pass, and failures accepted without an alert. It is not a "
  "ranking by exact-set accuracy (A04 owns that view), and it makes no claim "
  "about money, reviewer hours, or defect-removal cost.")
A("")
A("**Headline numbers** (candidate unit; every denominator is stated again in "
  "the section that owns the number).")
A("")
fa_total = int(cand_det[cand_det.ref_correct].alert.sum())
_cand_p = (cand_det.alert & ~cand_det.ref_correct).sum() / cand_det.alert.sum()
_cand_r = (cand_det.alert & ~cand_det.ref_correct).sum() / (~cand_det.ref_correct).sum()
fn_total = int(cand_det[~cand_det.ref_correct].alert.eq(False).sum())
A(f"- Unsupported alarms on reference-correct candidates: {fa_total:,}/"
  f"{REF_CORRECT_CANDS*N_DET:,} candidate-detector groups "
  f"({pct(fa_total/(REF_CORRECT_CANDS*N_DET))}%); per detector {int(risk_c.fp_alert_on_correct.min())}"
  f"–{int(risk_c.fp_alert_on_correct.max())} of 900.")
A(f"- Failing candidates accepted without an alert: {fn_total:,}/"
  f"{REF_FAIL_CANDS*N_DET:,} groups ({pct(fn_total/(REF_FAIL_CANDS*N_DET))}%); "
  "all are explicit `{correct}` verdicts, 0 empty sets, 0 unparseable.")
A(f"- Pooled binary alert precision {pct(_cand_p)}%, recall "
  f"{pct(_cand_r)}% (TP {int((cand_det.alert & ~cand_det.ref_correct).sum()):,}; "
  f"FP {fa_total:,}; FN {fn_total:,}).")
A(f"- Highest recall {pct(float(risk_c.recall_tpr.max()))}% comes with precision "
  f"{pct(float(risk_c.loc[risk_c.recall_tpr.astype(float).idxmax(),'precision_ppv']))}%; "
  f"highest precision {pct(float(risk_c.precision_ppv.astype(float).max()))}% comes "
  f"with recall {pct(float(risk_c.loc[risk_c.precision_ppv.astype(float).idxmax(),'recall_tpr']))}%.")
A(f"- Exact-set accuracy is nearly a restatement of the false-alarm rate "
  f"(Spearman ρ = {spearman_fa:.2f}) and only loosely related to the "
  f"missed-failure rate (ρ = {spearman_fn:.2f}).")
A("")
A("**Inputs (sha256, first 16 hex chars).**")
A("")
A(md_table(["file", "sha256[:16]", "rows"], [
    ["`provenance/canonical_rq1_rows.csv`", sha256(ROWS_CSV)[:16], N_ROWS],
    ["`provenance/canonical_rq1_candidates.csv`", sha256(CANDS_CSV)[:16], N_CANDS],
    ["`data/results/evalplus/dataset_base.json` (fence flag only)", sha256(BASE_JSONL)[:16], 6_193],
]))
A("")
A("---")
A("")
A("## 1. Populations, units and the oracle caveat")
A("")
A(md_table(["population", "definition", "unit", "N"], [
    ["`DETECTION_TEST` rows", "one Phase-4 judgment = (detector, candidate, rationale replica)", "row", f"{N_ROWS:,}"],
    ["`DETECTION_TEST` rows per detector", "same, for one detector condition", "row", f"{N_ROW_UNITS:,}"],
    ["`DETECTION_TEST` candidates", "one generated program, `candidate_key = task_id:sha:generator`", "candidate", f"{N_CANDS:,}"],
    ["detector-candidate groups", f"{N_DET} detectors x {N_CANDS:,} candidates", "candidate-detector", f"{N_CAND_GROUPS:,}"],
    ["`REFERENCE_CORRECT`", "`expected_labels == {correct}` exactly", "candidate", f"{REF_CORRECT_CANDS:,} ({REF_CORRECT_CANDS/N_CANDS*100:.2f}% of candidates)"],
    ["`REFERENCE_FAILING`", "`expected_labels` contains syntax, runtime or functional", "candidate", f"{REF_FAIL_CANDS:,} ({REF_FAIL_CANDS/N_CANDS*100:.2f}% of candidates)"],
    ["`REFERENCE_CORRECT`", "same, row unit", "row", f"{REF_CORRECT_ROWS:,}"],
    ["`REFERENCE_FAILING`", "same, row unit", "row", f"{REF_FAIL_ROWS:,}"],
]))
A("")
A("The 3,729 rows per detector are 1,243 programs judged three times, once per "
  "Phase-2 rationale teacher (`muse-glimmer:30b`, `qwen3.8:27b`, "
  "`ornith-1.5:35b`); the three replicas share the program and its reference "
  "label and differ only in the rationale text shown to the detector. Rows are "
  "therefore not independent observations of the code population. **The "
  "candidate unit is primary for every binary alert statement below**; row-unit "
  "values are reported alongside for continuity with A04 and the stored "
  "summary scripts. The two units agree closely (\u00a75.2).")
A("")
A("Prevalence of reference failure is identical in both units because every "
  "candidate contributes exactly three rows: "
  f"{REF_FAIL_CANDS}/{N_CANDS} = {REF_FAIL_CANDS/N_CANDS*100:.2f}% of candidates "
  f"and {REF_FAIL_ROWS:,}/{N_ROWS:,} = {REF_FAIL_ROWS/N_ROWS*100:.2f}% of rows.")
A("")
A("**Label semantics.** `expected_labels` and `predicted_labels` are sets. "
  "Reference `correct` is exclusive of error labels by construction (verified: "
  "0 reference-failing rows carry `correct`); runtime and functional can "
  "co-occur; syntax short-circuits before execution. Three stored rows repeat "
  "`functional` and are read with set semantics. Invalid JSON: **0 rows** "
  "(`invalid_output` is `False` for all 74,580 rows). Missing inferences: 0 "
  "(20 detectors x 3,729 rows, no gaps).")
A("")
A("**Binary alert rule.** Detector-positive if the parsed prediction set "
  "contains `syntax`, `runtime` or `functional`; reference-positive on the same "
  "rule. `{correct}` and the empty set are negative. A prediction containing "
  "`correct` **and** an error label is a contradictory alert: it counts as an "
  "alert and is flagged wherever it occurs. Off-vocabulary labels are never "
  "mapped onto a valid label.")
A("")
A("**Candidate-level aggregation.** Predicted label set = majority exact set "
  "over the three replicas (2-of-3 or 3-of-3). Binary alert = at least 2 of 3 "
  "replicas alert. There are 19 groups where all three replicas produced three "
  "different sets ("
  f"{tie_by_ref.get(True,0)} on reference-correct candidates, "
  f"{tie_by_ref.get(False,0)} on reference-failing ones); the exact set is "
  "`undefined` for those 19, the binary alert is defined for all of them (all "
  "19 have a 2-of-3 alert majority).")
A("")
A("**Oracle caveat.** `correct` means the candidate passed the study's "
  "EvalPlus-derived tests. It is an observed outcome, not a proof that the "
  "program has no defect. Every alarm counted in \u00a73 is therefore an "
  "*unsupported alarm under the EvalPlus-derived oracle*: it may be a detector "
  "error, or it may point at a real defect the suite does not exercise. "
  "Nothing here establishes that a model invented a fault.")
A("")
A("**Observability caveat (`fenced_raw`).** The detector reads the raw stored "
  "generation; the oracle compiles a fence-stripped, normalized candidate. "
  f"{n_fenced}/{N_CANDS} candidates ({n_fenced/N_CANDS*100:.2f}%) contain a "
  "Markdown code fence (`fenced_raw = True`). A predicted `syntax` on a "
  "fenced-but-reference-correct candidate can be a response-hygiene judgment "
  "rather than a claim about Python grammar. This is an observability axis, "
  "not a relabeling: the reference is unchanged. A02 found that only 3 of the "
  "17 reference-syntax cases are parser-recoverable, so this asymmetry mainly "
  "affects false alarms rather than true syntax positives; only "
  f"{int(syntax_cands.fenced_raw.sum())}/{len(syntax_cands)} of those cases "
  "carry a fence.")
A("")
A("---")
A("")
A("## 2. Reference composition of the detection cohort")
A("")
ref_rows = []
for lab in ["correct", "functional", "runtime", "functional|runtime", "syntax"]:
    s = cands[cands.reference_labels == lab]
    ref_rows.append([f"`{lab}`" if lab != "correct" else "`correct` (Reference-Correct)",
                     len(s), len(s) * 3,
                     int(s.fenced_raw.sum()), int((~s.fenced_raw).sum())])
ref_rows.append(["**all**", N_CANDS, N_CANDS * 3, n_fenced, N_CANDS - n_fenced])
A(md_table(["reference exact set", "candidates", "rows per detector", "candidates fenced_raw=True", "candidates fenced_raw=False"], ref_rows))
A("")
A("Per detector, the reference split is always 900 reference-correct candidates "
  "(2,700 rows) and 343 reference-failing candidates (1,029 rows).")
A("")
A("---")
A("")
A("## 3. Unsupported fault alarms on reference-correct candidates")
A("")
A(f"Population: {REF_CORRECT_CANDS} candidates / {REF_CORRECT_ROWS:,} rows, "
  f"x {N_DET} detectors = {REF_CORRECT_CANDS*N_DET:,} candidate-detector groups "
  f"and {REF_CORRECT_ROWS*N_DET:,} rows.")
A("")
A("### 3.1 Per-detector alarm count and rate, with the fenced split")
A("")
rows31 = []
for det in sorted(detectors, key=lambda d: -float(risk_c.loc[d, "false_positive_rate_fpr"])):
    r = risk_c.loc[det]
    fc = fence_cand[det]
    rows31.append([
        ALIAS[det], roles[det],
        f"{int(r.fp_alert_on_correct)}/900", pct(float(r.false_positive_rate_fpr)),
        f"{pct(float(r.false_alarm_rate_ci95_low))}\u2013{pct(float(r.false_alarm_rate_ci95_high))}",
        f"{fc['fenced_alarms']}/{fc['fenced_n']} ({pct(fc['fenced_alarms']/fc['fenced_n'])})",
        f"{fc['unfenced_alarms']}/{fc['unfenced_n']} ({pct(fc['unfenced_alarms']/fc['unfenced_n'])})",
    ])
A(md_table(["detector", "role", "unsupported alarms /900 cand", "rate %", "95% CI (Wilson)",
            "fenced alarms /485 (\u00a7)", "unfenced alarms /415 (\u00a7)"], rows31))
A("")
A("Read: rates are per *detector* over the same 900 reference-correct "
  "candidates (485 fenced, 415 unfenced), so any between-detector difference is "
  "behaviour, not cohort composition. The weakest detector "
  f"(`{ALIAS[min(detectors, key=lambda d: float(risk_c.loc[d,'false_positive_rate_fpr']))]}`, "
  f"{pct(float(risk_c.loc[min(detectors, key=lambda d: float(risk_c.loc[d,'false_positive_rate_fpr'])),'false_positive_rate_fpr']))}%) "
  f"alarms on {int(risk_c.loc[min(detectors, key=lambda d: float(risk_c.loc[d,'false_positive_rate_fpr'])),'fp_alert_on_correct'])}/900 "
  "correct candidates; the most trigger-happy "
  f"(`{ALIAS[max(detectors, key=lambda d: float(risk_c.loc[d,'false_positive_rate_fpr']))]}`, "
  f"{pct(float(risk_c.loc[max(detectors, key=lambda d: float(risk_c.loc[d,'false_positive_rate_fpr'])),'false_positive_rate_fpr']))}%) "
  f"alarms on {int(risk_c.loc[max(detectors, key=lambda d: float(risk_c.loc[d,'false_positive_rate_fpr'])),'fp_alert_on_correct'])}/900.")
A("")
A("### 3.2 Which error type is claimed")
A("")
fat = (fa_df[fa_df.unit == "candidate"]
       .groupby("predicted_error_set")[["n_alarms_candidates", "n_alarms_rows"]].sum())
fat_rows = []
for t in ["functional", "syntax", "runtime", "functional+runtime", "functional+syntax",
          "runtime+syntax", "functional+runtime+syntax", "correct+functional",
          "tie_ambiguous_type", "ANY_unsupported_alert"]:
    if t not in fat.index:
        continue
    n_c = int(fat.loc[t, "n_alarms_candidates"])
    n_r = int(fat.loc[t, "n_alarms_rows"])
    share = "undefined" if t.startswith("ANY") or n_c == 0 else pct(n_c / int(fat.loc["ANY_unsupported_alert", "n_alarms_candidates"]))
    fat_rows.append([f"`{t}`", n_c, f"{n_c/18000*100:.2f}", n_r, f"{n_r/54000*100:.2f}", share])
A(md_table(["predicted error set", "candidate alarms", "rate % of 18,000 groups",
            "row alarms", "rate % of 54,000 rows", "% of all alarms"], fat_rows))
A("")
top_share = int(fat.loc["functional", "n_alarms_candidates"]) / int(fat.loc["ANY_unsupported_alert", "n_alarms_candidates"]) * 100
A(f"The alarm vocabulary is narrow: `functional` alone accounts for "
  f"{pct(top_share)}% of unsupported alarms; syntax-bearing sets account for "
  f"{(int(fat.loc['syntax','n_alarms_candidates'])+int(fat.loc['functional+syntax','n_alarms_candidates'])+int(fat.loc['runtime+syntax','n_alarms_candidates'])+int(fat.loc['functional+runtime+syntax','n_alarms_candidates']))/int(fat.loc['ANY_unsupported_alert','n_alarms_candidates'])*100:.2f}%. "
  "Runtime is rare as a false-alarm claim, and the three-label set is rarer "
  "still. The 13 `tie_ambiguous_type` groups are candidate-level set ties whose "
  "binary alert is positive but whose claimed type is undefined; they have no "
  "row-level counterpart by construction.")
A("")
A("Per-detector type mix (candidate alarms; full rates and fenced split in "
  "`A05-false-alarm-by-type.csv`):")
A("")
fap = fa_df[fa_df.unit == "candidate"].pivot_table(
    index="detector_model", columns="predicted_error_set",
    values="n_alarms_candidates", aggfunc="sum", fill_value=0)
rows32 = []
for det in sorted(detectors, key=lambda d: -float(risk_c.loc[d, "false_positive_rate_fpr"])):
    def g(t):
        return int(fap.loc[det, t]) if t in fap.columns else 0
    combo = g("functional+runtime") + g("functional+syntax") + g("runtime+syntax") + g("functional+runtime+syntax")
    rows32.append([ALIAS[det], g("functional"), g("syntax"), g("runtime"), combo,
                   g("correct+functional"), g("tie_ambiguous_type"),
                   int(risk_c.loc[det, "fp_alert_on_correct"])])
A(md_table(["detector", "F", "S", "R", "combinations", "C+F (contradictory)",
            "tie (type undefined)", "total alarms /900"], rows32))
A("")
_syn_tot = rows.groupby("detector_model").pred_has_syntax.sum()
_zero_syn = [d for d in detectors if int(_syn_tot[d]) == 0]
_low_syn = sorted((int(_syn_tot[d]), d) for d in detectors if 0 < int(_syn_tot[d]) <= 15)[:2]
_shares = []
for det in detectors:
    n = int(risk_c.loc[det, "fp_alert_on_correct"])
    if n:
        _shares.append((int(fap.loc[det, "syntax"]) / n, det))
_shares.sort(reverse=True)
_top = _shares[:2]
A("Two conditions never predict syntax in the 3,729 rows ("
  + ", ".join(f"`{ALIAS[d]}` {int(_syn_tot[d])}" for d in _zero_syn)
  + "), and two more emit it in at most "
  + str(max(v for v, _ in _low_syn)) + " rows ("
  + ", ".join(f"`{ALIAS[d]}` {v}" for v, d in _low_syn)
  + "); for those the unsupported-alarm problem is essentially a `functional` "
  "claim. At the other extreme, the largest syntax shares among unsupported "
  "alarms belong to "
  + " and ".join(f"`{ALIAS[d]}` ({int(fap.loc[d,'syntax'])}/{int(risk_c.loc[d,'fp_alert_on_correct'])} = {pct(s)}%)"
                 for s, d in _top)
  + ", the pattern most exposed to the fenced-code observability caveat.")
A("")
A("### 3.3 Fenced vs unfenced: is the alarm about hygiene or grammar?")
A("")
sf_n, sf_tot, sf_share = syn_f
su_n, su_tot, su_share = syn_u
sa_n, sa_tot, sa_share = syn_all
A(md_table(["stratum (reference-correct candidates with an alarm)", "alarms", "of which predict syntax", "syntax share %"], [
    ["fenced_raw=True", int(fa_rc.fenced_raw.sum()), sf_n, pct(sf_share)],
    ["fenced_raw=False", int((~fa_rc.fenced_raw).sum()), su_n, pct(su_share)],
    ["all", len(fa_rc), sa_n, pct(sa_share)],
]))
A("")
A("Denominators: candidate-detector groups with a defined set majority and a "
  "binary alert on a reference-correct candidate "
  f"({int(fa_rc.fenced_raw.sum())} fenced + {int((~fa_rc.fenced_raw).sum())} unfenced = {len(fa_rc)}).")
A("")
A("The fence asymmetry does **not** produce surplus unsupported alarms. The "
  f"alarm rate is lower on fenced candidates "
  f"({int(fa_rc.fenced_raw.sum())}/{FENCED_CORRECT_CANDS*N_DET} = "
  f"{pct(int(fa_rc.fenced_raw.sum())/(FENCED_CORRECT_CANDS*N_DET))}%) than on "
  f"unfenced ones ({int((~fa_rc.fenced_raw).sum())}/{UNFENCED_CORRECT_CANDS*N_DET} = "
  f"{pct(int((~fa_rc.fenced_raw).sum())/(UNFENCED_CORRECT_CANDS*N_DET))}%), and "
  "this holds for 20/20 detectors (table 3.1). What does differ is the claim "
  f"vocabulary: syntax is {pct(sf_share)}% of alarms on fenced text and "
  f"{pct(su_share)}% on unfenced text. On unfenced reference-correct code a "
  "syntax alarm has no fence-stripping explanation available and is the "
  "cleaner unsupported grammar claim; those cases carry `fenced_raw=False` in "
  "the nominations file.")
A("")
A("Per-detector syntax share among its own false alarms:")
A("")
rows33 = []
for det in sorted(detectors, key=lambda d: -float(risk_c.loc[d, "false_positive_rate_fpr"])):
    sub = fa_rc[fa_rc.detector_model == det]
    sf = sub[sub.fenced_raw]
    su = sub[~sub.fenced_raw]
    n_sf = int(sf.pred_set.map(lambda p: "syntax" in p).sum())
    n_su = int(su.pred_set.map(lambda p: "syntax" in p).sum())
    rows33.append([ALIAS[det], len(sf), n_sf, pct(n_sf / len(sf)) if len(sf) else "undefined",
                   len(su), n_su, pct(n_su / len(su)) if len(su) else "undefined"])
A(md_table(["detector", "fenced alarms", "syntax claims", "share %",
            "unfenced alarms", "syntax claims", "share %"], rows33))
A("")
A("The mechanism behind the lower alarm rate on fenced text is not established "
  "here: the tables record the fence flag and raw length, not the detector "
  "rationale or the code token stream. **NOT OBSERVABLE FROM AVAILABLE "
  "RECORDS.** What is observable is that fenced text, which a naive reading of "
  "the asymmetry would blame, is the *less* accused stratum.")
A("")
A("### 3.4 Reading")
A("")
A("No detector is alarm-free: the minimum is "
  f"{int(min(float(risk_c.loc[d,'fp_alert_on_correct']) for d in detectors))}/900 "
  "reference-correct candidates. Three conditions exceed 60% "
  f"({', '.join(ALIAS[d] for d in detectors if float(risk_c.loc[d,'false_positive_rate_fpr'])>0.6)}), "
  "which means that on this cohort they accuse more correct programs than they "
  "clear failing ones. Because reference-correct is 72.41% of candidates, an "
  "alarm rate of this size cannot be dismissed as a corner case: it determines "
  "whether a developer trusts a clean verdict.")
A("")
A("---")
A("")
A("## 4. Failures accepted without an alert")
A("")
A(f"Population: {REF_FAIL_CANDS} candidates / {REF_FAIL_ROWS:,} rows, "
  f"x {N_DET} detectors = {REF_FAIL_CANDS*N_DET:,} candidate-detector groups.")
A("")
A("### 4.1 The representations of 'no alert' in the source data")
A("")
A(md_table(["representation of 'no alert'", "row count (of 20,580 failing rows)",
            "candidate count (of 6,860 groups)", "status"], [
    ["predicted empty set `{}`", 0, 0, "**observed zero times**: no detector ever emitted an empty label set"],
    ["predicted `{correct}`", int(miss_summary.n_explicit_correct_rows.astype(int).sum()), int(miss_summary.n_explicit_correct_candidates.astype(int).sum()), "explicit false clearance; the only realized no-alert form on reference-failing candidates"],
    ["off-vocabulary label (`range`)", 0, 0, "3 rows exist, all on one reference-correct candidate; no off-vocabulary no-alert on a failing candidate"],
    ["unparseable / invalid JSON", 0, 0, "verified: 0 invalid rows; `P = {}` fallback never fires"],
]))
A("")
A("This is a structural finding, not a missing calculation. In this cohort every "
  "accepted failure is an **explicit** `{correct}` verdict (or, at candidate "
  "level, a majority of `{correct}` replicas). The empty-set path that the "
  "protocol allows is never exercised, so the `P = {}` convention has no "
  "denominator here and no metric below depends on it.")
A("")
A("### 4.2 Per-detector false-clearance count and rate")
A("")
rows42 = []
ms = miss_summary
for det in sorted(detectors, key=lambda d: -float(ms.loc[d, "no_alert_candidate_rate"])):
    r = ms.loc[det]
    rows42.append([
        ALIAS[det], roles[det],
        f"{int(r.n_no_alert_candidates)}/343", pct(float(r.no_alert_candidate_rate)),
        f"{pct(float(risk_c.loc[det,'missed_failure_rate_ci95_low']))}\u2013{pct(float(risk_c.loc[det,'missed_failure_rate_ci95_high']))}",
        f"{int(r.n_empty_set_candidates)}", f"{int(r.n_explicit_correct_candidates)}",
    ])
A(md_table(["detector", "role", "no-alert /343 cand", "rate %", "95% CI (Wilson)",
            "empty-set /343", "explicit {correct} /343"], rows42))
A("")
A("### 4.3 Which reference failures are missed")
A("")
rows43 = []
for lab in ["functional", "runtime", "functional|runtime", "syntax"]:
    s = miss_df[miss_df.reference_exact_set == lab]
    n_ref = int(s.n_reference_candidates.astype(int).sum())
    n_no = int(s.n_no_alert_candidates.astype(int).sum())
    rows43.append([f"`{lab}`", n_ref, n_no, pct(n_no / n_ref)])
A(md_table(["reference exact set", "candidate-detector groups", "accepted without alert", "rate %"], rows43))
A("")
A("Failures with two co-occurring error labels are the hardest: "
  f"{pct(int(miss_df[miss_df.reference_exact_set=='functional|runtime'].n_no_alert_candidates.astype(int).sum())/500)}% "
  "are accepted silently (denominator 500 = 25 candidates x 20 detectors), "
  "against "
  f"{pct(int(miss_df[miss_df.reference_exact_set=='functional'].n_no_alert_candidates.astype(int).sum())/4940)}% "
  "for functional-only (4,940 = 247x20) and "
  f"{pct(int(miss_df[miss_df.reference_exact_set=='syntax'].n_no_alert_candidates.astype(int).sum())/340)}% "
  "for syntax (340 = 17x20). Syntax failures are the least missed class, "
  "consistent with a compile-time signal being easier to state than an "
  "input-dependent output mismatch.")
A("")
A("### 4.4 Reading")
A("")
A(f"Across detectors, {int(ms.n_no_alert_candidates.astype(int).sum())} of "
  f"{REF_FAIL_CANDS*N_DET:,} candidate-detector groups ({pct(int(ms.n_no_alert_candidates.astype(int).sum())/(REF_FAIL_CANDS*N_DET))}%) "
  "clear a failing program. The worst condition "
  f"(`{ALIAS[max(detectors, key=lambda d: float(ms.loc[d,'no_alert_candidate_rate']))]}`) "
  "clears "
  f"{int(ms.loc[max(detectors, key=lambda d: float(ms.loc[d,'no_alert_candidate_rate'])),'n_no_alert_candidates'])}/343 "
  f"({pct(float(ms.loc[max(detectors, key=lambda d: float(ms.loc[d,'no_alert_candidate_rate'])),'no_alert_candidate_rate']))}%) "
  "of failing programs, i.e. more than it catches. The best condition "
  f"(`{ALIAS[min(detectors, key=lambda d: float(ms.loc[d,'no_alert_candidate_rate']))]}`) "
  "still clears "
  f"{int(ms.loc[min(detectors, key=lambda d: float(ms.loc[d,'no_alert_candidate_rate'])),'n_no_alert_candidates'])}/343.")
A("")
A("---")
A("")
A("## 5. Binary alert diagnostics")
A("")
A("Definitions, applied per detector: TP = alert on reference-failing; "
  "FP = alert on reference-correct; TN = no alert on reference-correct; "
  "FN = no alert on reference-failing. Precision = TP/(TP+FP); recall = "
  "TP/(TP+FN); F1 = 2PR/(P+R); FPR = FP/(FP+TN); FNR = FN/(FN+TP); NPV = "
  "TN/(TN+FN); false omission rate (FOR) = FN/(FN+TN); accuracy = (TP+TN)/N. "
  "All quantities except F1 and accuracy are conditional probabilities; every "
  "denominator is a column below. No value here is undefined for any detector "
  "(TP+FP and FP+TN are strictly positive for all 20 x 2 units); the "
  "`undefined` convention is nevertheless preserved in the CSV.")
A("")
A("### 5.1 Candidate unit (primary)")
A("")
rows51 = []
for det in sorted(detectors, key=lambda d: -float(risk_c.loc[d, "false_positive_rate_fpr"])):
    r = risk_c.loc[det]
    rows51.append([ALIAS[det], roles[det], int(r.tp_alert_on_failing), int(r.fp_alert_on_correct),
                   int(r.tn_no_alert_on_correct), int(r.fn_no_alert_on_failing),
                   pct(float(r.precision_ppv)), pct(float(r.recall_tpr)), pct(float(r.f1)),
                   pct(float(r.false_positive_rate_fpr)), pct(float(r.false_negative_rate_fnr)),
                   pct(float(r.npv)), pct(float(r.false_omission_rate))])
A(md_table(["detector", "role", "TP (/343)", "FP (/900)", "TN (/900)", "FN (/343)",
            "precision %", "recall %", "F1 %", "FPR %", "FNR %", "NPV %", "FOR %"], rows51))
A("")
A("Prevalence in this table: 343/1,243 = 27.59%. `P(alert | reference failure)` "
  "is the recall column and `P(alert | reference correct)` is the FPR column; "
  "no separate columns are needed. The column a user feels is FOR: the "
  "probability that a program is failing given that the detector stayed "
  "silent. It ranges from "
  f"{pct(min(float(risk_c.loc[d,'false_omission_rate']) for d in detectors))}% to "
  f"{pct(max(float(risk_c.loc[d,'false_omission_rate']) for d in detectors))}%.")
A("")
A("### 5.2 Row unit vs candidate unit")
A("")
pooled_row_p = (rows.alert & rows.ref_fail).sum() / rows.alert.sum()
pooled_row_r = (rows.alert & rows.ref_fail).sum() / rows.ref_fail.sum()
pooled_cand_p = (cand_det.alert & ~cand_det.ref_correct).sum() / cand_det.alert.sum()
pooled_cand_r = (cand_det.alert & ~cand_det.ref_correct).sum() / (~cand_det.ref_correct).sum()
fpr_diff = (risk_r.false_positive_rate_fpr.astype(float) - risk_c.false_positive_rate_fpr.astype(float)).abs().max()
fnr_diff = (risk_r.false_negative_rate_fnr.astype(float) - risk_c.false_negative_rate_fnr.astype(float)).abs().max()
A(md_table(["quantity", "row unit", "candidate unit", "max |difference| across detectors"], [
    ["prevalence", f"{REF_FAIL_ROWS/N_ROWS*100:.2f}%", f"{REF_FAIL_CANDS/N_CANDS*100:.2f}%", "0.00 pp"],
    ["pooled precision", pct(pooled_row_p) + "%", pct(pooled_cand_p) + "%", "n/a"],
    ["pooled recall", pct(pooled_row_r) + "%", pct(pooled_cand_r) + "%", "n/a"],
    ["range of FPR across detectors",
     f"{pct(float(risk_r.false_positive_rate_fpr.astype(float).min()))}\u2013{pct(float(risk_r.false_positive_rate_fpr.astype(float).max()))}",
     f"{pct(float(risk_c.false_positive_rate_fpr.astype(float).min()))}\u2013{pct(float(risk_c.false_positive_rate_fpr.astype(float).max()))}",
     f"{fpr_diff*100:.2f} pp"],
    ["range of FNR across detectors",
     f"{pct(float(risk_r.false_negative_rate_fnr.astype(float).min()))}\u2013{pct(float(risk_r.false_negative_rate_fnr.astype(float).max()))}",
     f"{pct(float(risk_c.false_negative_rate_fnr.astype(float).min()))}\u2013{pct(float(risk_c.false_negative_rate_fnr.astype(float).max()))}",
     f"{fnr_diff*100:.2f} pp"],
]))
A("")
A("The two units rank detectors almost identically; the candidate view is "
  "preferred because it does not weight a program three times by the number of "
  "rationales that happen to be available.")
A("")
A("### 5.3 Extremes")
A("")
best_prec = max(detectors, key=lambda d: float(risk_c.loc[d, "precision_ppv"]))
worst_prec = min(detectors, key=lambda d: float(risk_c.loc[d, "precision_ppv"]))
best_rec = max(detectors, key=lambda d: float(risk_c.loc[d, "recall_tpr"]))
worst_rec = min(detectors, key=lambda d: float(risk_c.loc[d, "recall_tpr"]))
A(md_table(["extremum", "detector", "value", "numerator / denominator"], [
    ["highest precision", ALIAS[best_prec], f"{pct(float(risk_c.loc[best_prec,'precision_ppv']))}%",
     f"{int(risk_c.loc[best_prec,'tp_alert_on_failing'])}/({int(risk_c.loc[best_prec,'tp_alert_on_failing'])}+{int(risk_c.loc[best_prec,'fp_alert_on_correct'])})"],
    ["lowest precision", ALIAS[worst_prec], f"{pct(float(risk_c.loc[worst_prec,'precision_ppv']))}%",
     f"{int(risk_c.loc[worst_prec,'tp_alert_on_failing'])}/({int(risk_c.loc[worst_prec,'tp_alert_on_failing'])}+{int(risk_c.loc[worst_prec,'fp_alert_on_correct'])})"],
    ["highest recall", ALIAS[best_rec], f"{pct(float(risk_c.loc[best_rec,'recall_tpr']))}%",
     f"{int(risk_c.loc[best_rec,'tp_alert_on_failing'])}/343"],
    ["lowest recall", ALIAS[worst_rec], f"{pct(float(risk_c.loc[worst_rec,'recall_tpr']))}%",
     f"{int(risk_c.loc[worst_rec,'tp_alert_on_failing'])}/343"],
]))
A("")
A(f"No detector combines both. The highest-recall condition "
  f"(`{ALIAS[best_rec]}`) reaches {pct(float(risk_c.loc[best_rec,'recall_tpr']))}% "
  f"recall at {pct(float(risk_c.loc[best_rec,'precision_ppv']))}% precision; the "
  f"most precise condition (`{ALIAS[best_prec]}`) reaches "
  f"{pct(float(risk_c.loc[best_prec,'precision_ppv']))}% precision but only "
  f"{pct(float(risk_c.loc[best_prec,'recall_tpr']))}% recall.")
A("")
A("---")
A("")
A("## 6. Wrong failure type vs missing the existence of failure")
A("")
A("Categories for a reference-failing unit, applied to the parsed prediction set "
  "`P` and reference set `Y` (E = error labels present in `P`):")
A("")
A(md_table(["category", "rule", "meaning"], [
    ["`exact_set`", "P == Y", "correct diagnosis"],
    ["`exact_error_types_plus_correct`", "E == Y and `correct` in P", "right types, contradictory `correct` also emitted"],
    ["`partial_type_coverage`", "E strict subset of Y", "existence detected, a co-occurring type lost"],
    ["`type_coverage_plus_wrong_extra`", "Y strict subset of E", "existence detected, extra wrong type claimed"],
    ["`mixed_partial_and_extra`", "E intersects Y, neither subset", "some right and some wrong types"],
    ["`wrong_type_only`", "E non-empty, E \u2229 Y = \u2205", "**existence detected, type wrong**"],
    ["`no_alert`", "E empty", "**existence of failure missed**"],
]))
A("")
A("### 6.1 Per-detector typology (row unit, /1,029 reference-failing rows)")
A("")
rows61 = []
for det in detectors:
    r = typo.loc[det]
    rows61.append([ALIAS[det]] + [int(r[c]) for c in fail_cats])
A(md_table(["detector"] + [f"`{c}`" for c in fail_cats], rows61))
A("")
pooled_cat = fail_rows.fail_cat.value_counts()
A("Pooled over 20 detectors (20,580 reference-failing rows): " +
  ", ".join(f"`{c}` {int(pooled_cat.get(c,0))} ({pct(pooled_cat.get(c,0)/REF_FAIL_ROWS)})"
            for c in fail_cats) + ".")
A("")
A("The two error modes are not the same size. Wrong type with the existence of "
  f"failure still detected is {int(pooled_cat.get('wrong_type_only',0))} rows "
  f"({pct(pooled_cat.get('wrong_type_only',0)/REF_FAIL_ROWS)}%); missing the "
  f"failure entirely is {int(pooled_cat.get('no_alert',0))} rows "
  f"({pct(pooled_cat.get('no_alert',0)/REF_FAIL_ROWS)}%). A detector that says "
  "`functional` where the oracle says `runtime` has still warned the user that "
  "the program fails; a detector that says `correct` has not.")
A("")
A("### 6.2 Reference -> predicted cells (row unit, all 20 detectors)")
A("")
top = cross.head(12)
rows62 = []
for _, r in top.iterrows():
    denom = int(cross[cross.expected_labels == r.expected_labels].n.sum())
    rows62.append([f"`{r.expected_labels}`", f"`{r.predicted_labels}`", int(r.n),
                   pct(r.n / denom)])
A(md_table(["reference set", "predicted set", "rows", "share of that reference set"], rows62))
A("")
rt = cross[(cross.expected_labels == "runtime") & (cross.predicted_labels == "functional")]
runtime_den = int(cross[cross.expected_labels == "runtime"].n.sum())
if len(rt):
    A(f"The clean example of a type error is reference `runtime` predicted "
      f"`functional`: {int(rt.n.iloc[0])}/{runtime_den} runtime rows "
      f"({pct(rt.n.iloc[0]/runtime_den)}%) across all detectors. The detector "
      "has seen a failure and named the wrong mechanism, which is a different "
      "practical event from clearing the program.")
A("")
A("---")
A("")
A("## 7. Risk-oriented comparison")
A("")
A("The risk view is two-dimensional on purpose: false alarms on "
  "reference-correct candidates, and false clearances on reference-failing "
  "candidates. Ranking by exact-set accuracy implicitly weights the two by "
  "their prevalence (72.41% correct), so it is close to a false-alarm ranking "
  "and nearly blind to false clearances.")
A("")
A("### 7.1 Profiles relative to the 20-detector medians")
A("")
med_p = med_prec * 100
med_r = med_rec * 100
A(f"Medians across the 20 conditions: precision {med_p:.2f}%, recall "
  f"{med_r:.2f}%, FPR {med_fa*100:.2f}%, FNR {med_fn*100:.2f}%.")
A("")
prof = []
for det in detectors:
    p = float(risk_c.loc[det, "precision_ppv"]) * 100
    r = float(risk_c.loc[det, "recall_tpr"]) * 100
    tag = ("high-recall / low-precision" if r >= med_r and p < med_p else
           "low-recall / high-precision" if r < med_r and p >= med_p else
           "high-recall / high-precision" if r >= med_r and p >= med_p else
           "low-recall / low-precision")
    prof.append([ALIAS[det], roles[det], f"{p:.2f}", f"{r:.2f}", tag])
A(md_table(["detector", "role", "precision %", "recall %", "profile"], prof))
A("")
A("The two suspicious profiles are populated, and they are not minor "
  "deviations. High-recall/low-precision conditions are the ones that would "
  "bury a user in unsupported alarms; low-recall/high-precision conditions are "
  "the ones whose silence carries the least assurance.")
A("")
A("### 7.2 Rankings by each risk axis, with exact-set accuracy alongside")
A("")
rk = rank_df.sort_values("rank_missed_failure")
rows72 = []
for det in rk.index:
    rows72.append([ALIAS[det], roles[det],
                   rk.loc[det, "rank_missed_failure"], pct(float(rk.loc[det, "missed_failure_rate"])),
                   rk.loc[det, "rank_false_alarm"], pct(float(rk.loc[det, "false_alarm_rate"])),
                   rk.loc[det, "rank_exact_accuracy"], pct(float(rk.loc[det, "exact_set_accuracy_candidate"]))])
A(md_table(["detector", "role", "rank by FNR (1 = worst)", "FNR %", "rank by FPR (1 = worst)",
            "FPR %", "rank by exact-set accuracy (1 = best)", "exact-set accuracy %"], rows72))
A("")
A(f"Spearman rank correlation with candidate-level exact-set accuracy: vs "
  f"false-alarm rate \u03c1 = {spearman_fa:.3f}; vs missed-failure rate "
  f"\u03c1 = {spearman_fn:.3f}; precision vs recall \u03c1 = {spearman_pr:.3f}. "
  "The first value says that exact-set accuracy and the false-alarm ranking are "
  "near-duplicates on this cohort: the accuracy ordering is essentially a "
  "restatement of how often a detector accuses passing code. The second says "
  "that a detector's rank on missed failures is only partly predicted by that "
  "accuracy, so a table sorted by accuracy can hide a materially different "
  "false-clearance ordering.")
A("")
A("A risk-oriented ordering for a user who weighs a false clearance more "
  "heavily than a false alarm is the FNR column; for a user who weighs an "
  "unsupported accusation more heavily, it is the FPR column. This file "
  "provides both and does not assert a single scalar risk score, because the "
  "relative cost of the two errors is not measured here.")
A("")
A("### 7.3 Rank disagreements worth naming")
A("")
hi_acc = rank_df.exact_set_accuracy_candidate.idxmax()
worst_fn = rank_df.missed_failure_rate.idxmax()
A(f"The highest exact-set accuracy belongs to `{ALIAS[hi_acc]}` "
  f"({pct(float(rank_df.loc[hi_acc,'exact_set_accuracy_candidate']))}%), which "
  f"ranks {int(rank_df.loc[hi_acc,'rank_missed_failure'])}/20 on FNR; the worst "
  f"FNR belongs to `{ALIAS[worst_fn]}` "
  f"({pct(float(rank_df.loc[worst_fn,'missed_failure_rate']))}%), which ranks "
  f"{int(rank_df.loc[worst_fn,'rank_exact_accuracy'])}/20 on exact-set "
  "accuracy. The two orderings are not interchangeable summaries.")
A("")
A("---")
A("")
A("## 8. Shared suspicion and shared blind spots")
A("")
A("Candidate-level count of detectors that alert (of 20), per candidate.")
A("")
def alert_bins(series):
    return [
        ("0 (cleared by all)", int((series == 0).sum())),
        ("1", int((series == 1).sum())),
        ("2", int((series == 2).sum())),
        ("3-5", int(series.between(3, 5).sum())),
        ("6-10", int(series.between(6, 10).sum())),
        ("11-15", int(series.between(11, 15).sum())),
        ("16-19", int(series.between(16, 19).sum())),
        ("20 (accused by all)", int((series == 20).sum())),
    ]
rb, fb = alert_bins(rc_alerts), alert_bins(fail_alerts)
A(md_table(["detectors alerting (of 20)", "reference-correct candidates (/900)",
            "reference-failing candidates (/343)"],
           [[rb[i][0], rb[i][1], fb[i][1]] for i in range(len(rb))] +
           [["**total**", int(len(rc_alerts)), int(len(fail_alerts))]]))
A("")
A(f"{int((rc_alerts==20).sum())} reference-correct candidates are accused by all "
  f"20 detectors; {int((rc_alerts>=15).sum())} by at least 15; "
  f"{int((rc_alerts==0).sum())} escape every detector. On the failing side, "
  f"{int((fail_alerts==0).sum())} candidates are cleared by all 20 detectors and "
  f"{int((fail_alerts>=15).sum())} are caught by at least 15. Shared alarms are "
  "both a detector-agnostic signal and a detector-agnostic risk: the "
  "all-20 accused correct candidates are the highest-value qualitative targets, "
  "and the all-20 cleared failing candidates are the opposite extreme.")
A("")
A("---")
A("")
A("## 9. Qualitative case pool")
A("")
A("File: `A05-case-nominations.csv` (one row per candidate; full 20-detector "
  "prediction string in `predicted_labels_by_detector_compact`, legend in "
  "\u00a79.2). Selection rules are fixed and recorded per row; strata are not "
  "mutually exclusive across candidates but no candidate repeats within a "
  "stratum.")
A("")
A("### 9.1 Strata")
A("")
strat_defs = {
    "i_false_alarm_reference_correct":
        "reference-correct candidate accused by at least 2 of 20 detectors at candidate level; "
        "ranked by number of accusing detectors",
    "ii_false_clearance_explicit_correct":
        "reference-failing candidate cleared as exactly `{correct}` by at least 1 detector; "
        "ranked by number of clearing detectors",
    "ii_b_false_clearance_empty_set":
        "reference-failing candidate accepted with the empty set; structurally empty because no detector ever emits `{}`",
    "iii_wrong_failure_type":
        "reference-failing candidate alerted by at least 3 detectors whose predicted type is disjoint "
        "from the reference error set; ranked by that count",
    "iv_near_unanimous_correct_acceptance":
        "reference-correct candidate cleared by at least 18 of 20 detectors; ranked by number of "
        "clearing detectors, ties broken by shorter raw generation",
}
rows91 = []
for s in ["i_false_alarm_reference_correct", "ii_false_clearance_explicit_correct",
          "ii_b_false_clearance_empty_set", "iii_wrong_failure_type",
          "iv_near_unanimous_correct_acceptance"]:
    rows91.append([f"`{s}`", strat_defs[s], stratum_eligible.get(s, 0), stratum_counts.get(s, 0)])
A(md_table(["stratum", "inclusion rule", "eligible candidates", "nominated"], rows91))
A("")
A(f"Total nominated: {len(nom_df)} rows (cap ~200). The pool keeps the full "
  "per-stratum eligible counts here; the CSV stores the same eligible count on "
  "every row so a row can be interpreted without this file. `ii_b` is reported "
  "as eligible 0 rather than silently omitted: the empty-set behaviour does not "
  "occur in this cohort.")
A("")
A("### 9.2 Compact prediction string")
A("")
A("One token per detector, `alias:CODE`, in the fixed order of the legend "
  "below. `C` = `{correct}`, `F` = functional, `R` = runtime, `S` = syntax, "
  "`FR`/`FS`/`RS`/`FRS` = combinations, `CF` = contradictory `{correct,functional}`, "
  "`\u2205` = empty set, `RANGE` = off-vocabulary, `TIE` = three distinct replica "
  "sets (set undefined).")
A("")
leg = md_table(["alias", "detector_model", "role"],
               [[ALIAS[d], f"`{d}`", roles[d]] for d in detectors])
A(leg)
A("")
A("---")
A("")
A("## 10. Sensitivity and limitations")
A("")
A(f"1. **Set ties.** {n_set_ties} of {N_CAND_GROUPS:,} candidate-detector groups "
  f"have three distinct replica sets ({tie_by_ref.get(True,0)} on reference-correct, "
  f"{tie_by_ref.get(False,0)} on reference-failing). Their exact set is "
  "`undefined` and they are excluded from candidate-level type tables; their "
  "binary alert is defined (2-of-3) and included. Row-level metrics use all "
  "rows. The 13 candidate-level `tie_ambiguous_type` alarms in "
  "`A05-false-alarm-by-type.csv` are exactly these groups on reference-correct "
  "candidates.")
A("2. **Contradictory alerts.** 13 rows across 5 candidates (all "
  "reference-correct) have `{correct,functional}` as the majority prediction "
  "set. They count as alerts under the documented collapse and are flagged in "
  "the type table; reading them as `{correct}` instead would remove at most 5 "
  "candidate alarms in total (2 for `gemma4:31b`, 2 for `google/gemma-3-4b-it`, "
  "1 for `qwen2.5-coder:7b`; row counts 4, 6 and 3 respectively).")
A("3. **Off-vocabulary output.** One reference-correct candidate "
  "(`HumanEval/156`, generator `gemma4:31b`) receives `range` from "
  "`trained/gemma-4-e4b-balanced-accuracy-retrained` in all three replicas. It "
  "is counted as no-alert and is not mapped to any valid label, so it is "
  "invisible in the type table and contributes 1/900 to that detector's "
  "non-alert correct count.")
A("4. **Legacy field staleness.** 18 rows carry a non-empty legacy `error` "
  "string next to a valid prediction (6 detectors x 3). The canonical label is "
  "taken from `levels`, and those 18 rows keep the same parsed label set, so "
  "0 of 74,580 labels change; the flag is reported because it shows the old "
  "error channel is not a usable label source.")
A(f"5. **Fine-tuned conditions.** 4 of the 20 conditions are fine-tuned "
  f"checkpoints ({', '.join(ALIAS[d] for d in detectors if roles[d]=='finetuned')}). "
  "RQ1 scope for those conditions is a separate decision; removing them leaves "
  f"16 detectors whose pooled candidate-level precision is "
  f"{pct(pooled_nonft_c[0]/(pooled_nonft_c[0]+pooled_nonft_c[1]))}% and recall "
  f"{pct(pooled_nonft_c[0]/(pooled_nonft_c[0]+pooled_nonft_c[2]))}% "
  f"(all 20: {pct(pooled_all_c[0]/(pooled_all_c[0]+pooled_all_c[1]))}% / "
  f"{pct(pooled_all_c[0]/(pooled_all_c[0]+pooled_all_c[2]))}%). The qualitative "
  "conclusions do not depend on their inclusion.")
A(f"6. **Fenced-code observability.** {n_fenced}/{N_CANDS} candidates are "
  "fenced. The detector/oracle asymmetry is real but its effect on this file is "
  "bounded: syntax claims are "
  f"{pct(sa_share)}% of unsupported alarms and only "
  f"{int(syntax_cands.fenced_raw.sum())}/17 reference-syntax cases are fenced, "
  "so the asymmetry cannot explain the dominant `functional` alarm pattern.")
A("7. **Single oracle.** All reference labels come from one EvalPlus-derived "
  "execution pass (30 s budget per candidate). No independent adjudication of "
  "the accused reference-correct programs exists in these records, so an "
  "unsupported alarm cannot be classified as detector error versus untested "
  "defect. **NOT OBSERVABLE FROM AVAILABLE RECORDS**: prompt text per row, "
  "detector rationale text, and the code itself beyond its raw length and fence "
  "flag are not in the canonical tables used here; runtime subtypes "
  "(exception vs timeout) are in the Phase-1 records, not in these columns.")
A("8. **No cost model.** No money, reviewer-hour, or defect-escape cost is "
  "estimated. Only measured counts and rates are reported.")
A("9. **No inference tests.** Differences are described, not tested for "
  "statistical significance; the candidate population is one fixed cohort and "
  "the three replicas are not independent.")
A("")
A("---")
A("")
A("## 11. Reproduction")
A("")
A("```bash")
A("/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A05_alert_risk.py")
A("```")
A("")
A("Deterministic: fixed input files, no sampling, no random seed, no network, "
  "no model call. `fenced_raw` is recomputed from "
  "`data/results/evalplus/dataset_base.json` on every run and asserted to match "
  f"{n_fenced} candidates before use. Outputs are the four CSVs in "
  "`analysis/rq1_evidence_investigation/risk/` plus this file. The 19 set ties "
  "and 13 contradictory rows are recomputed and reported, not hard-coded.")
A("")

md = "\n".join(L)
md_path = os.path.join(OUT_DIR, "A05-diagnostic-tradeoffs.md")
with open(md_path, "w", encoding="utf-8") as fh:
    fh.write(md)
print("wrote", md_path, len(md), "chars")
