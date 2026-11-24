"""A4.5 - Timeout class, parse-failure denominators, OOM indices, Phase-7 pairing.

Usage: uv run python sqj/revisao/scripts/a4_05_timeout_parse_phase7.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a4_lib import EVALPLUS, LEVELS, OUT, PHASE7, iter_jsonl, level_names, load_rows, pct, table  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SPLIT = ROOT / "sqj" / "revisao" / "a4_split_dump.json"


def load_jsonl(path: Path):
    return [json.loads(l) for l in path.open() if l.strip()]


def main() -> None:
    rows = load_rows()
    split = json.load(SPLIT.open())
    test_tasks = {r["task_id"] for r in split["test"]}

    # ---------------------------------------------------------------- timeout
    to = [r for r in rows if (r.get("exception_type") or "") == "Timeout"]
    to_test = [r for r in to if r["task_id"] in test_tasks]
    to_test_uniq = {(r["task_id"], r["model"]) for r in to_test}
    rt = [r for r in rows if "runtime" in level_names(r)]
    rt_test_uniq = {(r["task_id"], r["model"]) for r in rt if r["task_id"] in test_tasks}
    print("== Timeout ==")
    print(f"  corpus rows with exception_type == 'Timeout'   {len(to)}")
    print(f"  all of them labelled runtime?                  "
          f"{all(level_names(r) == {'runtime'} for r in to)}")
    print(f"  corpus rows labelled runtime                   {len(rt)}")
    print(f"  test-side runtime rows (judge replicas)        {sum(1 for r in rt if r['task_id'] in test_tasks)}")
    print(f"  test-side runtime units (task, model)          {len(rt_test_uniq)}")
    print(f"  test-side timeout rows                         {len(to_test)}")
    print(f"  test-side timeout units                        {len(to_test_uniq)}")
    print(f"  timeout units concentrated in tasks            {len({r['task_id'] for r in to_test})}")
    print("  tasks with a timeout unit:")
    per_task = Counter(task for task, _ in to_test_uniq)
    for task, n in per_task.most_common():
        models = sorted({m for t, m in to_test_uniq if t == task})
        print(f"    {task:16s} units={n:2d} models={models}")
    print()
    print("== Counterfactual: TIMEOUT as a fifth class ==")
    print(f"  runtime rows      {len(rt):4d} -> {len(rt) - len(to):4d}")
    print(f"  timeout rows        0 -> {len(to):4d}")
    print(f"  rows that would become empty-predicted (runtime-only + timeout) "
          f"{sum(1 for r in to if level_names(r) == {'runtime'})}")
    print(f"  affected share of the runtime class            {pct(len(to), len(rt))}")
    print()

    # ------------------------------------------------------- parse treatment
    ev = load_jsonl(EVALPLUS / "evaluation_results.jsonl")
    print("== Phase-4 response-treatment accounting ==")
    total = len(ev)
    err = sum(1 for r in ev if r.get("error"))
    analysis = sum(1 for r in ev if (r.get("judge_response") or {}).get("analysis"))
    empty_pred = sum(1 for r in ev if not r.get("predicted_levels"))
    no_analysis = total - err - analysis
    print(f"  persisted rows                 {total}")
    print(f"  rows with error set            {err}   (excluded from run.py metrics)")
    print(f"  rows with parsed analysis      {analysis}")
    print(f"  rows without analysis          {no_analysis}  "
          f"({pct(no_analysis, total - err)} of valid rows) -> predicted_levels=[]")
    print(f"  rows with empty prediction     {empty_pred}")
    print("  NOTE: run.py counts every non-error row in total_responses and feeds")
    print("        predicted_levels=[] to add_classification_metrics for parse")
    print("        failures, so they are scored as false negatives on every class.")
    print()
    per_model = defaultdict(lambda: {"rows": 0, "err": 0, "no_analysis": 0, "empty_pred": 0})
    for r in ev:
        d = per_model[r["model_id"]]
        d["rows"] += 1
        if r.get("error"):
            d["err"] += 1
        elif not (r.get("judge_response") or {}).get("analysis"):
            d["no_analysis"] += 1
        if not r.get("predicted_levels"):
            d["empty_pred"] += 1
    print(table(
        ["model", "rows", "errors", "unparsed", "unparsed share", "empty pred"],
        [[m, d["rows"], d["err"], d["no_analysis"],
          pct(d["no_analysis"], d["rows"] - d["err"]), d["empty_pred"]]
         for m, d in sorted(per_model.items(), key=lambda kv: -kv[1]["no_analysis"])],
    ))
    print()

    # ------------------------------------------------------------- OOM rows
    print("== CUDA-OOM / invalid-index alignment ==")
    bad = {m: {r["sample_index"] for r in ev if r["model_id"] == m and r.get("error")}
           for m in {r["model_id"] for r in ev}}
    bad = {m: v for m, v in bad.items() if v}
    for m, v in sorted(bad.items()):
        print(f"  {m:52s} {sorted(v)}")
    sets = list(bad.values())
    print(f"  identical across all conditions: {all(s == sets[0] for s in sets)}")
    print(f"  distinct invalid indices: {len(set().union(*sets))}")
    print()

    # --------------------------------------------------------- Phase 7 join
    p7 = load_jsonl(PHASE7)
    print("== Phase-7 ==")
    print(f"  rows {len(p7)}   models {sorted({r['model_id'] for r in p7})}")
    print(f"  errors {sum(1 for r in p7 if r.get('error'))}")
    print(f"  unparsed {sum(1 for r in p7 if not (r.get('judge_response') or {}).get('analysis'))}")
    per = defaultdict(set)
    for r in p7:
        per[r["model_id"]].add(r["sample_id"])
    print(f"  distinct sample_id per model {[len(v) for v in per.values()]}")
    print(f"  sample_id sets identical: {len({frozenset(v) for v in per.values()}) == 1}")
    print()

    def metrics(subset):
        out = {"n": len(subset), "exact": 0}
        tp = dict.fromkeys(LEVELS, 0); fp = dict.fromkeys(LEVELS, 0); fn = dict.fromkeys(LEVELS, 0)
        for exp, pred in subset:
            e, p = set(exp), set(pred)
            for lv in LEVELS:
                if lv in e and lv in p: tp[lv] += 1
                elif lv not in e and lv in p: fp[lv] += 1
                elif lv in e and lv not in p: fn[lv] += 1
            if p and p == e:
                out["exact"] += 1
        f1 = {lv: (2*tp[lv]/(2*tp[lv]+fp[lv]+fn[lv]) if (2*tp[lv]+fp[lv]+fn[lv]) else 0.0) for lv in LEVELS}
        rec = {lv: (tp[lv]/(tp[lv]+fn[lv]) if tp[lv]+fn[lv] else 0.0) for lv in LEVELS}
        out["acc"] = out["exact"]/len(subset) if subset else 0.0
        out["macro_f1"] = sum(f1.values())/4
        out["macro_f1_ns"] = sum(f1[lv] for lv in ("correct","functional","runtime"))/3
        out["recall"] = rec
        return out

    print("== Phase-4 vs Phase-7 on the 1,243 (task, generator) units ==")
    body = []
    pair_rows = []
    for model_id in sorted(per):
        p7m = [r for r in p7 if r["model_id"] == model_id and not r.get("error")]
        m7 = metrics([(r["expected_levels"], r["predicted_levels"]) for r in p7m])
        # Phase-4 rows for the same model, collapsed to one per (task, generator):
        # Phase-4 does not store the generator, so use the first replica of every
        # distinct program as the best available proxy for the deduplicated run.
        split = json.load(SPLIT.open())
        seq = [(i, r["code_sha"], r["task_id"]) for i, r in enumerate(split["test"])]
        seen = set()
        keep = []
        for idx, sha, task in seq:
            if sha in seen:
                continue
            seen.add(sha)
            keep.append((task, sha, idx))
        idx_keep = {idx for _, _, idx in keep}
        p4m = [r for r in ev if r["model_id"] == model_id and not r.get("error")
               and r["sample_index"] in idx_keep]
        m4 = metrics([(r["expected_levels"], r["predicted_levels"]) for r in p4m])
        body.append([model_id, m4["n"], f"{m4['acc']*100:.1f}", f"{m4['macro_f1']*100:.1f}",
                     m7["n"], f"{m7['acc']*100:.1f}", f"{m7['macro_f1']*100:.1f}",
                     f"{(m7['acc']-m4['acc'])*100:+.1f}"])
        pair_rows.append((model_id, m4, m7))
    print(table(["model", "P4 n", "P4 Acc", "P4 MF1", "P7 n", "P7 Acc", "P7 MF1", "dAcc"], body))
    print()
    print("  Recall on the deduplicated Phase-7 units:")
    for model_id, m4, m7 in pair_rows:
        print(f"    {model_id:24s} " + "  ".join(f"{lv}={m7['recall'][lv]*100:.1f}" for lv in LEVELS))

    payload = {
        "timeout_corpus": len(to),
        "timeout_test_rows": len(to_test),
        "timeout_test_units": len(to_test_uniq),
        "timeout_tasks": sorted({task for task, _ in to_test_uniq}),
        "runtime_corpus": len(rt),
        "runtime_test_units": len(rt_test_uniq),
        "evaluation_rows": total,
        "evaluation_error_rows": err,
        "unparsed_rows": no_analysis,
        "empty_prediction_rows": empty_pred,
        "oom_indices": {m: sorted(v) for m, v in bad.items()},
        "phase7": {m: {"n": len(v)} for m, v in per.items()},
        "phase4_vs_phase7": [
            {"model": m, "p4_acc": a["acc"], "p4_mf1": a["macro_f1"],
             "p7_acc": b["acc"], "p7_mf1": b["macro_f1"]} for m, a, b in pair_rows
        ],
    }
    (OUT / "a4_05_timeout_parse_phase7.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT / 'a4_05_timeout_parse_phase7.json'}")


if __name__ == "__main__":
    main()
