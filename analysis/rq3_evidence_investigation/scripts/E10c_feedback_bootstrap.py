#!/usr/bin/env python3
"""E10c - correct task-clustered bootstrap for feedback deltas (replaces E10a's bootstrap)."""
from __future__ import annotations
import json, random, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rq3_common as c

OUT = c.ROOT / "analysis/rq3_evidence_investigation/validation"
LEVELS = set(c.LEVELS)


def parse(raw):
    if raw is None: return ()
    if isinstance(raw, str):
        if raw.startswith("["):
            try: raw = json.loads(raw.replace("'", '"'))
            except Exception: return ()
    return tuple(sorted(x for x in raw if x in LEVELS))


def alert(l): return any(x in l for x in ("syntax", "runtime", "functional"))


def maj(v):
    t = Counter(v).most_common()
    return None if len(t) > 1 and t[0][1] == t[1][1] else t[0][0]


def main():
    db = c.dataset_base()
    dump = json.loads(c.SPLIT_DUMP.read_text())["test"]
    idx = {i: (d["task_id"], d["code_sha"], tuple(sorted(d["levels"]))) for i, d in enumerate(dump)}
    p4 = defaultdict(list)
    for line in c.PHASE4.open():
        r = json.loads(line)
        task, sha, _ = idx[r["sample_index"]]
        p4[(r["model_id"], task, sha)].append(parse(r["predicted_levels"]))
    p4m = {k: maj(v) for k, v in p4.items()}
    p7 = {}
    for path in (c.PHASE7_LOCAL, c.PHASE7_HOSTED):
        for line in path.open():
            r = json.loads(line)
            task, _, gen = c.sample_parts(r["sample_id"])
            base = db.get((task, gen))
            if not base: continue
            p7[(r["model_id"], task, c.sha(base["code"]), gen)] = parse(r["predicted_levels"])
    recs = defaultdict(list)
    for (model, task, sha), before in p4m.items():
        y = idx[next(i for i in idx if idx[i][0] == task and idx[i][1] == sha)][2]
        gens = [g for (m, t, s, g) in p7 if (m, t, s) == (model, task, sha)]
        for g in gens:
            after = p7[(model, task, sha, g)]
            if before is None: continue
            recs[model].append((task, int(before == y), int(after == y),
                                int(alert(y)), int(alert(before)), int(alert(after))))
    rng = random.Random(20261124)
    out = []
    for model, rows in sorted(recs.items()):
        by_task = defaultdict(list)
        for r in rows: by_task[r[0]].append(r)
        tasks = sorted(by_task)
        def point(pick):
            n = exb = exa = tpb = fnb = tpa = fna = 0
            for t in pick:
                for _, b, a, yf, pb, pa in by_task[t]:
                    n += 1; exb += b; exa += a
                    if yf and pb: tpb += 1
                    elif yf and not pb: fnb += 1
                    if yf and pa: tpa += 1
                    elif yf and not pa: fna += 1
            return ((exa - exb) / n,
                    (tpa / (tpa + fna) - tpb / (tpb + fnb)) if tpb + fnb and tpa + fna else None,
                    len(by_task))
        ex_p, rc_p, _ = point(tasks)
        ex_d, rc_d = [], []
        for _ in range(2000):
            pick = [tasks[rng.randrange(len(tasks))] for _ in tasks]
            e, r, _ = point(pick); ex_d.append(e)
            if r is not None: rc_d.append(r)
        ex_d.sort(); rc_d.sort()
        out.append(dict(model=model, n=len(rows), tasks=len(tasks),
                        exact_delta=round(ex_p, 6),
                        exact_ci_low=round(ex_d[int(0.025 * len(ex_d))], 6),
                        exact_ci_high=round(ex_d[int(0.975 * len(ex_d)) - 1], 6),
                        recall_delta=(None if rc_p is None else round(rc_p, 6)),
                        recall_ci_low=(None if not rc_d else round(rc_d[int(0.025 * len(rc_d))], 6)),
                        recall_ci_high=(None if not rc_d else round(rc_d[int(0.975 * len(rc_d)) - 1], 6))))
    c.write_csv(OUT / "RQ3-feedback-bootstrap.csv", out)
    print(json.dumps(out, indent=1)[:1500])


if __name__ == "__main__":
    main()
