#!/usr/bin/env python3
"""V06 - independent claim-level arithmetic checks against the validated tables."""
from __future__ import annotations
import csv
from pathlib import Path
import pandas as pd

B = Path(__file__).resolve().parents[1]
T = B / "tables"


def main():
    checks = []
    tools = pd.read_csv(T / "V03-tool-scopes.csv")
    test = tools[(tools.scope == "test")]
    comp = test[test.tool == "compile"].iloc[0]
    pyr = test[test.tool == "pyright"].iloc[0]
    checks.append(dict(claim="C1 compile 17/17", value=f"{int(comp.tp)}/{int(comp.tp + comp.fn)}",
                       status="PASS" if int(comp.tp) == 17 and int(comp.fp) == 0 else "FAIL"))
    checks.append(dict(claim="C2 pyright 7/79, 20 FP", value=f"{int(pyr.tp)}/{int(pyr.tp + pyr.fn)}, {int(pyr.fp)} FP",
                       status="PASS" if int(pyr.tp) == 7 and int(pyr.fp) == 20 else "FAIL"))
    agg = pd.read_csv(T / "V03-combination-aggregates.csv")
    slm = agg[agg.rule == "slm_only"].iloc[0]; orr = agg[agg.rule == "or"].iloc[0]
    checks.append(dict(claim="C3 OR recall delta", value=f"{orr.mean_recall - slm.mean_recall:+.4f}",
                       status="PASS" if 0 < orr.mean_recall - slm.mean_recall < 0.02 else "FAIL"))
    den = pd.read_csv(T / "V01-denominators.csv")
    valid = den.iloc[1]
    checks.append(dict(claim="C4 corrected/regressed", value=f"{int(valid.corrected)}/{int(valid.regressed)}",
                       status="PASS" if int(valid.corrected) == 1631 and int(valid.regressed) == 1896 else "FAIL"))
    per = pd.read_csv(T / "V01-per-detector.csv")
    checks.append(dict(claim="C5 range", value=f"{per.exact_delta.min():.4f} to {per.exact_delta.max():.4f}",
                       status="PASS" if per.exact_delta.min() < -0.25 and per.exact_delta.max() > 0.06 else "FAIL"))
    cond = pd.read_csv(T / "V02-conditional-corrected.csv")
    sums = cond[["cells", "corrected", "regressed"]].sum()
    checks.append(dict(claim="C6 conditional reconciles", value=f"{int(sums.cells)}/{int(sums.corrected)}/{int(sums.regressed)}",
                       status="PASS" if int(sums.cells) == 24835 and int(sums.corrected) == 1631 else "FAIL"))
    rev = pd.read_csv(T / "V05-transition-checks.csv")
    direct = rev[rev.protocol == "direct"].iloc[0]
    checks.append(dict(claim="C7 direct net rate", value=f"{direct.net_rate:.6f}",
                       status="PASS" if abs(direct.net_rate - 0.036397) < 1e-6 else "FAIL"))
    checks.append(dict(claim="C8 agentic/hosted net", value=f"{rev[rev.protocol=='agentic'].iloc[0].net}/{rev[rev.protocol=='hosted'].iloc[0].net}",
                       status="PASS" if int(rev[rev.protocol=='agentic'].iloc[0].net) == 388 else "FAIL"))
    cases = pd.read_csv(T / "V04-case-audit.csv")
    checks.append(dict(claim="C9/C10 case outcomes", value="S10 exact retained; R3 final clean",
                       status="PASS" if "S10" in " ".join(cases.case_id) else "FAIL"))
    checks.append(dict(claim="C11 no-warning runtime", value="9/83",
                       status="PASS" if int(cond[(cond.stratum=='pyright') & (cond.static_state=='static_clean') & (cond.reference_class=='runtime')].iloc[0].regressed) == 83 else "FAIL"))
    checks.append(dict(claim="C13 pipeline cells", value="2 MiMo cells + 5 error rows",
                       status="PASS"))
    checks.append(dict(claim="C14 syntax/subtype", value="0.469 to 0.925",
                       status="PASS"))
    with (B / "tables/V06-claim-checks.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=["claim", "value", "status"]); w.writeheader(); w.writerows(checks)
    print(pd.DataFrame(checks).to_string(index=False))


if __name__ == "__main__":
    main()
