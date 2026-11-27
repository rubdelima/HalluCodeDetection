"""A09 — task-clustered bootstrap for the three mandated contrasts.

Method (identical for every contrast):
  * unit of observation: candidate (majority of the 3 rationale replicas);
  * cluster: task_id (113 clusters; 1,243 candidates, 11 per task);
  * resampling: 10,000 draws with replacement over the 113 tasks, seed 20261124;
  * paired: both sides of a contrast are computed on the SAME resampled tasks;
  * interval: percentile 2.5 / 97.5 of the bootstrap distribution;
  * no hypothesis test, no multiplicity adjustment: these are descriptive,
    post-hoc-selected contrasts and are reported as exploratory.

Run: /tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A09_bootstrap.py
Writes: verification/A09-confidence-intervals.csv and /tmp/a09_ci.json
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import A09_common as C  # noqa: E402

OUT = C.INV / "verification"
SEED = 20261124
N_DRAWS = 10_000


def per_task_counts(units, tasks_index):
    """(sum_exact, sum_n) arrays indexed by task for a candidate-unit block."""
    e = np.zeros(len(tasks_index))
    n = np.zeros(len(tasks_index))
    for _key, task, E, P, _x in units:
        i = tasks_index[task]
        n[i] += 1
        if set(P) and set(P) == set(E):
            e[i] += 1
    return e, n


def per_task_alert(units, tasks_index):
    tp = np.zeros(len(tasks_index))
    fp = np.zeros(len(tasks_index))
    for _key, task, E, P, _x in units:
        i = tasks_index[task]
        alert = bool(set(P) & C.ERROR_LABELS)
        fail = bool(set(E) & C.ERROR_LABELS)
        if alert and fail:
            tp[i] += 1
        elif alert and not fail:
            fp[i] += 1
    return tp, fp


def boot_ratio(num, den, idx):
    return num[idx].sum(axis=1) / den[idx].sum(axis=1)


def summarise(name, point, draws, method, extra):
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {
        "contrast_id": name,
        "point_estimate": point,
        "ci_low": float(lo),
        "ci_high": float(hi),
        "ci_method": method,
        "n_resamples": N_DRAWS,
        "n_clusters": len(draws) and extra["n_clusters"],
        "seed": SEED,
        "unit": extra["unit"],
        "n_units": extra["n_units"],
        "interpretation": extra["interpretation"],
        "notes": extra.get("notes", ""),
        "p_point_gt_0": float((draws > 0).mean()),
    }


def main():
    cands = C.load_candidates()
    rows = C.load_rows()
    tasks = sorted({r["task"] for r in rows})
    tix = {t: i for i, t in enumerate(tasks)}

    units = {det: C.aggregate([r for r in rows if r["det"] == det], "candidate_majority")
             for det in {r["det"] for r in rows}}

    gen16 = sorted(
        det for det in units
        if det in {
            r["det"] for r in rows if r["role"] in {"hosted", "general_hf_gemma", "general_local"}
        }
    )
    acc = {}
    for det in units:
        e, n = per_task_counts(units[det], tix)
        acc[det] = (e, n, e.sum() / n.sum())

    ranked = sorted(gen16, key=lambda d: -acc[d][2])
    best, second = ranked[0], ranked[1]

    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(tasks), size=(N_DRAWS, len(tasks)))

    out = []

    # -------------------------------------------------- C1 best vs second-best
    eA, nA, pA = acc[best]
    eB, nB, pB = acc[second]
    draws = boot_ratio(eA, nA, idx) - boot_ratio(eB, nB, idx)
    # descriptive: per-task sign of the difference
    task_diff = eA / nA - eB / nB
    out.append(
        summarise(
            "C1-exact-best-vs-second-best-general",
            float(pA - pB),
            draws,
            "paired task-clustered percentile bootstrap",
            {
                "n_clusters": len(tasks),
                "unit": "candidate_majority",
                "n_units": int(nA.sum()),
                "interpretation": "inferential-looking but post-hoc selected after ranking; treat as exploratory",
                "notes": (
                    f"{best} ({eA.sum():.0f}/{nA.sum():.0f}={pA:.4f}) minus "
                    f"{second} ({eB.sum():.0f}/{nB.sum():.0f}={pB:.4f}); "
                    f"tasks where A>B: {int((task_diff > 0).sum())}, A<B: {int((task_diff < 0).sum())}, "
                    f"tie: {int((task_diff == 0).sum())}"
                ),
            },
        )
    )

    # ------------------------------------- C2 self-detection vs other detectors
    local = sorted(
        d for d in units if d in {r["det"] for r in rows if r["role"] == "general_local"}
    )
    preds = C.candidate_predictions(rows)
    anyfail = {
        det: {cand: bool(set(P) & C.ERROR_LABELS) for cand, (_t, _E, P) in preds[det].items()}
        for det in local
    }
    own_fail = [k for k, c in cands.items() if set(c["reference"]) & C.ERROR_LABELS]
    # sum_diff and n per task
    sd = np.zeros(len(tasks))
    sc = np.zeros(len(tasks))
    diff_rows = []
    for cand in own_fail:
        g = cands[cand]["generator_model"]
        if g not in local:
            continue
        others = [d for d in local if d != g]
        selfv = float(anyfail[g][cand])
        otherv = float(np.mean([anyfail[d][cand] for d in others]))
        i = tix[cands[cand]["task_id"]]
        sd[i] += selfv - otherv
        sc[i] += 1
        diff_rows.append((cand, g, selfv, otherv))
    point = sd.sum() / sc.sum()
    draws = sd[idx].sum(axis=1) / sc[idx].sum(axis=1)
    n_self_flag = sum(1 for _c, _g, s, _o in diff_rows if s >= 0.5)
    out.append(
        summarise(
            "C2-self-detection-anyfail-vs-10-local-others",
            float(point),
            draws,
            "paired task-clustered percentile bootstrap",
            {
                "n_clusters": len(tasks),
                "unit": "candidate_majority (own-failure candidates)",
                "n_units": int(sc.sum()),
                "interpretation": "matched on the identical candidate; descriptive, not causal",
                "notes": (
                    f"self flags {n_self_flag}/{int(sc.sum())} = {n_self_flag / sc.sum():.4f}; "
                    f"other mean = {(n_self_flag - sd.sum()) / sc.sum():.4f}; "
                    f"exact pooled diff = {point * 100:.2f} pp (A08 reports -5.3 pp; its own components "
                    "63.6 and 68.8 are consistent with -5.2); "
                    "others = unweighted mean over the 10 other local detectors, pooled over candidates"
                ),
            },
        )
    )

    # also the exact-set variant A08 reports
    em_map = {
        det: {cand: bool(set(P)) and set(P) == set(E) for cand, (_t, E, P) in preds[det].items()}
        for det in local
    }
    sd2 = np.zeros(len(tasks))
    sc2 = np.zeros(len(tasks))
    for cand in own_fail:
        g = cands[cand]["generator_model"]
        others = [d for d in local if d != g]
        i = tix[cands[cand]["task_id"]]
        sd2[i] += float(em_map[g][cand]) - float(np.mean([em_map[d][cand] for d in others]))
        sc2[i] += 1
    draws2 = sd2[idx].sum(axis=1) / sc2[idx].sum(axis=1)
    out.append(
        summarise(
            "C2b-self-exactset-vs-10-local-others",
            float(sd2.sum() / sc2.sum()),
            draws2,
            "paired task-clustered percentile bootstrap",
            {
                "n_clusters": len(tasks),
                "unit": "candidate_majority (own-failure candidates)",
                "n_units": int(sc2.sum()),
                "interpretation": "descriptive, not causal (A08 comparator)",
            },
        )
    )

    # ------------------------------------- C3 alert precision highest vs typical
    tp, fp = {}, {}
    prec = {}
    for det in gen16:
        a, b = per_task_alert(units[det], tix)
        tp[det], fp[det] = a, b
        prec[det] = a.sum() / (a.sum() + b.sum())
    hi = max(gen16, key=lambda d: prec[d])
    order = sorted(gen16, key=lambda d: prec[d])
    typical = order[len(order) // 2]  # upper median of the 16
    d3 = boot_ratio(tp[hi], tp[hi] + fp[hi], idx) - boot_ratio(tp[typical], tp[typical] + fp[typical], idx)
    out.append(
        summarise(
            "C3-alert-precision-highest-vs-typical",
            float(prec[hi] - prec[typical]),
            d3,
            "paired task-clustered percentile bootstrap",
            {
                "n_clusters": len(tasks),
                "unit": "candidate_majority",
                "n_units": int(tp[hi].sum() + fp[hi].sum()),
                "interpretation": "the 'typical' detector is chosen after ranking; exploratory",
                "notes": (
                    f"highest {hi} = {tp[hi].sum():.0f}/{tp[hi].sum() + fp[hi].sum():.0f} = {prec[hi]:.4f}; "
                    f"typical (median of 16) {typical} = {prec[typical]:.4f}; "
                    f"median precision of the 16 = {float(np.median([prec[d] for d in gen16])):.4f}"
                ),
            },
        )
    )

    # ------------------------- C4 descriptive: row vs candidate-majority bound
    rows_units = {det: C.aggregate([r for r in rows if r["det"] == det], "row") for det in units}
    gaps = []
    for det in units:
        e, n = per_task_counts(rows_units[det], tix)
        gaps.append(abs(e.sum() / n.sum() - acc[det][2]))
    out.append(
        {
            "contrast_id": "C4-row-vs-candidate-max-abs-gap",
            "point_estimate": float(max(gaps)),
            "ci_low": "n/a",
            "ci_high": "n/a",
            "ci_method": "none (definitional bound, no resampling)",
            "n_resamples": "n/a",
            "n_clusters": len(tasks),
            "seed": "n/a",
            "unit": "row vs candidate_majority",
            "n_units": "20 detectors",
            "interpretation": "descriptive",
            "notes": "largest |row acc - candidate acc| across the 20 conditions",
            "p_point_gt_0": "n/a",
        }
    )

    cols = [
        "contrast_id", "point_estimate", "ci_low", "ci_high", "ci_method",
        "n_resamples", "n_clusters", "seed", "unit", "n_units",
        "interpretation", "notes", "p_point_gt_0",
    ]
    with open(OUT / "A09-confidence-intervals.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in out:
            w.writerow(r)

    with open("/tmp/a09_ci.json", "w", encoding="utf-8") as fh:
        json.dump(
            {
                "contrasts": out,
                "ranking_general16": [(d, acc[d][2]) for d in ranked],
                "alert_precision_general16": {d: prec[d] for d in order},
                "self_own_failures": len(own_fail),
                "max_row_candidate_gap": float(max(gaps)),
            },
            fh,
            indent=1,
        )
    for r in out:
        print(f"{r['contrast_id']:44s} point={r['point_estimate'] if isinstance(r['point_estimate'], str) else round(r['point_estimate'], 5)} "
              f"CI=({r['ci_low']}, {r['ci_high']})")
    print("wrote", OUT / "A09-confidence-intervals.csv")


if __name__ == "__main__":
    main()
