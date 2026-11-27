#!/usr/bin/env python3
"""A08 - self-detection versus generation (RQ1 evidence investigation, subagent 8).

Reads the FROZEN canonical joins produced by A01 and recomputes, from Phase-4
persisted judgments, each local generator's ability to flag its *own* held-out
erroneous candidates, plus a candidate-matched contrast against other detectors.

Read-only on the repository. Writes only under
``analysis/rq1_evidence_investigation/self_detection/``.

Data contract (verified against the files, not assumed):
  * ``candidate_key`` = task_id:sha1(code):generator_model -> 1,243 test
    candidates (11 local Ollama generators x 113 held-out tasks).
  * ``canonical_rq1_rows.csv`` = 74,580 Phase-4 judgment rows
    = 1,243 candidates x 20 detector conditions x 3 rationale replicas.
  * Each replica carries the SAME detector prompt (system prompt with the task
    description + label definitions, user turn with the code only; see
    ``src/models/base.py::generate_judge``). The three replicas therefore differ
    only through run-to-run nondeterminism, not through different evidence.
  * Reference labels are EvalPlus execution labels carried in
    ``candidates.reference_labels``; they equal ``rows.expected_labels`` for all
    74,580 rows (re-verified in ``check_contract``).

Label semantics: ``correct`` is exclusive with ``syntax``; ``functional`` and
``runtime`` can co-occur. ``any_failure`` = at least one of
{syntax, runtime, functional} predicted. ``exact_match`` = predicted label set
equals reference label set.

Without arguments, writes the five deliverables next to this script's
``../self_detection`` directory. Run:
    /tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A08_self_detection.py
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
INV = ROOT / "analysis" / "rq1_evidence_investigation"
PROV = INV / "provenance"
DEFAULT_OUT = INV / "self_detection"

ERROR_CLASSES = ("functional", "runtime", "syntax")
PRIMARY_LEVELS = ("functional", "runtime", "syntax")
# Detector families used for matched contrasts. "local10" is the closest
# comparison: same backend, same prompt, same corpus, no fine-tuning.
HF_GEMMA = ("google/gemma-3-4b-it", "google/gemma-4-E2B-it", "google/gemma-4-E4B-it")
HOSTED = ("deepseek-v4.1-flash", "mimo-v2.6-flash")
FINETUNED = (
    "trained/gemma-4-e4b-best",
    "trained/gemma-4-e4b-weighted-macro-f1-best",
    "trained/gemma-4-e4b-balanced-macro-f1-best",
    "trained/gemma-4-e4b-balanced-accuracy-retrained",
)
N_REPLICAS = 3
BOOT_REPS = 2000
SEED = 42


# --------------------------------------------------------------------------
# label helpers
# --------------------------------------------------------------------------
def parse_labels(value) -> frozenset[str]:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return frozenset()
    text = str(value).strip()
    if not text:
        return frozenset()
    return frozenset(part.strip().lower() for part in text.split("|") if part.strip())


def any_error(labels: frozenset[str]) -> bool:
    return bool(labels & set(ERROR_CLASSES))


def pct(num: int, den: int) -> str:
    return f"{100.0 * num / den:.1f}" if den else "undefined"


def rate_or_undefined(num: int, den: int):
    return (num / den) if den else "undefined"


def majority_bool(votes) -> bool:
    votes = list(votes)
    return sum(bool(v) for v in votes) * 2 > len(votes)


def bootstrap_ci(values: np.ndarray, clusters: np.ndarray, reps: int = BOOT_REPS,
                 seed: int = SEED) -> tuple[float, float, float]:
    """Task-clustered bootstrap CI for the mean of ``values``.

    Resamples task clusters (dependence unit), not candidates. Returns
    (mean, lo, hi) at 2.5/97.5 percentiles; (nan, nan, nan) when empty.
    """
    if values.size == 0:
        return (float("nan"),) * 3
    uniq = np.unique(clusters)
    if uniq.size < 2:
        return (float(values.mean()), float("nan"), float("nan"))
    index_by_cluster = defaultdict(list)
    for i, c in enumerate(clusters):
        index_by_cluster[c].append(i)
    index_by_cluster = {k: np.asarray(v) for k, v in index_by_cluster.items()}
    rng = np.random.default_rng(seed)
    means = np.empty(reps)
    keys = np.asarray(list(index_by_cluster.keys()), dtype=object)
    for r in range(reps):
        draw = rng.choice(keys, size=keys.size, replace=True)
        idx = np.concatenate([index_by_cluster[k] for k in draw])
        means[r] = values[idx].mean()
    return (float(values.mean()), float(np.percentile(means, 2.5)),
            float(np.percentile(means, 97.5)))


# --------------------------------------------------------------------------
# data loading
# --------------------------------------------------------------------------
def load() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    cand = pd.read_csv(PROV / "canonical_rq1_candidates.csv", dtype={"candidate_sha": str})
    rows = pd.read_csv(PROV / "canonical_rq1_rows.csv", dtype=str)
    for col in ("exact_match", "invalid_output"):
        rows[col] = rows[col].map(lambda v: str(v).strip().lower() == "true")
    rows["rationale_index"] = rows["rationale_index"].astype(int)
    meta = {"candidates": cand, "rows": rows}
    return cand, rows, meta


def check_contract(cand: pd.DataFrame, rows: pd.DataFrame) -> dict:
    """Assertions that the downstream numbers depend on. Abort loudly."""
    report: dict[str, object] = {}
    report["n_candidates"] = int(len(cand))
    report["n_candidate_keys"] = int(cand["candidate_key"].nunique())
    report["n_candidate_ids"] = int(cand["candidate_id"].nunique())
    report["n_generators"] = int(cand["generator_model"].nunique())
    report["n_detectors"] = int(rows["detector_model"].nunique())
    report["n_rows"] = int(len(rows))
    report["rows_per_detector"] = (
        rows.groupby("detector_model").size().unique().tolist()
    )
    report["replicas_per_detector_candidate"] = (
        rows.groupby(["detector_model", "candidate_key"]).size().unique().tolist()
    )
    # reference labels identical between the two canonical artifacts
    ref = cand.set_index("candidate_key")["reference_labels"]
    joined = rows["candidate_key"].map(ref)
    report["rows_with_unjoined_reference"] = int(joined.isna().sum())
    report["rows_reference_ne_expected"] = int((joined.fillna("") != rows["expected_labels"].fillna("")).sum())
    # no invalid outputs and no mimo-v2.5 anywhere in the canonical join
    report["invalid_output_rows"] = int(rows["invalid_output"].sum())
    report["mimo_v25_in_canonical"] = int(
        rows.astype(str).apply(lambda s: s.str.contains("mimo-v2.5", regex=False)).any(axis=1).sum()
    )
    # generators must all be local Ollama ids that also appear as detectors
    gens = sorted(cand["generator_model"].unique())
    dets = sorted(rows["detector_model"].unique())
    report["generators"] = gens
    report["generators_also_detectors"] = sorted(set(gens) & set(dets))
    report["generators_not_detectors"] = sorted(set(gens) - set(dets))
    assert report["n_candidates"] == 1243, report
    assert report["rows_reference_ne_expected"] == 0, report
    assert report["rows_with_unjoined_reference"] == 0, report
    assert report["replicas_per_detector_candidate"] == [3], report
    assert report["invalid_output_rows"] == 0, report
    assert report["mimo_v25_in_canonical"] == 0, report
    assert len(report["generators_not_detectors"]) == 0, report
    return report


def build_judgment_frame(rows: pd.DataFrame, cand: pd.DataFrame) -> pd.DataFrame:
    """One row per (detector, candidate, replica) with parsed label semantics."""
    ref = cand.set_index("candidate_key")["reference_labels"]
    df = rows.copy()
    df["ref_labels"] = df["candidate_key"].map(ref)
    df["ref_set"] = df["ref_labels"].map(parse_labels)
    df["pred_set"] = df["predicted_labels"].map(parse_labels)
    df["ref_any_error"] = df["ref_set"].map(any_error)
    df["pred_any_error"] = df["pred_set"].map(any_error)
    df["ref_correct"] = df["ref_set"].map(lambda s: s == frozenset({"correct"}))
    df["exact_recomputed"] = df.apply(lambda r: r["pred_set"] == r["ref_set"], axis=1)
    df["off_vocab"] = df["pred_set"].map(lambda s: bool(s - {"correct", *ERROR_CLASSES}))
    for cls in ERROR_CLASSES:
        df[f"ref_{cls}"] = df["ref_set"].map(lambda s, c=cls: c in s)
        df[f"pred_{cls}"] = df["pred_set"].map(lambda s, c=cls: c in s)
    # exact_match stored flag must reproduce the parsed comparison
    disagree = int((df["exact_match"] != df["exact_recomputed"]).sum())
    assert disagree == 0, f"stored exact_match disagrees on {disagree} rows"
    return df


def candidate_level_judgments(df: pd.DataFrame) -> pd.DataFrame:
    """Collapse the 3 replicas of each (detector, candidate) to one judgment.

    Per-boolean outcomes use majority of 3 (always defined). Per-class presence
    uses a label vote (present in >= 2 of 3). ``label_set_majority`` is the set
    of labels reaching that vote; it is reported as ambiguous when no label
    reaches 2/3 (three one-vote outcomes), which is the only undefined case.
    """
    keys = ["detector_model", "candidate_key"]
    bool_cols = ["pred_any_error", "exact_recomputed", "pred_functional",
                 "pred_runtime", "pred_syntax"]
    grouped = df.groupby(keys, sort=False)
    out = grouped[bool_cols].sum()
    out = out.rename(columns={c: f"{c}_votes" for c in out.columns})
    out["n_replicas"] = grouped.size()
    for c in bool_cols:
        out[c] = out[f"{c}_votes"] * 2 > out["n_replicas"]
    sets = grouped["pred_set"].apply(lambda s: tuple(s))
    def label_majority(sets_tuple):
        counts = Counter()
        for s in sets_tuple:
            counts.update(s)
        chosen = {lab for lab, n in counts.items() if n * 2 > len(sets_tuple)}
        return frozenset(chosen)
    out["pred_set_majority"] = sets.map(label_majority)
    out["pred_set_ambiguous"] = out["pred_set_majority"].map(len) == 0
    out["n_distinct_pred_sets"] = sets.map(lambda t: len(set(t)))
    ref = df.drop_duplicates("candidate_key").set_index("candidate_key")
    meta_cols = ["generator_model", "task_id", "benchmark", "ref_labels", "ref_set",
                 "ref_any_error", "ref_correct", "ref_functional", "ref_runtime",
                 "ref_syntax"]
    meta = ref[meta_cols]
    out = out.join(meta, on="candidate_key")
    role = df.drop_duplicates("detector_model").set_index("detector_model")["detector_role"]
    out["detector_role"] = out.index.get_level_values("detector_model").map(role)
    out["exact_cand"] = out["exact_recomputed"]
    out["anyfail_cand"] = out["pred_any_error"]
    return out.reset_index()


# --------------------------------------------------------------------------
# main tables
# --------------------------------------------------------------------------
def build_self_detection_table(cand, cl_row, clc, corpus_temp0, pairs) -> pd.DataFrame:
    gen_list = sorted(cand["generator_model"].unique())
    own = {g: cand[(cand["generator_model"] == g)].copy() for g in gen_list}
    records = []
    for g in gen_list:
        cg = own[g]
        n_cand = len(cg)
        n_pass = int(cg["is_reference_correct"].sum())
        own_fail = cg[~cg["is_reference_correct"]]
        own_ok = cg[cg["is_reference_correct"]]
        fail_keys = set(own_fail["candidate_key"])
        ok_keys = set(own_ok["candidate_key"])
        # primary level = mutually exclusive reduction used for the mix
        prim = own_fail["empirical_primary_level"].value_counts().to_dict()
        n_fail = len(own_fail)
        # ---- row-level self judgments (denominator = 3 x n candidates)
        self_rows = cl_row[(cl_row["detector_model"] == g) & (cl_row["generator_model"] == g)]
        sf_rows = self_rows[self_rows["candidate_key"].isin(fail_keys)]
        sc_rows = self_rows[self_rows["candidate_key"].isin(ok_keys)]
        row_exact_num = int(sf_rows["exact_recomputed"].sum())
        row_any_num = int(sf_rows["pred_any_error"].sum())
        rec = {
            "generator_model": g,
            "generation_corpus": "Phase-1 frozen corpus, generation temperature 1.0 (data/results/evalplus/dataset_base.json)",
            "judgment_temperature": 0.0,
            "identities_matched": "exact model id in generator and detector columns; same 11 local Ollama checkpoints",
            "n_test_candidates": n_cand,
            "n_test_tasks": int(cg["task_id"].nunique()),
            "pass_at_1_test_num": n_pass,
            "pass_at_1_test_den": n_cand,
            "pass_at_1_test_rate": round(100.0 * n_pass / n_cand, 1),
            "pass_at_1_corpus563_temp1_num": int(
                pairs.loc[pairs["generator_model"] == g, "pass_corpus_all_temp1"].iloc[0]),
            "pass_at_1_corpus563_temp1_den": 563,
            "pass_at_1_corpus563_temp0_num": int(
                pairs.loc[pairs["generator_model"] == g, "pass_corpus_all_temp0"].iloc[0]),
            "pass_at_1_corpus563_temp0_den": 563,
            "n_own_failures": n_fail,
            "own_fail_syntax_primary_n": int(prim.get("syntax", 0)),
            "own_fail_runtime_primary_n": int(prim.get("runtime", 0)),
            "own_fail_functional_primary_n": int(prim.get("functional", 0)),
            "own_fail_syntax_share": pct(int(prim.get("syntax", 0)), n_fail),
            "own_fail_runtime_share": pct(int(prim.get("runtime", 0)), n_fail),
            "own_fail_functional_share": pct(int(prim.get("functional", 0)), n_fail),
            "own_fail_multilabel_n": int((own_fail["n_reference_labels"] == 2).sum()),
            "own_fail_ref_contains_functional_n": int(own_fail["ref_labels"].map(lambda s: "functional" in parse_labels(s)).sum()),
            "own_fail_ref_contains_runtime_n": int(own_fail["ref_labels"].map(lambda s: "runtime" in parse_labels(s)).sum()),
            "own_fail_ref_contains_syntax_n": int(own_fail["ref_labels"].map(lambda s: "syntax" in parse_labels(s)).sum()),
            # ---- row-level self detection on own failures
            "self_exact_row_num": row_exact_num,
            "self_exact_row_den": len(sf_rows),
            "self_exact_row_rate": pct(row_exact_num, len(sf_rows)),
            "self_anyfail_row_num": row_any_num,
            "self_anyfail_row_den": len(sf_rows),
            "self_anyfail_row_rate": pct(row_any_num, len(sf_rows)),
        }
        # per-class row-level recall, conditioned on the reference containing it
        for cls in ("syntax", "runtime", "functional"):
            sel = sf_rows[sf_rows[f"ref_{cls}"]]
            num, den = int(sel[f"pred_{cls}"].sum()), len(sel)
            rec[f"self_{cls}_recall_row_num"] = num
            rec[f"self_{cls}_recall_row_den"] = den
            rec[f"self_{cls}_recall_row_rate"] = pct(num, den)
        # ---- candidate-level (majority of 3)
        cf = clc[(clc["detector_model"] == g) & (clc["candidate_key"].isin(fail_keys))]
        co = clc[(clc["detector_model"] == g) & (clc["candidate_key"].isin(ok_keys))]
        rec.update({
            "self_exact_cand_num": int(cf["exact_cand"].sum()),
            "self_exact_cand_den": len(cf),
            "self_exact_cand_rate": pct(int(cf["exact_cand"].sum()), len(cf)),
            "self_anyfail_cand_num": int(cf["anyfail_cand"].sum()),
            "self_anyfail_cand_den": len(cf),
            "self_anyfail_cand_rate": pct(int(cf["anyfail_cand"].sum()), len(cf)),
            "self_cand_label_set_ambiguous_n": int(cf["pred_set_ambiguous"].sum()),
        })
        for cls in ("syntax", "runtime", "functional"):
            sel = cf[cf[f"ref_{cls}"]]
            num, den = int(sel[f"pred_{cls}"].sum()), len(sel)
            rec[f"self_{cls}_recall_cand_num"] = num
            rec[f"self_{cls}_recall_cand_den"] = den
            rec[f"self_{cls}_recall_cand_rate"] = pct(num, den)
        # ---- false alarms on the generator's own reference-correct candidates
        fnum, fden = int(co["anyfail_cand"].sum()), len(co)
        rec.update({
            "n_own_correct": len(co),
            "self_falsealarm_cand_num": fnum,
            "self_falsealarm_cand_den": fden,
            "self_falsealarm_cand_rate": pct(fnum, fden),
            "self_falsealarm_row_num": int(sc_rows["pred_any_error"].sum()),
            "self_falsealarm_row_den": len(sc_rows),
            "self_falsealarm_row_rate": pct(int(sc_rows["pred_any_error"].sum()), len(sc_rows)),
        })
        records.append(rec)
    table = pd.DataFrame(records)

    # ---- per-class self-detection (any-failure inside each primary stratum)
    # Primary strata are mutually exclusive: syntax, runtime (incl.
    # functional|runtime), functional. They answer "does the model flag any
    # error when its own failure is of this class", which is the quantity whose
    # mixture drives the overall rate.
    detail = {}
    for g in table["generator_model"]:
        own = cand[(cand["generator_model"] == g) & (~cand["is_reference_correct"])]
        sub = clc[(clc["detector_model"] == g) & (clc["candidate_key"].isin(set(own["candidate_key"])))]
        row = {}
        for cls in PRIMARY_LEVELS:
            keys = set(own.loc[own["empirical_primary_level"] == cls, "candidate_key"])
            sel = sub[sub["candidate_key"].isin(keys)]
            num, den = int(sel["anyfail_cand"].sum()), len(sel)
            rec = table.index[table.generator_model == g][0]
            table.loc[rec, f"self_anyfail_{cls}_primary_num"] = num
            table.loc[rec, f"self_anyfail_{cls}_primary_den"] = den
            table.loc[rec, f"self_anyfail_{cls}_primary_rate"] = pct(num, den)
            row[cls] = (num, den)
        detail[g] = row
    for cls in ("functional", "runtime", "syntax"):
        col = f"self_anyfail_{cls}_primary_rate"
        table[f"rank_self_anyfail_{cls}_primary"] = pd.to_numeric(
            table[col], errors="coerce").rank(ascending=False, method="min").map(
                lambda v: int(v) if v == v else "undefined")

    # ---- alert propensity of the same weights as a detector (bias control)
    for g in table["generator_model"]:
        rec = table.index[table.generator_model == g][0]
        all_j = clc[clc["detector_model"] == g]
        own_any = all_j[all_j["generator_model"] == g]
        foreign = all_j[all_j["generator_model"] != g]
        own_fail = own_any[~own_any["ref_correct"]]
        own_ok = own_any[own_any["ref_correct"]]
        fo_fail = foreign[~foreign["ref_correct"]]
        fo_ok = foreign[foreign["ref_correct"]]
        table.loc[rec, "detector_alert_all_candidates_num"] = int(all_j["anyfail_cand"].sum())
        table.loc[rec, "detector_alert_all_candidates_den"] = len(all_j)
        table.loc[rec, "detector_alert_all_candidates_rate"] = pct(
            int(all_j["anyfail_cand"].sum()), len(all_j))
        table.loc[rec, "detector_alert_foreign_failures_num"] = int(fo_fail["anyfail_cand"].sum())
        table.loc[rec, "detector_alert_foreign_failures_den"] = len(fo_fail)
        table.loc[rec, "detector_alert_foreign_failures_rate"] = pct(
            int(fo_fail["anyfail_cand"].sum()), len(fo_fail))
        table.loc[rec, "detector_falsealarm_foreign_correct_num"] = int(fo_ok["anyfail_cand"].sum())
        table.loc[rec, "detector_falsealarm_foreign_correct_den"] = len(fo_ok)
        table.loc[rec, "detector_falsealarm_foreign_correct_rate"] = pct(
            int(fo_ok["anyfail_cand"].sum()), len(fo_ok))

    # ---- ranking (raw) and direct standardization over functional+runtime
    # Syntax is excluded from standardization because only 3 of 11 generators
    # produced any syntax failure, so a syntax weight cannot be applied to the
    # other 8 without inventing a cell.
    table["self_anyfail_cand_rank"] = pd.to_numeric(
        table["self_anyfail_cand_rate"], errors="coerce").rank(ascending=False, method="min").astype(int)
    pooled = cand[~cand["is_reference_correct"]]["empirical_primary_level"].value_counts()
    w = {k: pooled.get(k, 0) for k in ("functional", "runtime")}
    weights = {k: v / sum(w.values()) for k, v in w.items()}
    std_vals = []
    for g in table["generator_model"]:
        num_f = table.loc[table.generator_model == g, "self_anyfail_functional_primary_num"].iloc[0]
        den_f = table.loc[table.generator_model == g, "self_anyfail_functional_primary_den"].iloc[0]
        num_r = table.loc[table.generator_model == g, "self_anyfail_runtime_primary_num"].iloc[0]
        den_r = table.loc[table.generator_model == g, "self_anyfail_runtime_primary_den"].iloc[0]
        if den_f and den_r:
            std_vals.append(weights["functional"] * (num_f / den_f)
                            + weights["runtime"] * (num_r / den_r))
        else:
            std_vals.append(float("nan"))
    table["self_anyfail_cand_rate_std_funcruntime"] = [
        round(100 * v, 1) if v == v else "undefined" for v in std_vals]
    table["rank_std_funcruntime"] = pd.Series(std_vals).rank(
        ascending=False, method="min").map(lambda v: int(v) if v == v else "undefined")
    table.attrs["std_detail"] = detail
    table.attrs["std_weights"] = {**weights, "syntax": "excluded: 8 of 11 generators have 0 own syntax failures"}
    return table


def build_pairs(cand, clc, corpus_temp0) -> pd.DataFrame:
    """Generator x detector grid: is there an exact identity match?"""
    gens = sorted(cand["generator_model"].unique())
    dets = sorted(clc["detector_model"].unique())
    det_role = clc.drop_duplicates("detector_model").set_index("detector_model")["detector_role"].to_dict()
    pass1 = cand[cand["is_reference_correct"]].groupby("generator_model").size().to_dict()
    pass0 = corpus_temp0[corpus_temp0["is_reference_correct"]].groupby("model").size().to_dict()
    rows = []
    for g in gens:
        gen_cand = cand[cand["generator_model"] == g]
        fail_keys = set(gen_cand[~gen_cand["is_reference_correct"]]["candidate_key"])
        for d in dets:
            same = d == g
            if same:
                classification = "exact_identity_self_pair"
                eligible = True
                reason = ("detector_model equals generator_model for the same local Ollama "
                          "checkpoint; the candidate it judged was generated by those weights")
            elif d in FINETUNED:
                classification = "same_family_different_artifact"
                eligible = False
                reason = ("fine-tuned Gemma 4 E4B artifact, not the generating checkpoint; "
                          "family name does not imply identity")
            elif d in HF_GEMMA:
                classification = "same_family_different_artifact"
                eligible = False
                reason = ("HF Gemma baseline never generated candidates in this corpus; "
                          "no own failures exist")
            elif d in HOSTED:
                classification = "different_model_hosted_detector"
                eligible = False
                reason = ("hosted model judged the local corpus but generated a separate "
                          "temperature-0.0 corpus that detectors never scored")
            else:
                classification = "different_model"
                eligible = False
                reason = "distinct local Ollama checkpoint; not the generator of this candidate"
            rows.append({
                "generator_model": g,
                "generator_role": "local_ollama_generator",
                "generator_corpus": "phase1 frozen temperature-1.0 corpus (dataset_base.json)",
                "detector_model": d,
                "detector_role": det_role[d],
                "is_exact_identity": same,
                "pair_classification": classification,
                "self_detection_eligible": eligible,
                "reason": reason,
                "n_candidates_generated_by_generator_test": len(gen_cand),
                "n_candidates_judged_by_detector_test": int(
                    clc[(clc["detector_model"] == d)]["candidate_key"].nunique()),
                "n_shared_candidates": int(clc[(clc["detector_model"] == d)
                                              & (clc["generator_model"] == g)]["candidate_key"].nunique()),
                "n_shared_own_failures": int(clc[(clc["detector_model"] == d)
                                                & (clc["candidate_key"].isin(fail_keys))]["candidate_key"].nunique()),
                "pass_corpus_all_temp1": int(pass1.get(g, 0)),
                "pass_corpus_all_temp0": int(pass0.get(g, 0)),
                "note": "",
            })
    # hosted generators: explicit non-pairs, never fabricated
    hosted_rows = [
        ("deepseek-v4.1-flash", "hosted", 563,
         "generated only data/results/evalplus/phase1_temp0/hosted/ at temperature 0.0; "
         "no Phase-4 judgment row has generator_model=deepseek-v4.1-flash, so no own-failure cohort exists"),
        ("mimo-v2.6-flash", "hosted", 563,
         "generated only data/results/evalplus/phase1_temp0/hosted/ at temperature 0.0; "
         "appears in Phase 4 only as a detector of the local corpus; no own-failure cohort exists"),
        ("mimo-v2.5", "hosted_legacy", 563,
         "EXCLUDED: retired provider model, out of scope per lead decision; appears only in the legacy "
         "phase1_opencode_baselines corpus file (563 rows), never in the canonical detection join"),
    ]
    for model, role, n, note in hosted_rows:
        rows.append({
            "generator_model": model,
            "generator_role": f"hosted_generator_baseline_{role}" if role == "hosted" else "hosted_generator_baseline_out_of_scope",
            "generator_corpus": "phase1 temperature-0.0 hosted corpus (phase1_temp0/hosted)",
            "detector_model": model if role == "hosted" else "(none)",
            "detector_role": "hosted" if role == "hosted" else "(none)",
            "is_exact_identity": False,
            "pair_classification": "self_pair_not_observable_different_corpus",
            "self_detection_eligible": False,
            "reason": note,
            "n_candidates_generated_by_generator_test": n,
            "n_candidates_judged_by_detector_test": 0,
            "n_shared_candidates": 0,
            "n_shared_own_failures": 0,
            "pass_corpus_all_temp1": "",
            "pass_corpus_all_temp0": "",
            "note": note,
        })
    return pd.DataFrame(rows)


def build_matched(cand, cl, gen_list) -> pd.DataFrame:
    """Candidate-matched self vs other detectors, on the generator's own failures."""
    cand_by_det = {}
    for d, sub in cl.groupby("detector_model"):
        cand_by_det[d] = sub.set_index("candidate_key")
    # "others" = the roster above minus the generator itself. The local block
    # holds the 11 local Ollama detectors, so a candidate is always compared
    # with the 10 other local detectors (15 general-purpose, 19 total).
    blocks = {
        "others_local10": [d for d in cand_by_det if d not in HF_GEMMA + HOSTED + FINETUNED],
        "others_general15": [d for d in cand_by_det if d not in FINETUNED],
        "others_all19": list(cand_by_det),
    }
    strata = [("all_own_failures", None), ("primary_syntax", "syntax"),
              ("primary_runtime", "runtime"), ("primary_functional", "functional")]
    outcomes = ["any_failure", "exact_match"]
    records = []
    for block, dets in blocks.items():
        dets = sorted(dets)
        # pooled over all 11 generators
        for label, gens in [("ALL_11_GENERATORS", gen_list)] + [(g, [g]) for g in gen_list]:
            if label == "ALL_11_GENERATORS":
                fail = cand[(~cand["is_reference_correct"])]
            else:
                fail = cand[(cand["generator_model"] == label) & (~cand["is_reference_correct"])]
            if label == "ALL_11_GENERATORS":
                # each candidate must be judged by its own generator
                sel = fail[fail["generator_model"].isin([d for d in gen_list])]
            else:
                sel = fail
            keys = list(sel["candidate_key"])
            if not keys:
                continue
            self_ids = sel.set_index("candidate_key")["generator_model"]
            for sname, slevel in strata:
                if slevel is not None:
                    sub = sel[sel["empirical_primary_level"] == slevel]
                else:
                    sub = sel
                kk = list(sub["candidate_key"])
                if not kk:
                    records.append(_matched_row(block, label, sname, "any_failure", 0, None,
                                                None, [], [], "no own failures in stratum"))
                    records.append(_matched_row(block, label, sname, "exact_match", 0, None,
                                                None, [], [], "no own failures in stratum"))
                    continue
                other_vals = {}
                for d in dets:
                    other_vals[d] = cand_by_det[d].reindex(kk)
                self_any = []
                self_exact = []
                others_any = []
                others_exact = []
                tasks = []
                for k in kk:
                    g = self_ids[k]
                    srow = cand_by_det[g].loc[k]
                    self_any.append(bool(srow["anyfail_cand"]))
                    self_exact.append(bool(srow["exact_cand"]))
                    oth = [other_vals[d].loc[k] for d in dets if d != g]
                    others_any.append(np.mean([bool(o["anyfail_cand"]) for o in oth]))
                    others_exact.append(np.mean([bool(o["exact_cand"]) for o in oth]))
                    tasks.append(cand_by_det[g].loc[k, "task_id"] if "task_id" in cand_by_det[g].columns
                                 else sub.set_index("candidate_key").loc[k, "task_id"])
                for oname, sv, ov in (("any_failure", self_any, others_any),
                                      ("exact_match", self_exact, others_exact)):
                    records.append(_matched_row(block, label, sname, oname, len(kk), sv, ov,
                                                list(tasks), dets, ""))
                # per-class recall, conditioned on the reference containing the class
                for cls in ("functional", "runtime", "syntax"):
                    if slevel is not None and cls != slevel:
                        continue
                    sub2 = sub[sub["ref_labels"].map(lambda s, c=cls: c in parse_labels(s))]
                    kk2 = list(sub2["candidate_key"])
                    if not kk2:
                        continue
                    sv, ov, tk = [], [], []
                    for k in kk2:
                        g = self_ids[k]
                        srow = cand_by_det[g].loc[k]
                        sv.append(bool(srow[f"pred_{cls}"]))
                        oth = [other_vals[d].loc[k] for d in dets if d != g]
                        ov.append(np.mean([bool(o[f"pred_{cls}"]) for o in oth]))
                        tk.append(srow["task_id"])
                    records.append(_matched_row(block, label, sname, f"recall_{cls}",
                                                len(kk2), sv, ov, list(tk), dets, ""))
    return pd.DataFrame(records)


def _matched_row(block, generator, stratum, outcome, n, self_vals, other_vals,
                 tasks, dets, note) -> dict:
    out = {
        "block": block,
        "generator_model": generator,
        "stratum": stratum,
        "outcome": outcome,
        "n_matched_candidates": n,
        "n_other_detectors": (len(dets) - 1) if dets else "",
        "self_num": "",
        "self_den": n,
        "self_rate": "undefined",
        "other_mean_rate": "undefined",
        "paired_mean_diff": "undefined",
        "diff_ci_low": "undefined",
        "diff_ci_high": "undefined",
        "n_both": "",
        "n_self_only": "",
        "n_others_only": "",
        "n_neither": "",
        "n_self_gt_others_mean": "",
        "n_self_eq_others_mean": "",
        "n_self_lt_others_mean": "",
        "n_bootstrap_reps": "",
        "note": note,
    }
    if not n:
        return out
    sv = np.asarray(self_vals, dtype=float)
    ov = np.asarray(other_vals, dtype=float)
    diff = sv - ov
    mean, lo, hi = bootstrap_ci(diff, np.asarray(tasks, dtype=object))
    self_num = int(sv.sum())
    out.update({
        "self_num": self_num,
        "self_den": int(sv.size),
        "self_rate": round(100.0 * self_num / sv.size, 1),
        "other_mean_rate": round(100.0 * float(ov.mean()), 1),
        "paired_mean_diff": round(100.0 * float(diff.mean()), 1),
        "diff_ci_low": round(100.0 * lo, 1) if lo == lo else "undefined",
        "diff_ci_high": round(100.0 * hi, 1) if hi == hi else "undefined",
        "n_both": int(((sv == 1) & (ov >= 0.5)).sum()),
        "n_self_only": int(((sv == 1) & (ov < 0.5)).sum()),
        "n_others_only": int(((sv == 0) & (ov >= 0.5)).sum()),
        "n_neither": int(((sv == 0) & (ov < 0.5)).sum()),
        "n_self_gt_others_mean": int((diff > 0).sum()),
        "n_self_eq_others_mean": int((diff == 0).sum()),
        "n_self_lt_others_mean": int((diff < 0).sum()),
        "n_bootstrap_reps": BOOT_REPS,
    })
    return out


def build_cases(cand, cl, gen_list, cl_row=None) -> pd.DataFrame:
    """Nominate real self-detection misses/successes for A07 (with eligible counts)."""
    local = [d for d in cl["detector_model"].unique() if d not in HF_GEMMA + HOSTED + FINETUNED]
    replica_map = {}
    if cl_row is not None:
        for (det, key), sub in cl_row.groupby(["detector_model", "candidate_key"]):
            replica_map[(det, key)] = " | ".join(
                ("|".join(sorted(x)) or "(empty)") for x in sub.sort_values("rationale_index")["pred_set"])
    by_det = {d: cl[cl["detector_model"] == d].set_index("candidate_key") for d in cl["detector_model"].unique()}
    cands = cand.set_index("candidate_key")
    pool = []
    for g in gen_list:
        own_fail = cand[(cand["generator_model"] == g) & (~cand["is_reference_correct"])]
        for k in own_fail["candidate_key"]:
            self_row = by_det[g].loc[k]
            oth = [by_det[d].loc[k] for d in local if d != g]
            oth_any = np.mean([bool(o["anyfail_cand"]) for o in oth])
            oth_sets = Counter(
                "|".join(sorted(by_det[d].loc[k, "pred_set_majority"])) or "(no strict majority)"
                for d in local if d != g)
            oth_exact = int(sum(bool(by_det[d].loc[k, "exact_cand"]) for d in local if d != g))
            pool.append({
                "generator_model": g,
                "candidate_key": k,
                "candidate_id": cands.loc[k, "candidate_id"],
                "task_id": cands.loc[k, "task_id"],
                "reference_labels": cands.loc[k, "reference_labels"],
                "primary_level": cands.loc[k, "empirical_primary_level"],
                "self_any": bool(self_row["anyfail_cand"]),
                "self_exact": bool(self_row["exact_cand"]),
                "self_set": "|".join(sorted(self_row["pred_set_majority"])),
                "n_replicas_flagging_error": int(self_row["pred_any_error_votes"]),
                "self_prediction_replicas": replica_map.get((g, k), ""),
                "n_others_flagging": int(round(oth_any * len(oth))),
                "n_others_total": len(oth),
                "other_mean": oth_any,
                "others_pred_summary": "; ".join(f"{lab} x{n}" for lab, n in oth_sets.most_common()),
                "others_exact_match_n": oth_exact,
            })
    pool = pd.DataFrame(pool)
    strata = {
        "self_miss_others_flag": (lambda d: (~d["self_any"]) & (d["other_mean"] > 0.5)),
        "self_success_others_miss": (lambda d: d["self_any"] & (d["other_mean"] < 0.5)),
    }
    cases = []
    for sname, fn in strata.items():
        elig = pool[fn(pool)]
        per_gen = 2 if sname == "self_miss_others_flag" else 1
        picked = []
        seen_tasks = set()
        for g in gen_list:
            sub = elig[elig["generator_model"] == g].sort_values(
                ["n_others_flagging", "n_replicas_flagging_error"], ascending=[False, True])
            taken = 0
            for _, r in sub.iterrows():
                if taken >= per_gen:
                    break
                if r["task_id"] in seen_tasks and len(sub) > per_gen * 2:
                    continue
                seen_tasks.add(r["task_id"])
                picked.append(r)
                taken += 1
        for r in picked[:14]:
            cases.append(_case_row(r, sname, len(elig)))
    # false alarms on the model's own reference-correct code
    fa = []
    for g in gen_list:
        own_ok = cand[(cand["generator_model"] == g) & (cand["is_reference_correct"])]
        for k in own_ok["candidate_key"]:
            self_row = by_det[g].loc[k]
            if not bool(self_row["anyfail_cand"]):
                continue
            oth = [by_det[d].loc[k] for d in local if d != g]
            oth_any = np.mean([bool(o["anyfail_cand"]) for o in oth])
            if oth_any >= 0.5:
                continue  # not distinctive to the generator
            oth_sets = Counter(
                "|".join(sorted(by_det[d].loc[k, "pred_set_majority"])) or "(no strict majority)"
                for d in local if d != g)
            fa.append({
                "generator_model": g, "candidate_key": k,
                "candidate_id": cands.loc[k, "candidate_id"],
                "task_id": cands.loc[k, "task_id"],
                "reference_labels": cands.loc[k, "reference_labels"],
                "primary_level": "correct",
                "self_any": True, "self_exact": False,
                "self_set": "|".join(sorted(self_row["pred_set_majority"])),
                "n_replicas_flagging_error": int(self_row["pred_any_error_votes"]),
                "n_others_flagging": int(round(oth_any * len(oth))),
                "n_others_total": len(oth), "other_mean": oth_any,
                "others_pred_summary": "; ".join(f"{lab} x{n}" for lab, n in oth_sets.most_common()),
                "others_exact_match_n": int(sum(bool(by_det[d].loc[k, "exact_cand"]) for d in local if d != g)),
                "self_prediction_replicas": replica_map.get((g, k), ""),
            })
    fa = pd.DataFrame(fa)
    if len(fa):
        fa = fa.sort_values(["generator_model", "n_others_flagging"], ascending=[True, True])
        picked = fa.groupby("generator_model").head(1).head(3)
        for _, r in picked.iterrows():
            cases.append(_case_row(r, "self_false_alarm_on_own_correct", len(fa)))
    out = pd.DataFrame(cases).reset_index(drop=True)
    out.insert(0, "case_ref", [f"CASE-A08-{i + 1:03d}" for i in range(len(out))])
    out["eligible_count"] = out["eligible_count"].astype(int)
    out["selected_count"] = out.groupby("stratum")["case_ref"].transform("size").astype(int)
    return out


def _case_row(r, stratum, eligible) -> dict:
    return {
        "stratum": stratum,
        "generator_model": r["generator_model"],
        "candidate_id": r["candidate_id"],
        "candidate_key": r["candidate_key"],
        "task_id": r["task_id"],
        "reference_labels": r["reference_labels"],
        "primary_level": r["primary_level"],
        "self_prediction_majority": r["self_set"] if r["self_set"] else "(no strict majority)",
        "self_candidate_anyfailure": bool(r["self_any"]),
        "self_candidate_exact_match": bool(r["self_exact"]),
        "self_replicas_flagging_error": f"{r['n_replicas_flagging_error']}/3",
        "others_local10_flagging": f"{r['n_others_flagging']}/{r['n_others_total']}",
        "others_local10_mean_anyfailure": round(100.0 * r["other_mean"], 1),
        "others_local10_prediction_summary": r["others_pred_summary"],
        "others_local10_exact_match_n": int(r["others_exact_match_n"]),
        "self_prediction_replicas": r.get("self_prediction_replicas", ""),
        "eligible_count": eligible,
        "source_artifact": "data/results/evalplus/evaluation_results.jsonl (rows keyed by inference_id); "
                           "code in data/results/evalplus/dataset_base.json",
        "note": "",
    }


# --------------------------------------------------------------------------
# reporting helpers
# --------------------------------------------------------------------------
def spearman(a: pd.Series, b: pd.Series) -> float:
    """Spearman rho on the common non-missing support (no scipy dependence)."""
    df = pd.concat([pd.to_numeric(a, errors="coerce"),
                    pd.to_numeric(b, errors="coerce")], axis=1).dropna()
    n = len(df)
    if n < 3:
        return float("nan")
    ra, rb = df.iloc[:, 0].rank(), df.iloc[:, 1].rank()
    d2 = float(((ra - rb) ** 2).sum())
    return 1 - 6 * d2 / (n * (n ** 2 - 1))


def ranks_and_spearman(table: pd.DataFrame) -> dict:
    t = table.set_index("generator_model")
    overall = pd.to_numeric(t["self_anyfail_cand_rate"], errors="coerce")
    std = pd.to_numeric(t["self_anyfail_cand_rate_std_funcruntime"], errors="coerce")
    fun = pd.to_numeric(t["self_anyfail_functional_primary_rate"], errors="coerce")
    run = pd.to_numeric(t["self_anyfail_runtime_primary_rate"], errors="coerce")
    syn = pd.to_numeric(t["self_anyfail_syntax_primary_rate"], errors="coerce")
    p1 = pd.to_numeric(t["pass_at_1_test_rate"], errors="coerce")
    return {
        "n_generators": int(len(t)),
        "spearman_overall_vs_std_funcruntime": round(spearman(overall, std), 3),
        "spearman_overall_vs_functional_class_rate": round(spearman(overall, fun), 3),
        "spearman_overall_vs_runtime_class_rate": round(spearman(overall, run), 3),
        "spearman_functional_vs_runtime_class_rate": round(spearman(fun, run), 3),
        "spearman_pass_at_1_vs_self_anyfail": round(spearman(p1, overall), 3),
        "overall_order": list(overall.sort_values(ascending=False).index),
        "std_order": list(std.dropna().sort_values(ascending=False).index),
        "functional_order": list(fun.dropna().sort_values(ascending=False).index),
        "runtime_order": list(run.dropna().sort_values(ascending=False).index),
        "syntax_order_n3": list(syn.dropna().sort_values(ascending=False).index),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    cand, rows, _ = load()
    contract = check_contract(cand, rows)
    print("CONTRACT OK:", json.dumps({k: v for k, v in contract.items()
                                      if k not in ("generators", "generators_also_detectors")},
                                     indent=2, default=str))

    cl = build_judgment_frame(rows, cand)
    # corpus-level pass@1 for both temperatures (descriptive context only)
    corpus_temp1 = pd.read_json(ROOT / "data/results/evalplus/dataset_base.json", lines=True)
    corpus_temp0 = pd.read_json(ROOT / "data/results/evalplus/phase1_temp0/ollama/dataset_base.json",
                                lines=True)
    def pass_counts(df):
        ok = df["levels"].map(lambda lv: {x["level_name"] for x in lv} == {"correct"})
        df = df.assign(ok=ok)
        return df.groupby("model")["ok"].sum()
    p1, p0 = pass_counts(corpus_temp1), pass_counts(corpus_temp0)
    cand["ref_labels"] = cand["reference_labels"]
    cand["ref_set"] = cand["reference_labels"].map(parse_labels)
    cand["is_reference_correct"] = cand["ref_set"].map(lambda s: s == frozenset({"correct"}))
    cand["ref_any_error"] = cand["ref_set"].map(any_error)
    for _cls in ERROR_CLASSES:
        cand[f"ref_{_cls}"] = cand["ref_set"].map(lambda s, c=_cls: c in s)
    corpus_temp0 = corpus_temp0.assign(
        is_reference_correct=corpus_temp0["levels"].map(
            lambda lv: {x["level_name"] for x in lv} == {"correct"}))
    gen_list = sorted(cand["generator_model"].unique())
    stub_pairs = pd.DataFrame({
        "generator_model": gen_list,
        "pass_corpus_all_temp1": [int(p1.get(g, 0)) for g in gen_list],
        "pass_corpus_all_temp0": [int(p0.get(g, 0)) for g in gen_list],
    })
    clc = candidate_level_judgments(cl)
    table = build_self_detection_table(cand, cl, clc, corpus_temp0, stub_pairs)
    pairs = build_pairs(cand, clc, corpus_temp0)
    matched = build_matched(cand, clc, gen_list)
    cases = build_cases(cand, clc, gen_list, cl_row=cl)

    table.to_csv(out / "A08-self-detection.csv", index=False)
    pairs.to_csv(out / "A08-generation-detection-pairs.csv", index=False)
    matched.to_csv(out / "A08-matched-self-vs-other.csv", index=False)
    cases.to_csv(out / "A08-case-nominations.csv", index=False)

    # ---------- console diagnostics (used to write the interpretation file)
    rankinfo = ranks_and_spearman(table)
    print("\n=== identity/pairs ===")
    print(pairs.groupby(["pair_classification", "self_detection_eligible"]).size().to_string())
    print("\n=== pass@1 (113 test tasks) and own failures ===")
    cols = ["generator_model", "pass_at_1_test_num", "pass_at_1_test_rate", "n_own_failures",
            "own_fail_syntax_primary_n", "own_fail_runtime_primary_n",
            "own_fail_functional_primary_n", "own_fail_multilabel_n"]
    print(table[cols].to_string(index=False))
    print("\n=== self-detection (row level den=3x failures; cand level majority of 3) ===")
    cols = ["generator_model", "self_exact_row_rate", "self_anyfail_row_rate",
            "self_exact_cand_num", "self_exact_cand_den", "self_anyfail_cand_num",
            "self_anyfail_cand_den", "self_anyfail_cand_rate",
            "self_cand_label_set_ambiguous_n"]
    print(table[cols].to_string(index=False))
    print("\n=== per-class self recall (candidate level) ===")
    cols = ["generator_model"] + [f"self_{c}_recall_cand_num" for c in ("syntax", "runtime", "functional")] \
        + [f"self_{c}_recall_cand_den" for c in ("syntax", "runtime", "functional")] \
        + [f"self_{c}_recall_cand_rate" for c in ("syntax", "runtime", "functional")]
    print(table[cols].to_string(index=False))
    print("\n=== own-correct false alarms ===")
    cols = ["generator_model", "n_own_correct", "self_falsealarm_cand_num",
            "self_falsealarm_cand_den", "self_falsealarm_cand_rate"]
    print(table[cols].to_string(index=False))
    print("\n=== ranking diagnostics ===")
    print(json.dumps(rankinfo, indent=2))
    print("pooled primary weights:", table.attrs["std_weights"])
    print("std detail (n, rate) per generator:", json.dumps(
        {g: {k: [v[0], round(100 * v[1], 1)] for k, v in d.items()}
         for g, d in table.attrs["std_detail"].items()}, indent=1))
    print("\n=== matched contrast: pooled local10, any_failure ===")
    sel = matched[(matched.block == "others_local10")
                  & (matched.generator_model == "ALL_11_GENERATORS")]
    print(sel[["stratum", "outcome", "n_matched_candidates", "self_num", "self_den",
               "self_rate", "other_mean_rate", "paired_mean_diff", "diff_ci_low",
               "diff_ci_high", "n_both", "n_self_only", "n_others_only",
               "n_neither"]].to_string(index=False))
    print("\n=== matched contrast: per generator (local10, own failures, any_failure) ===")
    sel = matched[(matched.block == "others_local10")
                  & (matched.generator_model != "ALL_11_GENERATORS")
                  & (matched.stratum == "all_own_failures")
                  & (matched.outcome == "any_failure")]
    print(sel[["generator_model", "n_matched_candidates", "self_rate", "other_mean_rate",
               "paired_mean_diff", "diff_ci_low", "diff_ci_high", "n_self_only",
               "n_others_only"]].to_string(index=False))
    print("\n=== replica disagreement ===")
    dist = clc.groupby(["detector_model", "candidate_key"])["n_distinct_pred_sets"].first()
    print("groups:", len(dist), "with >1 distinct predicted set:", int((dist > 1).sum()),
          "with 3 distinct:", int((dist > 2).sum()))
    print("pred_set_ambiguous candidates:", int(clc["pred_set_ambiguous"].sum()))
    print("\n=== cases ===")
    print(cases.groupby("stratum").size().to_string())
    print(cases[["case_ref", "stratum", "generator_model", "task_id", "reference_labels",
                 "self_prediction_majority", "others_local10_flagging"]].to_string(index=False))
    print("\nwrote:", [str(out / f) for f in
                       ("A08-self-detection.csv", "A08-generation-detection-pairs.csv",
                        "A08-matched-self-vs-other.csv", "A08-case-nominations.csv")])


if __name__ == "__main__":
    main()
