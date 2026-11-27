#!/usr/bin/env python3
"""Assemble the validated tables and the claim ledger from the S1-S6 audit outputs."""
from __future__ import annotations
import csv
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "analysis/rq2_evidence_investigation"
T = BASE / "tables"


def main():
    T.mkdir(parents=True, exist_ok=True)
    # 1. conditions + baseline row
    cond = pd.read_csv(BASE / "audit_metrics/RQ2-metrics-recomputed.csv")
    cond = cond.rename(columns={"alert_precision": "alert_precision", "alert_recall": "alert_recall"})
    base_row = pd.DataFrame([{
        "condition": "always-correct rule (analytical reference)", "n_candidates": 1243,
        "exact_n": 900, "exact": 0.724055, "macro_f1": 0.209986,
        "alert_tp": 0, "alert_fp": 0, "alert_fn": 343, "alert_tn": 900,
        "alert_precision": None, "alert_recall": 0.0, "alert_fpr": 0.0,
        "false_alarms": 0, "missed": 343,
        "row_unit_exact": 0.724055, "row_minus_candidate": 0.0, "replicas_unanimous": None}])
    out = pd.concat([base_row, cond], ignore_index=True)
    out.to_csv(T / "RQ2-conditions-validated.csv", index=False)
    pd.read_csv(BASE / "audit_metrics/RQ2-baseline-arithmetic.csv").to_csv(T / "RQ2-baseline-validated.csv", index=False)
    # 2. transitions merged
    ex = pd.read_csv(BASE / "audit_transitions/RQ2-exact-transitions.csv")
    al = pd.read_csv(BASE / "audit_transitions/RQ2-alert-transitions.csv")
    pd.merge(ex, al, on="condition", how="outer").to_csv(T / "RQ2-transitions-validated.csv", index=False)
    pd.read_csv(BASE / "audit_transitions/RQ2-transition-crosswalk.csv").to_csv(T / "RQ2-crosswalk-validated.csv", index=False)
    pd.read_csv(BASE / "audit_transitions/RQ2-transition-concentration.csv").to_csv(T / "RQ2-concentration-validated.csv", index=False)
    # 3. statistics
    pd.read_csv(BASE / "audit_statistics/RQ2-bootstrap-recheck.csv").to_csv(T / "RQ2-bootstrap-validated.csv", index=False)
    pd.read_csv(BASE / "audit_statistics/RQ2-clustering-diagnostics.csv").to_csv(T / "RQ2-clustering-validated.csv", index=False)
    pd.read_csv(BASE / "audit_statistics/RQ2-mcnemar.csv").to_csv(T / "RQ2-mcnemar-validated.csv", index=False)
    # 4. labels and training
    pd.read_csv(BASE / "audit_labels/RQ2-label-sensitivity.csv").to_csv(T / "RQ2-label-sensitivity-validated.csv", index=False)
    pd.read_csv(BASE / "audit_training/RQ2-retained-mapping.csv").to_csv(T / "RQ2-training-provenance-validated.csv", index=False)
    # 5. case table (validated set with replacement)
    cases = [
        dict(case="RQ2-C01R", task="Mbpp/238", generator="qwen2.5-coder:32b", reference="correct (105/105 tests)",
             base="syntax", fine_tuned="all four correct", fenced="no", mechanism="false syntax alarm, verified non-fenced"),
        dict(case="RQ2-C02", task="Mbpp/592", generator="qwen3-coder:30b", reference="correct (106/106 tests)",
             base="functional", fine_tuned="all four correct", fenced="yes", mechanism="false functional alarm; raw-vs-normalized caveat"),
        dict(case="RQ2-C03", task="Mbpp/794", generator="glm-4.7-flash:latest", reference="functional (50 failures)",
             base="correct", fine_tuned="best and weighted functional", fenced="yes", mechanism="failure newly detected"),
        dict(case="RQ2-C05", task="Mbpp/391", generator="devstral-small-2:24b", reference="runtime (IndexError)",
             base="runtime", fine_tuned="all four correct", fenced="yes", mechanism="detected failure lost"),
        dict(case="RQ2-C06", task="Mbpp/227", generator="qwen2.5-coder:32b", reference="runtime (AttributeError)",
             base="functional", fine_tuned="all four correct", fenced="no", mechanism="all five wrong; runtime never named"),
    ]
    pd.DataFrame(cases).to_csv(T / "RQ2-cases-validated.csv", index=False)
    print("written:", sorted(p.name for p in T.iterdir()))


if __name__ == "__main__":
    main()
