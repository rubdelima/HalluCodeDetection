#!/usr/bin/env python3
"""E07 - iterative revision: paired initial/final outcomes (Phase 6)."""
from __future__ import annotations
import csv, json, sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rq3_common as c

OUT = c.ROOT / "analysis/rq3_evidence_investigation/revision"
_EX = {}


def _worker(job):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import rq3_common as cc
    global _EX
    _, run = cc.evaluation_harness()
    task, code = job
    if not _EX:
        _EX = cc.examples_by_task()
    ex = _EX.get(task)
    if ex is None:
        return task, code, None, None, None, "EXAMPLES_NOT_AVAILABLE"
    res = run(code, ex, timeout_seconds=30)
    return task, code, [l.level_name for l in res.levels], res.tc_ok, res.tc_fail, res.exception_type


def evaluate_initial(items):
    jobs = [(r["task_id"], (r.get("rounds") or [{}])[0].get("code") or "") for r in items]
    out = {}
    with ProcessPoolExecutor(max_workers=8) as pool:
        for task, code, levels, ok, fail, exc in pool.map(_worker, jobs, chunksize=25):
            out[(task, code)] = dict(levels=(None if levels is None else tuple(sorted(levels))), tc_ok=ok, tc_fail=fail, exception_type=exc)
    return out


def transitions(initial, final):
    def cls(lbl):
        if set(lbl) == {"correct"}: return "correct"
        return "failing"
    a, b = cls(initial), cls(final)
    key = "both_correct" if a == b == "correct" else "correct_to_failing" if a == "correct" else \
          "failing_to_correct" if b == "correct" else "both_failing"
    return key


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    protocols = {"direct": c.PHASE6_DIRECT, "agentic": c.PHASE6_AGENTIC, "hosted": c.PHASE6_HOSTED}
    all_init = {}
    for name, path in protocols.items():
        rows = [json.loads(l) for l in path.open()]
        all_init[name] = evaluate_initial(rows)
    summary, per_model, per_row = [], [], []
    regressions = []
    for name, path in protocols.items():
        rows = [json.loads(l) for l in path.open()]
        cnt = Counter(); by_model = defaultdict(Counter); unresolved = 0
        for r in rows:
            init_code = (r.get("rounds") or [{}])[0].get("code") or ""
            final_code = r.get("final_code") or ""
            initial = all_init[name][(r["task_id"], init_code)]
            final_levels = c.labels(r["levels"]) if r.get("levels") else ()
            if initial["levels"] is None:
                unresolved += 1
                continue
            if not final_code.strip():
                unresolved += 1
                continue
            tr = transitions(initial["levels"], final_levels)
            cnt[tr] += 1; by_model[r["model"]][tr] += 1
            per_row.append(dict(protocol=name, model=r["model"], task_id=r["task_id"],
                                initial_labels="|".join(initial["levels"]), final_labels="|".join(final_levels),
                                transition=tr, initial_tc_ok=initial["tc_ok"], initial_tc_fail=initial["tc_fail"],
                                initial_exception=initial["exception_type"],
                                final_exception=r.get("exception_type"), final_stage=r.get("failure_stage")))
            if tr == "correct_to_failing":
                regressions.append(dict(protocol=name, model=r["model"], task_id=r["task_id"],
                                        initial_labels="|".join(initial["levels"]), final_labels="|".join(final_levels),
                                        final_exception=r.get("exception_type"), final_stage=r.get("failure_stage"),
                                        final_evidences=(r["levels"][0]["evidences"][:3] if r.get("levels") else [])))
        summary.append(dict(protocol=name, rows=len(rows), evaluated=sum(cnt.values()), unresolved=unresolved, **cnt))
        for m, cc in sorted(by_model.items()):
            per_model.append(dict(protocol=name, model=m, evaluated=sum(cc.values()), **cc))
    c.write_csv(OUT / "RQ3-initial-final-transitions.csv", summary)
    c.write_csv(OUT / "RQ3-per-model-outcomes.csv", per_model)
    c.write_csv(OUT / "RQ3-revision-effects.csv", per_row)
    c.write_csv(OUT / "RQ3-regressions.csv", regressions)
    print(json.dumps({"summary": summary, "regressions": len(regressions)}, indent=1))


if __name__ == "__main__":
    main()
