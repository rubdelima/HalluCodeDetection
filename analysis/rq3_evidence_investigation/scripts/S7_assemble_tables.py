#!/usr/bin/env python3
"""Assemble the validated RQ3 tables from the E01-E10 outputs."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

B = Path(__file__).resolve().parents[1]
T = B / "tables"
T.mkdir(exist_ok=True)


def main():
    tools = pd.read_csv(B / "static/RQ3-tool-metrics.csv")
    tools[tools.tool.isin(["compile", "pyright"])][
        ["scope", "tool", "target", "rows", "tp", "fp", "fn", "tn", "precision", "recall", "f1", "fpr", "npv", "status_errors"]
    ].to_csv(T / "RQ3-tool-metrics-validated.csv", index=False)

    pd.read_csv(B / "complementarity/RQ3-block-aggregates.csv").to_csv(T / "RQ3-complementarity-validated.csv", index=False)

    cond = pd.read_csv(B / "feedback/RQ3-condition-metrics.csv").rename(columns={"detector": "model"})
    boot = pd.read_csv(B / "validation/RQ3-feedback-bootstrap.csv").add_prefix("boot_").rename(columns={"boot_model": "model"})
    cond.merge(boot, on="model", how="left").to_csv(T / "RQ3-feedback-validated.csv", index=False)

    trans = pd.read_csv(B / "revision/RQ3-initial-final-transitions.csv")
    trans["net"] = trans["failing_to_correct"] - trans["correct_to_failing"]
    trans["net_rate"] = (trans["net"] / trans["evaluated"]).round(6)
    rb = pd.read_csv(B / "validation/RQ3-revision-bootstrap.csv").add_prefix("boot_").rename(columns={"boot_protocol": "protocol"})
    trans.merge(rb, on="protocol", how="left").to_csv(T / "RQ3-revision-validated.csv", index=False)

    pd.read_csv(B / "cases/RQ3-case-registry.csv").to_csv(T / "RQ3-cases-validated.csv", index=False)
    pd.read_csv(B / "taxonomy/RQ3-subtype-counts.csv").to_csv(T / "RQ3-subtypes-validated.csv", index=False)
    pd.read_csv(B / "revision/RQ3-cycle-histogram.csv").to_csv(T / "RQ3-cycles-validated.csv", index=False)
    print("written", sorted(p.name for p in T.iterdir()))


if __name__ == "__main__":
    main()
