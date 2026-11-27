#!/usr/bin/env python3
"""V04 - case integrity audit and exact/alert outcome classification."""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "analysis/rq3_evidence_investigation/scripts"))
import rq3_common as c

OUT = ROOT / "analysis/rq3_evidence_investigation/final_verification"


def parse(s):
    return c.pipe_labels(s)


def main():
    reg = list(csv.DictReader((ROOT / "analysis/rq3_evidence_investigation/cases/RQ3-case-registry.csv").open(encoding="utf-8")))
    db = c.dataset_base()
    rows = []
    for r in reg:
        y = parse(r["reference"]); b = parse(r["before"]); a = parse(r["after"])
        exact_b = (b == y) if y else None; exact_a = (a == y) if y else None
        alert_b = c.alert(b); alert_a = c.alert(a); alert_y = c.alert(y) if y else None
        code = ""
        if r["candidate_key"]:
            task, sha, gen = r["candidate_key"].split(":", 1)[0], r["candidate_key"].split(":")[1], r["candidate_key"].split(":", 2)[2]
            base = db.get((task, gen)); code = base["code"] if base else ""
        rows.append(dict(case_id=r["case_id"], stratum=r["stratum"], model=r["model"], task_id=r["task_id"],
                         reference=r["reference"], before=r["before"], after=r["after"],
                         exact_before=exact_b, exact_after=exact_a, alert_before=alert_b, alert_after=alert_a,
                         alert_reference=alert_y, fences=("```" in code) if code else "",
                         compile_ok=r["compile_ok"], pyright_ok=r["pyright_ok"],
                         evidence=(r["reference_evidence"] or "")[:200]))
    with (OUT / "tables/V04-case-audit.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(json.dumps(rows, indent=1)[:3500])


if __name__ == "__main__":
    main()
