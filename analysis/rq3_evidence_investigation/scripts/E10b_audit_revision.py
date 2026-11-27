#!/usr/bin/env python3
"""E10b - independent audit of the revision transitions and clustered uncertainty."""
from __future__ import annotations
import csv, json, random, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rq3_common as c

OUT = c.ROOT / "analysis/rq3_evidence_investigation/validation"
PROTO = {"direct": c.PHASE6_DIRECT, "agentic": c.PHASE6_AGENTIC, "hosted": c.PHASE6_HOSTED}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    effects = list(csv.DictReader((c.ROOT / "analysis/rq3_evidence_investigation/revision/RQ3-revision-effects.csv").open(encoding="utf-8")))
    # arithmetic identities
    checks = []
    for name in PROTO:
        rows = [r for r in effects if r["protocol"] == name]
        cnt = Counter(r["transition"] for r in rows)
        total = sum(cnt.values())
        checks.append(dict(protocol=name, rows=len(rows), transitions=total,
                           sums_ok=(total == len(rows)),
                           both_correct=cnt["both_correct"], both_failing=cnt["both_failing"],
                           failing_to_correct=cnt["failing_to_correct"], correct_to_failing=cnt["correct_to_failing"],
                           net=cnt["failing_to_correct"] - cnt["correct_to_failing"]))
    # independent sample re-evaluation
    rng = random.Random(20261124)
    sample = rng.sample(effects, 150)
    _, run = c.evaluation_harness(); ex_by = c.examples_by_task()
    raw = {}
    for name, path in PROTO.items():
        raw[name] = {json.loads(l)["task_id"] + "|" + json.loads(l)["model"]: json.loads(l) for l in path.open()}
    mismatches = []
    for r in sample:
        key = r["task_id"] + "|" + r["model"]
        row = raw[r["protocol"]].get(key)
        if row is None or r["task_id"] not in ex_by:
            continue
        code = (row.get("rounds") or [{}])[0].get("code") or ""
        res = run(code, ex_by[r["task_id"]], timeout_seconds=30)
        initial = tuple(sorted(l.level_name for l in res.levels))
        if "|".join(initial) != r["initial_labels"]:
            mismatches.append(dict(protocol=r["protocol"], task_id=r["task_id"], model=r["model"],
                                   e07=r["initial_labels"], audit="|".join(initial)))
        final = c.labels(row["levels"]) if row.get("levels") else ()
        if "|".join(final) != r["final_labels"]:
            mismatches.append(dict(protocol=r["protocol"], task_id=r["task_id"], model=r["model"],
                                   e07_final=r["final_labels"], audit_final="|".join(final)))
    c.write_csv(OUT / "RQ3-revision-crosschecks.csv", checks + [dict(protocol="sample", rows=len(sample), transitions=len(sample),
                                                                    sums_ok="", both_correct="", both_failing="",
                                                                    failing_to_correct=len(mismatches), correct_to_failing="",
                                                                    net="")])
    c.write_csv(OUT / "RQ3-revision-mismatches.csv", mismatches)
    # task-clustered bootstrap for the net correctness delta per protocol
    boot = []
    for name in PROTO:
        rows = [r for r in effects if r["protocol"] == name]
        by_task = defaultdict(list)
        for r in rows: by_task[r["task_id"]].append(r)
        tasks = sorted(by_task)
        def delta(pick):
            n = gain = loss = 0
            for t in pick:
                for r in by_task[t]:
                    n += 1
                    if r["transition"] == "failing_to_correct": gain += 1
                    elif r["transition"] == "correct_to_failing": loss += 1
            return (gain - loss) / n if n else 0.0
        point = delta(tasks); draws = []
        for _ in range(2000):
            pick = [tasks[rng.randrange(len(tasks))] for _ in tasks]
            draws.append(delta(pick))
        draws.sort()
        boot.append(dict(protocol=name, tasks=len(tasks), evaluated=len(rows), net_delta=round(point, 6),
                         ci_low=round(draws[int(0.025 * len(draws))], 6),
                         ci_high=round(draws[int(0.975 * len(draws)) - 1], 6)))
    c.write_csv(OUT / "RQ3-revision-bootstrap.csv", boot)
    print(json.dumps({"arithmetic": checks, "sample_mismatches": len(mismatches), "bootstrap": boot}, indent=1))


if __name__ == "__main__":
    main()
