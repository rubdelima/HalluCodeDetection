#!/usr/bin/env python3
"""V05 - revision denominators, cycles, cluster units and timeout rule."""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "analysis/rq3_evidence_investigation/scripts"))
import rq3_common as c

OUT = ROOT / "analysis/rq3_evidence_investigation/final_verification"
PROTO = {"direct": c.PHASE6_DIRECT, "agentic": c.PHASE6_AGENTIC, "hosted": c.PHASE6_HOSTED}


def main():
    ex_by = c.examples_by_task()
    out = []
    for name, path in PROTO.items():
        rows = [json.loads(l) for l in path.open()]
        attempted = len(rows)
        missing_task = [r for r in rows if r["task_id"] not in ex_by]
        missing_final = [r for r in rows if not (r.get("final_code") or "").strip()]
        evaluable = [r for r in rows if r["task_id"] in ex_by and (r.get("final_code") or "").strip()]
        cnt = Counter()
        for r in evaluable:
            lv = c.labels(r["levels"]) if r.get("levels") else ()
            cnt["correct" if set(lv) == {"correct"} else "failing"] += 1
        cycles = Counter(len(r.get("rounds") or []) for r in rows)
        capped = sum(1 for r in rows if len(r.get("rounds") or []) >= 5)
        single = sum(1 for r in rows if len(r.get("rounds") or []) == 1)
        out.append(dict(protocol=name, attempted=attempted, missing_task=len(missing_task),
                        missing_final=len(missing_final), evaluable=len(evaluable),
                        tasks=len({r["task_id"] for r in rows}),
                        evaluable_tasks=len({r["task_id"] for r in evaluable}),
                        mean_cycles=round(sum(k * v for k, v in cycles.items()) / attempted, 6),
                        capped=capped, single_cycle=single,
                        final_correct=cnt["correct"], final_failing=cnt["failing"],
                        cycles_json=json.dumps(dict(sorted(cycles.items())))))
    with (OUT / "tables/V05-revision-cohorts.csv").open("w", newline="", encoding="utf-8") as h:
        import csv
        w = csv.DictWriter(h, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    tr = list(__import__("csv").DictReader((ROOT / "analysis/rq3_evidence_investigation/revision/RQ3-initial-final-transitions.csv").open(encoding="utf-8")))
    checks = []
    for row in tr:
        f2c = int(row["failing_to_correct"]); c2f = int(row["correct_to_failing"])
        rate = (f2c - c2f) / int(row["evaluated"])
        checks.append(dict(protocol=row["protocol"], evaluated=row["evaluated"],
                           failing_to_correct=f2c, correct_to_failing=c2f,
                           net=f2c - c2f, net_rate=round(rate, 6)))
    with (OUT / "tables/V05-transition-checks.csv").open("w", newline="", encoding="utf-8") as h:
        import csv
        w = csv.DictWriter(h, fieldnames=list(checks[0])); w.writeheader(); w.writerows(checks)
    print(json.dumps({"cohorts": out, "transitions": checks, "timeout_seconds": 30}, indent=1))


if __name__ == "__main__":
    main()
