#!/usr/bin/env python3
"""A06 — cross-detector shared blind spots and consensus (RQ1).

Descriptive analysis only. Fixes the candidate cohort, the eligible detector
rosters and the replica-reduction rule, then reports, for every true parent
class, how many eligible detectors identify that class on each candidate.

Inputs (read-only):
  analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv
  analysis/rq1_evidence_investigation/provenance/canonical_rq1_candidates.csv

Outputs (analysis/rq1_evidence_investigation/consensus/):
  A06-consensus-distribution.csv
  A06-shared-blindspots.csv
  A06-disagreement-cases.csv
  A06-task-concentration.csv
  A06-case-nominations.csv

Candidate unit is `candidate_key` (task_id:sha:generator_model), 1,243 values.
`candidate_id` is NOT used: it merges byte-identical programs from different
generators (1,116 values; 127 merged rows, 201 candidates in 74 shared-code
groups).

Replica reduction: each (detector, candidate_key) has exactly 3 rows
(rationale_index 0/1/2). Primary candidate-level judgment = majority of the
3 replicas per label (label present if >=2 replicas contain it). Set-level
replicas that disagree with no majority set are reported as a `tie` category.
Sensitivity variants: all3 (label only if 3/3 replicas contain it) and any
(label if >=1 replica contains it).

No model calls, no network. Reproduce with:
  /tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A06_consensus.py
"""

from __future__ import annotations

import itertools
import sys
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

BASE = "/home/rublima/Voxar/HalluCodeDetection"
PROV = f"{BASE}/analysis/rq1_evidence_investigation/provenance"
OUT = f"{BASE}/analysis/rq1_evidence_investigation/consensus"
SCRIPT = "analysis/rq1_evidence_investigation/scripts/A06_consensus.py"
ROWS_CSV = "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"
CAND_CSV = "analysis/rq1_evidence_investigation/provenance/canonical_rq1_candidates.csv"

ERROR_CLASSES = ["syntax", "runtime", "functional"]
ALL_CLASSES = ["syntax", "runtime", "functional", "correct"]
VOCAB = set(ALL_CLASSES)
EXPECTED_SHAPE = (74580, 31)
N_CAND = 1243
N_TASKS = 113
REPLICAS = 3


def parse_labels(value) -> frozenset:
    """Parse a pipe-separated label string into a frozenset; never drops labels."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return frozenset()
    return frozenset(tok for tok in str(value).split("|") if tok)


def majority_set(replica_sets) -> frozenset:
    """Per-label majority over the 3 replicas (binary label -> no ties)."""
    replica_sets = list(replica_sets)
    universe = set().union(*replica_sets)
    return frozenset(lab for lab in universe if sum(lab in s for s in replica_sets) >= 2)


def strict_set(replica_sets) -> frozenset:
    """Label kept only if all 3 replicas contain it (all-3-agree sensitivity)."""
    replica_sets = list(replica_sets)
    universe = set().union(*replica_sets)
    return frozenset(lab for lab in universe if all(lab in s for s in replica_sets))


def any_set(replica_sets) -> frozenset:
    """Label kept if any replica contains it (permissive sensitivity)."""
    replica_sets = list(replica_sets)
    return frozenset(set().union(*replica_sets))


def tie_group(replica_sets) -> bool:
    """True if the 3 replica label *sets* are all distinct (no set majority)."""
    return len({frozenset(s) for s in replica_sets}) == 3


def pct(n, d) -> str:
    return f"{100.0 * n / d:.1f}%" if d else "n/a"


def main() -> int:
    # ---------------------------------------------------------------- inputs
    rows = pd.read_csv(
        f"{PROV}/canonical_rq1_rows.csv",
        usecols=[
            "detector_model",
            "detector_role",
            "detector_kind",
            "candidate_key",
            "task_id",
            "benchmark",
            "generator_model",
            "candidate_sha",
            "rationale_index",
            "expected_labels",
            "predicted_labels",
            "invalid_output",
            "off_vocabulary_labels",
            "correct_and_error_contradiction",
            "stored_predicted_list_has_duplicates",
        ],
    )
    cand = pd.read_csv(
        f"{PROV}/canonical_rq1_candidates.csv",
        usecols=[
            "candidate_key",
            "candidate_id",
            "candidate_id_collision",
            "task_id",
            "benchmark",
            "generator_model",
            "candidate_sha",
            "reference_labels",
            "n_detectors_covered",
            "detectors_missing",
            "n_rationale_rows",
        ],
    )

    # ------------------------------------------------------- integrity checks
    checks = {}
    checks["rows"] = len(rows)
    checks["candidates"] = len(cand)
    checks["detectors"] = rows["detector_model"].nunique()
    checks["tasks"] = cand["task_id"].nunique()
    checks["generators"] = cand["generator_model"].nunique()
    checks["candidate_keys_unique"] = bool(cand["candidate_key"].is_unique)
    checks["rows_per_detector"] = rows.groupby("detector_model").size().to_dict()
    checks["replica_group_sizes"] = (
        rows.groupby(["detector_model", "candidate_key"]).size().value_counts().to_dict()
    )
    checks["invalid_output_rows"] = int(rows["invalid_output"].sum())
    checks["candidates_with_20_covered"] = int(
        (cand["n_detectors_covered"] == 20).sum()
    )
    checks["candidates_missing_none"] = int((cand["detectors_missing"] == "none").sum())
    checks["rationale_rows_per_candidate"] = (
        cand["n_rationale_rows"].value_counts().to_dict()
    )

    assert len(rows) == EXPECTED_SHAPE[0], len(rows)
    assert len(cand) == N_CAND
    assert checks["detectors"] == 20
    assert set(checks["rows_per_detector"].values()) == {3729}
    assert checks["replica_group_sizes"] == {3: 24860}
    assert checks["invalid_output_rows"] == 0
    assert checks["candidates_with_20_covered"] == N_CAND
    assert checks["candidates_missing_none"] == N_CAND
    assert checks["candidate_keys_unique"]
    assert checks["tasks"] == N_TASKS

    # candidate_key = task_id:sha:generator_model, where generator may contain ':'.
    for key, task, sha, gen in zip(
        cand["candidate_key"],
        cand["task_id"],
        cand["candidate_sha"],
        cand["generator_model"],
    ):
        assert key.startswith(task + ":"), key
        assert key.endswith(":" + gen), key
        middle = key[len(task) + 1 : len(key) - len(gen) - 1]
        assert middle == sha, (key, middle, sha)
    checks["candidate_key_structure_ok"] = True

    # reference labels must agree between candidates file and row-level expected_labels
    exp = rows.groupby("candidate_key")["expected_labels"].agg(
        lambda s: frozenset(s)
    )
    ref_from_rows = exp.map(lambda s: parse_labels(next(iter(s))))
    ref_from_cand = cand.set_index("candidate_key")["reference_labels"].map(parse_labels)
    ref_from_rows = ref_from_rows.reindex(ref_from_cand.index)
    assert (ref_from_rows == ref_from_cand).all()
    checks["expected_labels_consistent"] = True

    ref = ref_from_cand
    ref_counts = Counter(frozenset(v) for v in ref)
    checks["reference_label_counts"] = {
        "|".join(sorted(k)): v for k, v in sorted(ref_counts.items())
    }
    # duplicate candidate_id / shared code groups
    sha_sizes = cand.groupby("candidate_sha").size()
    checks["shared_code_groups"] = int((sha_sizes > 1).sum())
    checks["candidates_in_shared_code_groups"] = int(sha_sizes[sha_sizes > 1].sum())
    checks["unique_candidate_ids"] = int(cand["candidate_id"].nunique())

    # ------------------------------------------------------ candidate-level set
    rows["pred_set"] = rows["predicted_labels"].map(parse_labels)
    groups = (
        rows.groupby(["detector_model", "candidate_key"])["pred_set"]
        .apply(list)
        .rename("replicas")
    )
    replica_frame = groups.to_frame()
    replica_frame["set_tie"] = replica_frame["replicas"].map(tie_group)
    checks["set_tie_groups"] = int(replica_frame["set_tie"].sum())
    checks["set_tie_by_detector"] = (
        replica_frame[replica_frame["set_tie"]]
        .reset_index()
        .groupby("detector_model")
        .size()
        .to_dict()
    )

    variants = {
        "majority": replica_frame["replicas"].map(majority_set),
        "all3": replica_frame["replicas"].map(strict_set),
        "any": replica_frame["replicas"].map(any_set),
    }
    det_roles = rows.groupby("detector_model")["detector_role"].first().to_dict()
    detectors = sorted(det_roles)
    roster16 = sorted(
        d
        for d in detectors
        if det_roles[d] in {"general_local", "general_hf_gemma", "hosted"}
    )
    roster20 = sorted(detectors)
    assert len(roster16) == 16 and len(roster20) == 20
    assert set(roster20) - set(roster16) == {
        d for d in detectors if d.startswith("trained/")
    }

    cand_order = list(ref.index)
    pred = {}
    for var, ser in variants.items():
        df = ser.unstack("detector_model").reindex(index=cand_order, columns=detectors)
        assert not df.isna().any().any()
        pred[var] = df

    membership = {}
    exact = {}
    for var, df in pred.items():
        membership[var] = {
            lab: df.apply(lambda col: col.map(lambda s: lab in s)) for lab in ALL_CLASSES
        }
        exact[var] = pd.DataFrame(
            {
                detector: [df.at[key, detector] == ref[key] for key in cand_order]
                for detector in detectors
            },
            index=cand_order,
        )
        # guard: membership rows/cols
        for lab in ALL_CLASSES:
            assert membership[var][lab].shape == (N_CAND, 20)
        assert exact[var].shape == (N_CAND, 20)

    # label-level replica discordance (any label changing across 3 replicas)
    rep_label = rows.copy()
    for lab in ALL_CLASSES + ["range"]:
        rep_label[f"has_{lab}"] = rep_label["pred_set"].map(lambda s: lab in s)
    disc = rep_label.groupby(["detector_model", "candidate_key"])[
        [f"has_{lab}" for lab in ALL_CLASSES + ["range"]]
    ].nunique()
    checks["groups_with_label_flip"] = int((disc > 1).any(axis=1).sum())
    checks["label_flip_groups_by_label"] = {
        lab: int((disc[f"has_{lab}"] > 1).sum()) for lab in ALL_CLASSES + ["range"]
    }
    checks["off_vocab_rows"] = int((rows["off_vocabulary_labels"] != "none").sum())
    checks["off_vocab_groups"] = int(
        rows[rows["off_vocabulary_labels"] != "none"]
        .groupby(["detector_model", "candidate_key"])
        .ngroups
    )
    checks["duplicate_label_rows"] = int(
        rows["stored_predicted_list_has_duplicates"].sum()
    )
    checks["duplicate_label_groups"] = int(
        rows[rows["stored_predicted_list_has_duplicates"]]
        .groupby(["detector_model", "candidate_key"])
        .ngroups
    )
    checks["correct_plus_error_rows"] = int(
        rows["correct_and_error_contradiction"].sum()
    )
    checks["correct_plus_error_groups"] = int(
        rows[rows["correct_and_error_contradiction"]]
        .groupby(["detector_model", "candidate_key"])
        .ngroups
    )

    # ------------------------------------------------- k series and primitives
    def positives(cls: str) -> list[str]:
        return [key for key in cand_order if cls in ref[key]]

    pos = {cls: positives(cls) for cls in ALL_CLASSES}
    assert [len(pos[c]) for c in ERROR_CLASSES] == [17, 79, 272]
    assert len(pos["correct"]) == 900

    def k_contains(roster, cls, keys=None, var="majority") -> pd.Series:
        keys = pos[cls] if keys is None else keys
        return membership[var][cls].loc[keys, roster].sum(axis=1).astype(int)

    def k_exact(roster, keys=None, var="majority") -> pd.Series:
        keys = cand_order if keys is None else keys
        return exact[var].loc[keys, roster].sum(axis=1).astype(int)

    def dist(series: pd.Series, N: int) -> dict[int, int]:
        counts = series.value_counts().to_dict()
        return {k: int(counts.get(k, 0)) for k in range(N + 1)}

    # permissiveness (N=16, primary): mean number of non-correct labels, share any error
    perm_mean = {
        d: float(
            np.mean(
                [
                    len(pred["majority"].at[key, d] - {"correct"})
                    for key in cand_order
                ]
            )
        )
        for d in roster16
    }
    perm_share = {
        d: float(
            np.mean(
                [
                    bool(pred["majority"].at[key, d] - {"correct"})
                    for key in cand_order
                ]
            )
        )
        for d in roster16
    }
    most_permissive = max(roster16, key=lambda d: (perm_mean[d], perm_share[d]))
    most_conservative = min(roster16, key=lambda d: (perm_mean[d], perm_share[d]))

    # --------------------------------------------------------- distribution CSV
    dist_rows = []

    def add(**kw):
        row = dict(
            block="",
            cohort="DETECTION_MATCHED_1243",
            roster="",
            N_detectors="",
            N_candidates=N_CAND,
            reference_class="",
            metric="",
            variant="",
            scope="candidate",
            stratum="",
            k="",
            n="",
            denominator="",
            share="",
            detail="",
        )
        row.update(kw)
        row["script"] = SCRIPT
        row["input"] = ROWS_CSV
        dist_rows.append(row)

    metrics = [(cls, "contains_class") for cls in ALL_CLASSES] + [
        ("exact_labelset", "exact_labelset")
    ]
    for roster_name, roster in (("RQ1_GENERAL_16", roster16), ("ALL_20", roster20)):
        N = len(roster)
        for cls, metric in metrics:
            for var in ("majority", "all3", "any"):
                if metric == "contains_class":
                    kser = k_contains(roster, cls, var=var)
                else:
                    kser = k_exact(roster, var=var)
                hist = dist(kser, N)
                assert sum(hist.values()) == len(kser)
                for k, n in hist.items():
                    add(
                        block="k_histogram",
                        roster=roster_name,
                        N_detectors=N,
                        reference_class=cls,
                        metric=metric,
                        variant=var,
                        stratum=f"k={k}",
                        k=k,
                        n=n,
                        denominator=len(kser),
                        share=round(n / len(kser), 6),
                        detail="",
                    )
                # shares (primary variant only)
                if var == "majority":
                    k0 = int((kser == 0).sum())
                    kN = int((kser == N).sum())
                    kpart = len(kser) - k0 - kN
                    for cat, n in (
                        ("no_detection", k0),
                        ("partial_detection", kpart),
                        ("all_detection", kN),
                    ):
                        add(
                            block="detection_share",
                            roster=roster_name,
                            N_detectors=N,
                            reference_class=cls,
                            metric=metric,
                            variant="majority",
                            stratum=cat,
                            n=n,
                            denominator=len(kser),
                            share=round(n / len(kser), 6),
                            detail=f"k=0={k0}; 0<k<{N}={kpart}; k={N}={kN}",
                        )

    # exact match broken down by reference label set (N=16 primary)
    for ref_label in sorted(ref_counts):
        keys = [k for k in cand_order if ref[k] == ref_label]
        kser = k_exact(roster16, keys=keys)
        label = "|".join(sorted(ref_label))
        hist = dist(kser, 16)
        for k, n in hist.items():
            add(
                block="k_histogram_exact_by_reference",
                roster="RQ1_GENERAL_16",
                N_detectors=16,
                reference_class=label,
                metric="exact_labelset",
                variant="majority",
                stratum=f"k={k}",
                k=k,
                n=n,
                denominator=len(keys),
                share=round(n / len(keys), 6),
                detail="",
            )
        add(
            block="exact_by_reference_summary",
            roster="RQ1_GENERAL_16",
            N_detectors=16,
            reference_class=label,
            metric="exact_labelset",
            variant="majority",
            stratum="mean_k",
            n=len(keys),
            denominator=len(keys),
            share="",
            detail=f"mean_k={kser.mean():.3f}; k0={(kser == 0).sum()}; k16={(kser == 16).sum()}",
        )

    # task-level distribution of detection fraction (primary N=16)
    task_of = cand.set_index("candidate_key")["task_id"]
    tasks = sorted(task_of.unique())
    for cls, metric in [(cls, "contains_class") for cls in ALL_CLASSES] + [
        ("exact_labelset", "exact_labelset")
    ]:
        keys = pos[cls] if metric == "contains_class" else cand_order
        kser = (
            k_contains(roster16, cls) if metric == "contains_class" else k_exact(roster16)
        )
        fractions = []
        for task in tasks:
            tk = [k for k in keys if task_of[k] == task]
            if not tk:
                continue
            fractions.append(float((kser.loc[tk] >= 1).mean()))
        buckets = Counter()
        for f in fractions:
            if f == 0:
                buckets["0.0"] += 1
            elif f <= 0.5:
                buckets["(0,0.5]"] += 1
            elif f < 1:
                buckets["(0.5,1)"] += 1
            else:
                buckets["1.0"] += 1
        for b in ("0.0", "(0,0.5]", "(0.5,1)", "1.0"):
            add(
                block="task_detection_fraction",
                roster="RQ1_GENERAL_16",
                N_detectors=16,
                reference_class=cls,
                metric=metric,
                variant="majority",
                scope="task",
                stratum=f"fraction={b}",
                n=buckets.get(b, 0),
                denominator=len(fractions),
                share=round(buckets.get(b, 0) / len(fractions), 6) if fractions else "",
                detail="fraction of that task's class-positive candidates detected by >=1 detector",
            )

    # co-occurrence: recognised Runtime vs exact co-occurring labelset
    runtime_only = [k for k in pos["runtime"] if ref[k] == frozenset({"runtime"})]
    both_rt_fn = [k for k in pos["runtime"] if ref[k] == frozenset({"runtime", "functional"})]
    assert len(runtime_only) == 54 and len(both_rt_fn) == 25
    for scope_name, keys in (("runtime_only", runtime_only), ("runtime_plus_functional", both_rt_fn)):
        krt = membership["majority"]["runtime"].loc[keys, roster16].sum(axis=1)
        kfn = membership["majority"]["functional"].loc[keys, roster16].sum(axis=1)
        kboth_exact = exact["majority"].loc[keys, roster16].sum(axis=1)
        # per-prediction categories for the same cells
        cat_counter = Counter()
        for key in keys:
            for det in roster16:
                s = pred["majority"].at[key, det]
                if "runtime" in s and "functional" in s:
                    cat_counter["both(any extra)"] += 1
                elif "runtime" in s:
                    cat_counter["runtime_only_or_extra"] += 1
                elif "functional" in s:
                    cat_counter["functional_only_or_extra"] += 1
                elif "correct" in s:
                    cat_counter["correct_only"] += 1
                else:
                    cat_counter["other"] += 1
        add(
            block="runtime_recognition",
            roster="RQ1_GENERAL_16",
            N_detectors=16,
            reference_class="runtime" if scope_name == "runtime_only" else "runtime|functional",
            metric="contains_class",
            variant="majority",
            stratum="mean_k_contains_runtime",
            n=len(keys),
            denominator=len(keys),
            share="",
            detail=f"mean k={krt.mean():.3f}; k0={(krt == 0).sum()}; k16={(krt == 16).sum()}",
        )
        add(
            block="runtime_recognition",
            roster="RQ1_GENERAL_16",
            N_detectors=16,
            reference_class="runtime" if scope_name == "runtime_only" else "runtime|functional",
            metric="contains_class",
            variant="majority",
            stratum="mean_k_contains_functional",
            n=len(keys),
            denominator=len(keys),
            share="",
            detail=f"mean k={kfn.mean():.3f}; k0={(kfn == 0).sum()}; k16={(kfn == 16).sum()}",
        )
        add(
            block="runtime_recognition",
            roster="RQ1_GENERAL_16",
            N_detectors=16,
            reference_class="runtime" if scope_name == "runtime_only" else "runtime|functional",
            metric="exact_labelset",
            variant="majority",
            stratum="mean_k_exact_reference_set",
            n=len(keys),
            denominator=len(keys),
            share="",
            detail=(
                f"mean k={kboth_exact.mean():.3f}; k0={(kboth_exact == 0).sum()}; "
                f"k16={(kboth_exact == 16).sum()}"
            ),
        )
        add(
            block="runtime_recognition",
            roster="RQ1_GENERAL_16",
            N_detectors=16,
            reference_class="runtime" if scope_name == "runtime_only" else "runtime|functional",
            metric="prediction_category_counts",
            variant="majority",
            stratum=";".join(f"{c}={v}" for c, v in sorted(cat_counter.items())),
            n=sum(cat_counter.values()),
            denominator=sum(cat_counter.values()),
            share="",
            detail="cell counts over 16 detectors x candidates",
        )

    # roster sensitivity: baseline, exclude most permissive, exclude most conservative
    def k0_stat(roster, cls, metric):
        if metric == "contains_class":
            kser = k_contains(roster, cls)
        else:
            kser = k_exact(roster)
        n0 = int((kser == 0).sum())
        return n0, len(kser), kser

    for roster_name, roster in (("RQ1_GENERAL_16", roster16), ("ALL_20", roster20)):
        N = len(roster)
        for cls, metric in [(cls, "contains_class") for cls in ALL_CLASSES] + [
            ("exact_labelset", "exact_labelset")
        ]:
            n0, d, _ = k0_stat(roster, cls, metric)
            add(
                block="roster_baseline",
                roster=roster_name,
                N_detectors=N,
                reference_class=cls,
                metric=metric,
                variant="majority",
                stratum="baseline_k0",
                n=n0,
                denominator=d,
                share=round(n0 / d, 6),
                detail="",
            )
    for excl in (most_permissive, most_conservative):
        reduced = [d for d in roster16 if d != excl]
        for cls, metric in [(cls, "contains_class") for cls in ALL_CLASSES] + [
            ("exact_labelset", "exact_labelset")
        ]:
            n0, d, kser = k0_stat(reduced, cls, metric)
            base0, _, basek = k0_stat(roster16, cls, metric)
            sole = int(
                (
                    (basek == 1)
                    & (
                        membership["majority"][cls].loc[basek.index, excl]
                        if metric == "contains_class"
                        else exact["majority"].loc[basek.index, excl]
                    )
                ).sum()
            )
            add(
                block="roster_sensitivity",
                roster="RQ1_GENERAL_16_MINUS_1",
                N_detectors=15,
                reference_class=cls,
                metric=metric,
                variant="majority",
                stratum=f"exclude={excl}",
                n=n0,
                denominator=d,
                share=round(n0 / d, 6),
                detail=(
                    f"baseline_k0={base0}; new_blind={n0 - base0}; "
                    f"sole_detections_lost={sole}; baseline_share={base0 / d:.6f}"
                ),
            )
    # full leave-one-out (N=16 -> 15) for every detector
    for excl in roster16:
        reduced = [d for d in roster16 if d != excl]
        for cls, metric in [(cls, "contains_class") for cls in ALL_CLASSES] + [
            ("exact_labelset", "exact_labelset")
        ]:
            n0, d, _ = k0_stat(reduced, cls, metric)
            base0, _, _ = k0_stat(roster16, cls, metric)
            add(
                block="leave_one_out",
                roster="RQ1_GENERAL_16_MINUS_1",
                N_detectors=15,
                reference_class=cls,
                metric=metric,
                variant="majority",
                stratum=f"exclude={excl}",
                n=n0,
                denominator=d,
                share=round(n0 / d, 6),
                detail=f"baseline_k0={base0}; delta_n={n0 - base0}",
            )

    # data-quality block
    for key_name, value in [
        ("rows_total", len(rows)),
        ("replica_groups", len(replica_frame)),
        ("groups_all3_identical_sets", int((~replica_frame["set_tie"]).sum()) - int((replica_frame["replicas"].map(lambda s: len(set(s)) == 2)).sum())),
        ("groups_two_distinct_sets", int(replica_frame["replicas"].map(lambda s: len(set(s)) == 2).sum())),
        ("groups_three_distinct_sets_set_tie", checks["set_tie_groups"]),
        ("groups_with_any_label_flip", checks["groups_with_label_flip"]),
        ("off_vocabulary_rows", checks["off_vocab_rows"]),
        ("duplicate_label_rows", checks["duplicate_label_rows"]),
        ("correct_plus_error_rows", checks["correct_plus_error_rows"]),
        ("candidate_id_collision_rows", int(cand["candidate_id_collision"].sum())),
        ("candidate_ids_unique", checks["unique_candidate_ids"]),
        ("shared_code_groups", checks["shared_code_groups"]),
    ]:
        add(
            block="data_quality",
            roster="ALL_20",
            N_detectors=20,
            reference_class="",
            metric="",
            variant="",
            scope="candidate",
            stratum=key_name,
            n=int(value),
            denominator=EXPECTED_SHAPE[0] if key_name == "rows_total" else "",
            share="",
            detail="",
        )

    # tie-group enumeration (19 groups)
    tie_idx = replica_frame[replica_frame["set_tie"]].index
    for (detector, key) in tie_idx:
        sets = replica_frame.at[(detector, key), "replicas"]
        add(
            block="set_tie_group",
            roster="ALL_20",
            N_detectors=20,
            reference_class="",
            metric="set_tie",
            variant="",
            scope="candidate",
            stratum=f"{detector}|{key}",
            n=len(sets),
            denominator="",
            share="",
            detail=" | ".join("{" + ",".join(sorted(s)) + "}" for s in sets),
        )

    dist_df = pd.DataFrame(dist_rows)
    dist_df.to_csv(f"{OUT}/A06-consensus-distribution.csv", index=False)
    print(f"wrote A06-consensus-distribution.csv rows={len(dist_df)}")

    # ------------------------------------------------------ task concentration
    task_rows = []
    for cls in ERROR_CLASSES + ["correct"]:
        kser = k_contains(roster16, cls)
        gen_pos = Counter(
            cand.set_index("candidate_key").loc[pos[cls], "generator_model"]
        )
        for task in tasks:
            tk = [k for k in pos[cls] if task_of[k] == task]
            if not tk:
                task_rows.append(
                    dict(
                        scope="class_in_task",
                        task_id=task,
                        benchmark=cand.set_index("candidate_key").loc[
                            [k for k in cand_order if task_of[k] == task][0], "benchmark"
                        ],
                        reference_class=cls,
                        n_candidates=int(sum(task_of[k] == task for k in cand_order)),
                        n_class_positive=0,
                        n_detected_any=0,
                        n_detected_all=0,
                        n_blind=0,
                        mean_k="",
                        detection_rate_any="",
                        detection_rate_all="",
                        blind_rate="",
                        n_generators_positive=0,
                        generators_positive="",
                    )
                )
                continue
            kk = kser.loc[tk]
            gens = sorted(cand.set_index("candidate_key").loc[tk, "generator_model"])
            task_rows.append(
                dict(
                    scope="class_in_task",
                    task_id=task,
                    benchmark=cand.set_index("candidate_key").loc[tk[0], "benchmark"],
                    reference_class=cls,
                    n_candidates=int(sum(task_of[k] == task for k in cand_order)),
                    n_class_positive=len(tk),
                    n_detected_any=int((kk >= 1).sum()),
                    n_detected_all=int((kk == 16).sum()),
                    n_blind=int((kk == 0).sum()),
                    mean_k=round(float(kk.mean()), 3),
                    detection_rate_any=round(float((kk >= 1).mean()), 6),
                    detection_rate_all=round(float((kk == 16).mean()), 6),
                    blind_rate=round(float((kk == 0).mean()), 6),
                    n_generators_positive=len(set(gens)),
                    generators_positive=";".join(gens),
                )
            )
    # any true error class in task
    err_pos = [
        k
        for k in cand_order
        if ref[k] & frozenset(ERROR_CLASSES)
    ]
    for task in tasks:
        tk = [k for k in err_pos if task_of[k] == task]
        if not tk:
            task_rows.append(
                dict(
                    scope="any_error_class_in_task",
                    task_id=task,
                    benchmark=cand.set_index("candidate_key").loc[
                        [k for k in cand_order if task_of[k] == task][0], "benchmark"
                    ],
                    reference_class="any_error",
                    n_candidates=int(sum(task_of[k] == task for k in cand_order)),
                    n_class_positive=0,
                    n_detected_any=0,
                    n_detected_all=0,
                    n_blind=0,
                    mean_k="",
                    detection_rate_any="",
                    detection_rate_all="",
                    blind_rate="",
                    n_generators_positive=0,
                    generators_positive="",
                )
            )
            continue
        # candidate is blind if every true error class on it has k=0
        blind_flags = []
        any_detected_flags = []
        for k in tk:
            flags = []
            for cls in ref[k] & frozenset(ERROR_CLASSES):
                flags.append(membership["majority"][cls].loc[k, roster16].sum() == 0)
            blind_flags.append(all(flags))
            any_detected_flags.append(not all(flags))
        task_rows.append(
            dict(
                scope="any_error_class_in_task",
                task_id=task,
                benchmark=cand.set_index("candidate_key").loc[tk[0], "benchmark"],
                reference_class="any_error",
                n_candidates=int(sum(task_of[k] == task for k in cand_order)),
                n_class_positive=len(tk),
                n_detected_any=int(sum(any_detected_flags)),
                n_detected_all="",
                n_blind=int(sum(blind_flags)),
                mean_k="",
                detection_rate_any=round(float(np.mean(any_detected_flags)), 6),
                detection_rate_all="",
                blind_rate=round(float(np.mean(blind_flags)), 6),
                n_generators_positive=len(
                    set(cand.set_index("candidate_key").loc[tk, "generator_model"])
                ),
                generators_positive=";".join(
                    sorted(cand.set_index("candidate_key").loc[tk, "generator_model"])
                ),
            )
        )
    task_df = pd.DataFrame(task_rows)
    task_df["script"] = SCRIPT
    task_df["input"] = ROWS_CSV + " + " + CAND_CSV
    task_df.to_csv(f"{OUT}/A06-task-concentration.csv", index=False)
    print(f"wrote A06-task-concentration.csv rows={len(task_df)}")

    # ------------------------------------------------------- shared blind spots
    cand_idx = cand.set_index("candidate_key")
    blind_rows = []
    for cls in ERROR_CLASSES:
        k16 = k_contains(roster16, cls)
        k20 = k_contains(roster20, cls)
        blind = [k for k in pos[cls] if k16[k] == 0]
        # generator-level context
        gen_pos_n = Counter(cand_idx.loc[pos[cls], "generator_model"])
        gen_blind_n = Counter(cand_idx.loc[blind, "generator_model"])
        for key in blind:
            task = task_of[key]
            task_pos = [k for k in pos[cls] if task_of[k] == task]
            task_blind = [k for k in task_pos if k16[k] == 0]
            task_blind_gens = {
                cand_idx.at[k, "generator_model"] for k in task_blind
            }
            task_blind_shas = {cand_idx.at[k, "candidate_sha"] for k in task_blind}
            sets = Counter(pred["majority"].loc[key, roster16].tolist())
            top_sets = "; ".join(
                "{" + ",".join(sorted(s)) + "}=" + str(n)
                for s, n in sets.most_common(3)
            )
            gen = cand_idx.at[key, "generator_model"]
            blind_rows.append(
                dict(
                    candidate_key=key,
                    task_id=task,
                    benchmark=cand_idx.at[key, "benchmark"],
                    generator_model=gen,
                    candidate_sha=cand_idx.at[key, "candidate_sha"],
                    reference_labels="|".join(sorted(ref[key])),
                    parent_class=cls,
                    k16=0,
                    k20=int(k20[key]),
                    task_n_candidates=int(sum(task_of[k] == task for k in cand_order)),
                    task_n_class_positive=len(task_pos),
                    task_n_blind_for_class=len(task_blind),
                    task_blind_rate=round(len(task_blind) / len(task_pos), 6),
                    task_n_distinct_blind_generators=len(task_blind_gens),
                    task_n_distinct_blind_shas=len(task_blind_shas),
                    generator_class_positive_n=gen_pos_n[gen],
                    generator_blind_n=gen_blind_n[gen],
                    generator_blind_rate=round(
                        gen_blind_n[gen] / gen_pos_n[gen], 6
                    ),
                    dominant_predicted_sets=top_sets,
                )
            )
    blind_df = pd.DataFrame(blind_rows)
    blind_df = blind_df.sort_values(
        ["parent_class", "task_id", "candidate_key"]
    ).reset_index(drop=True)
    blind_df["script"] = SCRIPT
    blind_df["input"] = ROWS_CSV + " + " + CAND_CSV
    blind_df.to_csv(f"{OUT}/A06-shared-blindspots.csv", index=False)
    print(f"wrote A06-shared-blindspots.csv rows={len(blind_df)}")

    # ------------------------------------------------------- disagreement cases
    dis_rows = []
    for cls in ERROR_CLASSES:
        k16 = k_contains(roster16, cls)
        k20 = k_contains(roster20, cls)
        pool = [k for k in pos[cls] if 0 < k16[k] < 16]
        ranked = sorted(
            pool, key=lambda k: (abs(int(k16[k]) - 8), int(k16[k]), k)
        )
        for rank, key in enumerate(ranked, start=1):
            detected = [d for d in roster16 if cls in pred["majority"].at[key, d]]
            undetected = [d for d in roster16 if d not in detected]
            sets = Counter(pred["majority"].loc[key, roster16].tolist())
            dis_rows.append(
                dict(
                    metric="contains_class",
                    reference_class=cls,
                    eligible_0_lt_k_lt_16=len(pool),
                    rank_within_class=rank,
                    top10=rank <= 10,
                    candidate_key=key,
                    task_id=task_of[key],
                    benchmark=cand_idx.at[key, "benchmark"],
                    generator_model=cand_idx.at[key, "generator_model"],
                    reference_labels="|".join(sorted(ref[key])),
                    k16=int(k16[key]),
                    k20=int(k20[key]),
                    discordance_abs_from_half=abs(int(k16[key]) - 8),
                    detected_detectors=";".join(detected),
                    undetected_detectors=";".join(undetected),
                    predicted_set_counts="; ".join(
                        "{" + ",".join(sorted(s)) + "}=" + str(n)
                        for s, n in sets.most_common()
                    ),
                )
            )
    # exact-labelset discordance (top 10 overall)
    kex = k_exact(roster16)
    pool_ex = [k for k in cand_order if 0 < kex[k] < 16]
    ranked_ex = sorted(pool_ex, key=lambda k: (abs(int(kex[k]) - 8), int(kex[k]), k))
    for rank, key in enumerate(ranked_ex[:10], start=1):
        detected = [d for d in roster16 if pred["majority"].at[key, d] == ref[key]]
        undetected = [d for d in roster16 if d not in detected]
        sets = Counter(pred["majority"].loc[key, roster16].tolist())
        dis_rows.append(
            dict(
                metric="exact_labelset",
                reference_class="|".join(sorted(ref[key])),
                eligible_0_lt_k_lt_16=len(pool_ex),
                rank_within_class=rank,
                top10=True,
                candidate_key=key,
                task_id=task_of[key],
                benchmark=cand_idx.at[key, "benchmark"],
                generator_model=cand_idx.at[key, "generator_model"],
                reference_labels="|".join(sorted(ref[key])),
                k16=int(kex[key]),
                k20=int(k_exact(roster20)[key]),
                discordance_abs_from_half=abs(int(kex[key]) - 8),
                detected_detectors=";".join(detected),
                undetected_detectors=";".join(undetected),
                predicted_set_counts="; ".join(
                    "{" + ",".join(sorted(s)) + "}=" + str(n)
                    for s, n in sets.most_common()
                ),
            )
        )
    dis_df = pd.DataFrame(dis_rows)
    dis_df["script"] = SCRIPT
    dis_df["input"] = ROWS_CSV + " + " + CAND_CSV
    dis_df.to_csv(f"{OUT}/A06-disagreement-cases.csv", index=False)
    print(f"wrote A06-disagreement-cases.csv rows={len(dis_df)}")

    # --------------------------------------------------------- case nominations
    # helper: greedy selection by distinct task, then distinct generator, then benchmark mix
    def select_cases(keys, limit, generator_first=False):
        """Preserve the given (ranked) order; greedily diversify task, then generator."""
        keys = list(keys)
        chosen = []
        used_tasks, used_gens = set(), set()

        def take(predicate):
            for key in keys:
                if len(chosen) >= limit:
                    return
                if key in chosen:
                    continue
                if predicate(key):
                    chosen.append(key)
                    used_tasks.add(task_of[key])
                    used_gens.add(cand_idx.at[key, "generator_model"])

        if generator_first:
            take(
                lambda k: task_of[k] not in used_tasks
                and cand_idx.at[k, "generator_model"] not in used_gens
            )
            take(lambda k: task_of[k] not in used_tasks)
        else:
            take(lambda k: task_of[k] not in used_tasks)
            take(
                lambda k: cand_idx.at[k, "generator_model"] not in used_gens
            )
        take(lambda k: True)
        return chosen[:limit]

    nom_rows = []
    strata = []
    stratum_counter = itertools.count(1)

    def add_stratum(stratum_id, stratum, cls, eligible, limit, note_prefix, generator_first=False):
        if len(eligible) == 0:
            strata.append(
                dict(
                    stratum_id=stratum_id,
                    stratum=stratum,
                    reference_class=cls,
                    eligible_count=0,
                    selected_count=0,
                    case_rank="",
                    candidate_key="",
                    task_id="",
                    benchmark="",
                    generator_model="",
                    reference_labels="",
                    k16="",
                    k20="",
                    detected_detectors="",
                    selection_reason="",
                    note="stratum empty: 0 eligible candidates",
                )
            )
            return
        chosen = select_cases(eligible, limit, generator_first=generator_first)
        key_rank = {k: i + 1 for i, k in enumerate(chosen)}
        for key in chosen:
            task = task_of[key]
            if cls in ALL_CLASSES:
                det = [d for d in roster16 if cls in pred["majority"].at[key, d]]
            else:
                det = [d for d in roster16 if pred["majority"].at[key, d] == ref[key]]
            nom_rows.append(
                dict(
                    stratum_id=stratum_id,
                    stratum=stratum,
                    reference_class=cls,
                    eligible_count=len(eligible),
                    selected_count=len(chosen),
                    case_rank=key_rank[key],
                    candidate_key=key,
                    task_id=task,
                    benchmark=cand_idx.at[key, "benchmark"],
                    generator_model=cand_idx.at[key, "generator_model"],
                    reference_labels="|".join(sorted(ref[key])),
                    k16=int(k_contains(roster16, cls)[key]) if cls in ALL_CLASSES else int(k_exact(roster16)[key]),
                    k20=int(k_contains(roster20, cls)[key]) if cls in ALL_CLASSES else int(k_exact(roster20)[key]),
                    detected_detectors=";".join(det),
                    selection_reason=(
                        f"{note_prefix}; diverse task/generator selection "
                        f"({len(chosen)} of {len(eligible)} eligible)"
                    ),
                    note="",
                )
            )

    # unanimous misses per class
    for cls in ERROR_CLASSES:
        k16 = k_contains(roster16, cls)
        add_stratum(
            f"S{next(stratum_counter):02d}_MISS_ALL_{cls}",
            f"unanimous miss (k=0/16): {cls}",
            cls,
            [k for k in pos[cls] if k16[k] == 0],
            3,
            "unanimous miss",
            generator_first=True,
        )
    # exact-labelset unanimous misses
    add_stratum(
        f"S{next(stratum_counter):02d}_MISS_ALL_EXACT",
        "unanimous exact-labelset miss (k=0/16)",
        "exact_labelset",
        [k for k in cand_order if kex[k] == 0],
        2,
        "unanimous exact-label miss",
        generator_first=True,
    )
    # high-discordance per class (contains)
    for cls in ERROR_CLASSES:
        k16 = k_contains(roster16, cls)
        pool = sorted(
            [k for k in pos[cls] if 0 < k16[k] < 16],
            key=lambda k: (abs(int(k16[k]) - 8), int(k16[k]), k),
        )
        add_stratum(
            f"S{next(stratum_counter):02d}_DISAGREE_{cls}",
            f"high disagreement (k near 8/16): {cls}",
            cls,
            pool,
            2,
            "maximal disagreement near split",
        )
    # contrast: detected by all, per class where it exists
    for cls in ["functional", "correct"]:
        k16 = k_contains(roster16, cls)
        add_stratum(
            f"S{next(stratum_counter):02d}_CONTRAST_ALL_DETECT_{cls}",
            f"contrast: detected by all 16: {cls}",
            cls,
            [k for k in pos[cls] if k16[k] == 16],
            2 if cls == "functional" else 1,
            "consensus success contrast",
            generator_first=True,
        )
    # contrast: exact labelset detected by all
    add_stratum(
        f"S{next(stratum_counter):02d}_CONTRAST_ALL_DETECT_EXACT",
        "contrast: exact labelset matched by all 16",
        "exact_labelset",
        [k for k in cand_order if kex[k] == 16],
        2,
        "exact-set consensus success contrast",
        generator_first=True,
    )

    nom_df = pd.DataFrame(nom_rows + strata)
    nom_df["script"] = SCRIPT
    nom_df["input"] = ROWS_CSV + " + " + CAND_CSV
    nom_df.to_csv(f"{OUT}/A06-case-nominations.csv", index=False)
    print(f"wrote A06-case-nominations.csv rows={len(nom_df)}")

    # ------------------------------------------------------------- MD summary
    print("\n===== A06 SUMMARY (machine block) =====")
    print("checks:", {k: v for k, v in checks.items() if k not in {"rows_per_detector"}})
    print("roster16:", roster16)
    print("permissiveness_mean_error_labels:", {d: round(v, 3) for d, v in sorted(perm_mean.items(), key=lambda x: -x[1])})
    print("most_permissive:", most_permissive, "most_conservative:", most_conservative)
    for roster_name, roster in (("N16", roster16), ("N20", roster20)):
        N = len(roster)
        for cls in ERROR_CLASSES + ["correct"]:
            kser = k_contains(roster, cls)
            print(
                f"{roster_name} {cls}: n={len(kser)} hist={dist(kser, N)} "
                f"k0={(kser == 0).sum()} part={((kser > 0) & (kser < N)).sum()} all={(kser == N).sum()}"
            )
        kse = k_exact(roster)
        print(
            f"{roster_name} exact: n={len(kse)} hist={dist(kse, N)} "
            f"k0={(kse == 0).sum()} part={((kse > 0) & (kse < N)).sum()} all={(kse == N).sum()}"
        )

    # task concentration summary
    for cls in ERROR_CLASSES + ["correct"]:
        kser = k_contains(roster16, cls)
        task_stats = []
        for task in tasks:
            tk = [k for k in pos[cls] if task_of[k] == task]
            if not tk:
                continue
            kk = kser.loc[tk]
            task_stats.append(
                dict(
                    task=task,
                    n_pos=len(tk),
                    n_blind=int((kk == 0).sum()),
                    n_any=int((kk >= 1).sum()),
                    n_all=int((kk == 16).sum()),
                )
            )
        ts = pd.DataFrame(task_stats)
        if len(ts) == 0 or ts.n_pos.sum() == 0:
            print(f"TASK {cls}: no positives")
            continue
        rho = np.nan
        if ts.n_pos.nunique() > 1 and ts.n_blind.nunique() > 1:
            rho = float(pd.Series(ts.n_pos).corr(pd.Series(ts.n_blind), method="spearman"))
        blind_total = int(ts.n_blind.sum())
        tasks_blind = int((ts.n_blind > 0).sum())
        top = ts.sort_values("n_blind", ascending=False).head(5)
        top5 = int(top.n_blind.sum())
        print(
            f"TASK {cls}: tasks_with_pos={len(ts)} tasks_with_blind={tasks_blind} "
            f"blind_total={blind_total} top1_share={top.n_blind.iloc[0] / blind_total if blind_total else 0:.3f} "
            f"top5_share={top5 / blind_total if blind_total else 0:.3f} "
            f"spearman_npos_nblind={rho:.3f} top5={list(zip(top.task, top.n_blind, top.n_pos))}"
        )
        for _, r in ts.sort_values(["n_blind", "n_pos"], ascending=False).head(5).iterrows():
            print("   ", r.task, "n_pos", r.n_pos, "blind", r.n_blind, "any", r.n_any, "all", r.n_all)
        # tasks fully detected
        print(
            f"   tasks_all_positive_detected={(ts.n_blind == 0).sum()} "
            f"tasks_all_positive_all_detected={(ts.n_all == ts.n_pos).sum()}"
        )

    # runtime co-occurrence numbers
    for scope_name, keys in (("runtime_only", runtime_only), ("runtime+functional", both_rt_fn)):
        krt = membership["majority"]["runtime"].loc[keys, roster16].sum(axis=1)
        kfn = membership["majority"]["functional"].loc[keys, roster16].sum(axis=1)
        kex_both = exact["majority"].loc[keys, roster16].sum(axis=1)
        print(
            f"RT {scope_name}: n={len(keys)} contains_runtime_mean={krt.mean():.2f} "
            f"contains_functional_mean={kfn.mean():.2f} exact_mean={kex_both.mean():.2f} "
            f"exact_k0={(kex_both == 0).sum()}"
        )

    # blind spot generator/task detail
    for cls in ERROR_CLASSES:
        kser = k_contains(roster16, cls)
        blind = [k for k in pos[cls] if kser[k] == 0]
        bdf = pd.DataFrame(
            [
                dict(
                    task=task_of[k],
                    gen=cand_idx.at[k, "generator_model"],
                    sha=cand_idx.at[k, "candidate_sha"],
                )
                for k in blind
            ]
        )
        if bdf.empty:
            print(f"BLIND {cls}: none")
            continue
        per_task = bdf.groupby("task").agg(
            n_blind=("sha", "size"),
            n_gen=("gen", "nunique"),
            n_sha=("sha", "nunique"),
        )
        print(
            f"BLIND {cls}: n={len(bdf)} tasks={len(per_task)} "
            f"tasks_multi_gen={(per_task.n_gen > 1).sum()} "
            f"blind_in_multi_gen_tasks={int(per_task[per_task.n_gen > 1].n_blind.sum())} "
            f"gen_counts={bdf.gen.value_counts().to_dict()} "
            f"top_tasks={per_task.sort_values('n_blind', ascending=False).head(5).to_dict('index')}"
        )

    # roster sensitivity numbers
    for cls in ERROR_CLASSES + ["correct"]:
        base0 = int((k_contains(roster16, cls) == 0).sum())
        line = [f"SENS {cls}: base_k0={base0}/{len(pos[cls])} ({base0/len(pos[cls]):.1%})"]
        for excl in (most_permissive, most_conservative):
            red = [d for d in roster16 if d != excl]
            n0 = int((k_contains(red, cls) == 0).sum())
            line.append(f"excl {excl}: k0={n0}/{len(pos[cls])} ({n0/len(pos[cls]):.1%})")
        print("; ".join(line))
    base0 = int((k_exact(roster16) == 0).sum())
    line = [f"SENS exact: base_k0={base0}/{N_CAND} ({base0/N_CAND:.1%})"]
    for excl in (most_permissive, most_conservative):
        red = [d for d in roster16 if d != excl]
        n0 = int((k_exact(red) == 0).sum())
        line.append(f"excl {excl}: k0={n0}/{N_CAND} ({n0/N_CAND:.1%})")
    print("; ".join(line))

    print("\ncase nomination strata:")
    print(
        nom_df.groupby(["stratum_id", "stratum"], as_index=False)
        .agg(eligible=("eligible_count", "max"), selected=("selected_count", "max"))
        .to_string(index=False)
    )
    print("\nDONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
