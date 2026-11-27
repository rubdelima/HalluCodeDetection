#!/usr/bin/env python3
"""E10a - independent recomputation of static, complementarity and feedback metrics."""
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


def majority(values):
    top = Counter(values).most_common()
    return None if len(top) > 1 and top[0][1] == top[1][1] else top[0][0]


def met(pairs):
    tp = sum(1 for y, p in pairs if y and p); fp = sum(1 for y, p in pairs if p and not y)
    fn = sum(1 for y, p in pairs if y and not p); tn = sum(1 for y, p in pairs if not y and not p)
    return dict(tp=tp, fp=fp, fn=fn, tn=tn,
                precision=(round(tp / (tp + fp), 6) if tp + fp else None),
                recall=(round(tp / (tp + fn), 6) if tp + fn else None))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    db = c.dataset_base()
    disc = []
    # ---- static recomputation
    rows5 = [json.loads(l) for l in c.PHASE5.open()]
    for scope, pred in (("test", lambda r: bool(r["is_test"])), ("corpus", lambda r: not bool(r["is_test"]))):
        for tool, target in (("compile", "syntax"), ("pyright", "runtime")):
            sel = [r for r in rows5 if r["tool"] == tool and pred(r)]
            m = met([(bool(r[f"expected_{target}"]), bool(r[f"predicted_{target}"])) for r in sel])
            disc.append(dict(area="static", scope=scope, key=f"{tool}:{target}", **m))
    # ---- independent phase4 parsing
    dump = json.loads((c.SPLIT_DUMP).read_text())["test"]
    idx = {i: (d["task_id"], d["code_sha"], tuple(sorted(d["levels"]))) for i, d in enumerate(dump)}
    p4 = defaultdict(list)
    for line in c.PHASE4.open():
        r = json.loads(line)
        task, sha, exp = idx[r["sample_index"]]
        p4[(r["model_id"], task, sha)].append(parse(r["predicted_levels"]))
    p4m = {k: majority(v) for k, v in p4.items()}
    # phase7
    p7 = {}
    for path in (c.PHASE7_LOCAL, c.PHASE7_HOSTED):
        for line in path.open():
            r = json.loads(line)
            task, _, gen = c.sample_parts(r["sample_id"])
            base = db.get((task, gen))
            if not base: continue
            p7[(r["model_id"], task, c.sha(base["code"]), gen)] = parse(r["predicted_levels"])
    # group phase4 by (model, task, sha) -> candidates per generator
    cands = defaultdict(dict)  # (model, task, sha) -> {gen: before}
    for (model, task, sha), before in p4m.items():
        gens = [g for (t, s, g) in [(k[1], k[2], k[3]) for k in p7 if k[0] == model] if t == task and s == sha]
        for g in sorted(set(gens)):
            cands[(model, task, sha)][g] = before
    # metrics per model
    cond = []
    ref_by = {}
    for (model, task, sha), gmap in cands.items():
        ref_by[(task, sha)] = idx[next(i for i in idx if idx[i][0] == task and idx[i][1] == sha)][2]
    for model in sorted({k[0] for k in cands}):
        before_pairs, after_pairs = [], []
        for (m, task, sha), gmap in cands.items():
            if m != model: continue
            y = ref_by[(task, sha)]
            for g, before in gmap.items():
                after = p7.get((model, task, sha, g))
                if after is None or before is None: continue
                before_pairs.append((alert(y), alert(before)))
                after_pairs.append((alert(y), alert(after)))
        b, a = met(before_pairs), met(after_pairs)
        cond.append(dict(model=model, n=len(before_pairs), before_tp=b["tp"], before_fp=b["fp"],
                         after_tp=a["tp"], after_fp=a["fp"], before_recall=b["recall"], after_recall=a["recall"]))
    c.write_csv(OUT / "RQ3-metric-crosschecks.csv", disc)
    c.write_csv(OUT / "RQ3-feedback-crosschecks.csv", cond)
    # ---- task-clustered bootstrap of feedback deltas (exact and alert recall)
    tasks = sorted({k[1] for k in cands})
    by_task = defaultdict(list)
    for k, gmap in cands.items():
        by_task[k[1]].append(k)
    rng = random.Random(20261124)
    per_model_deltas = defaultdict(list)
    for (model, task, sha), gmap in cands.items():
        y = ref_by[(task, sha)]
        for g, before in gmap.items():
            after = p7.get((model, task, sha, g))
            if after is None or before is None: continue
            per_model_deltas[model].append((task, int(before == y), int(after == y),
                                            alert(y), int(alert(before)), int(alert(after))))
    boot = []
    for model, recs in per_model_deltas.items():
        tgroups = defaultdict(list)
        for rec in recs: tgroups[rec[0]].append(rec)
        def delta(pick):
            n = ex_b = ex_a = tp_b = fp_b = fn_b = tp_a = fn_a = 0
            for t in pick:
                for _, b, a, yf, pb, pa in tgroups[t]:
                    n += 1; ex_b += b; ex_a += a
                    if yf and pb: tp_b += 1
                    elif pb: fp_b += 1
                    elif yf: fn_b += 1
                    if yf and pa: tp_a += 1
                    elif pa: fn_a += 1
            rec_b = tp_b / (tp_b + fn_b) if tp_b + fn_b else None
            rec_a = tp_a / (tp_a + fn_a) if tp_a + fn_a else None
            return (ex_a - ex_b) / n, (rec_a - rec_b) if None not in (rec_a, rec_b) else None
        point = delta(tasks)
        draws = []
        for _ in range(2000):
            pick = [tasks[rng.randrange(len(tasks))] for _ in tasks]
            draws.append(delta(pick))
        ex = sorted(d[0] for d in draws); rc = sorted(d[1] for d in draws if d[1] is not None)
        boot.append(dict(model=model, exact_delta=round(point[0], 6),
                         exact_ci_low=round(ex[int(0.025 * len(ex))], 6), exact_ci_high=round(ex[int(0.975 * len(ex)) - 1], 6),
                         recall_delta=(None if point[1] is None else round(point[1], 6)),
                         recall_ci_low=(None if not rc else round(rc[int(0.025 * len(rc))], 6)),
                         recall_ci_high=(None if not rc else round(rc[int(0.975 * len(rc)) - 1], 6))))
    c.write_csv(OUT / "RQ3-statistical-results.csv", boot)
    print(json.dumps({"crosschecks": len(disc), "feedback_models": len(cond), "bootstrap_models": len(boot)}, indent=1))


if __name__ == "__main__":
    main()
