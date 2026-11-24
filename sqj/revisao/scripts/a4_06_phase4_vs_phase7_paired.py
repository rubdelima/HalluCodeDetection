"""A4.6 - Strictly paired Phase-4 vs Phase-7 comparison on identical programs.

Phase 7 dedups by (benchmark, benchmark_id, generator), while Phase 4 issues
three judge replicas per program. This script builds the exact intersection so
the two conditions are compared on the same (task, program) units, and reports
the per-class movement that the tool feedback produces.

Usage: uv run python sqj/revisao/scripts/a4_06_phase4_vs_phase7_paired.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a4_lib import EVALPLUS, LEVELS, OUT, PHASE7, pct, table  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]


def load_jsonl(path: Path):
    return [json.loads(l) for l in path.open() if l.strip()]


def metrics(pairs):
    tp = dict.fromkeys(LEVELS, 0); fp = dict.fromkeys(LEVELS, 0); fn = dict.fromkeys(LEVELS, 0)
    exact = 0
    for exp, pred in pairs:
        e, p = set(exp), set(pred)
        for lv in LEVELS:
            if lv in e and lv in p: tp[lv] += 1
            elif lv not in e and lv in p: fp[lv] += 1
            elif lv in e and lv not in p: fn[lv] += 1
        if p and p == e:
            exact += 1
    n = len(pairs)
    prec = {lv: tp[lv]/(tp[lv]+fp[lv]) if tp[lv]+fp[lv] else 0.0 for lv in LEVELS}
    rec = {lv: tp[lv]/(tp[lv]+fn[lv]) if tp[lv]+fn[lv] else 0.0 for lv in LEVELS}
    f1 = {lv: 2*tp[lv]/(2*tp[lv]+fp[lv]+fn[lv]) if (2*tp[lv]+fp[lv]+fn[lv]) else 0.0 for lv in LEVELS}
    return {"n": n, "acc": exact/n if n else 0.0, "macro_f1": sum(f1.values())/4,
            "macro_f1_ns": sum(f1[lv] for lv in ("correct", "functional", "runtime"))/3,
            "macro_recall": sum(rec.values())/4, "precision": prec, "recall": rec, "f1": f1,
            "tp": tp, "fp": fp, "fn": fn}


def main() -> None:
    split = json.load((OUT / "a4_split_dump.json").open())
    test = split["test"]
    base_rows = load_jsonl(EVALPLUS / "dataset_base.json")
    ev = load_jsonl(EVALPLUS / "evaluation_results.jsonl")
    p7 = load_jsonl(PHASE7)

    # (benchmark, benchmark_id, generator) -> code_sha of the frozen generation
    base_sha = {}
    for r in base_rows:
        base_sha[(r["benchmark"].lower(), int(r["benchmark_id"]), r["model"])] = hashlib.sha1(
            r["code"].encode("utf-8")).hexdigest()

    # Phase-4 dedup: first replica of every code_sha in the split order
    first_replica = {}
    for idx, r in enumerate(test):
        first_replica.setdefault(r["code_sha"], idx)
    keep_idx = set(first_replica.values())

    body = []
    per_class = []
    payload = {}
    for model in sorted({r["model_id"] for r in p7}):
        p7m = [r for r in p7 if r["model_id"] == model and not r.get("error")
               and (r.get("judge_response") or {}).get("analysis")]
        # map each Phase-7 unit to its program identity
        p7_units = {}
        for r in p7m:
            key = (r["benchmark"].lower(), int(r["benchmark_id"]), r["response_model"])
            sha = base_sha.get(key)
            if sha in keep_idx:
                p7_units[sha] = (r["expected_levels"], r["predicted_levels"])
        evm = [r for r in ev if r["model_id"] == model and not r.get("error")
               and r["sample_index"] in keep_idx
               and (r.get("judge_response") or {}).get("analysis")]
        p4_units = {test[r["sample_index"]]["code_sha"]: (r["expected_levels"], r["predicted_levels"])
                    for r in evm}
        shared = sorted(set(p7_units) & set(p4_units))
        m4 = metrics([p4_units[k] for k in shared])
        m7 = metrics([p7_units[k] for k in shared])
        body.append([model, len(shared), f"{m4['acc']*100:.1f}", f"{m7['acc']*100:.1f}",
                     f"{(m7['acc']-m4['acc'])*100:+.1f}",
                     f"{m4['macro_f1']*100:.1f}", f"{m7['macro_f1']*100:.1f}",
                     f"{(m7['macro_f1']-m4['macro_f1'])*100:+.1f}",
                     f"{m4['macro_f1_ns']*100:.1f}", f"{m7['macro_f1_ns']*100:.1f}"])
        per_class.append([model, "P4"] + [f"{m4['recall'][lv]*100:.1f}" for lv in LEVELS])
        per_class.append([model, "P7"] + [f"{m7['recall'][lv]*100:.1f}" for lv in LEVELS])
        payload[model] = {"shared_units": len(shared), "p4": m4, "p7": m7}

    print("== Phase-4 vs Phase-7 on identical (task, program) units ==")
    print(table(["model", "shared", "P4 Acc", "P7 Acc", "dAcc", "P4 MF1", "P7 MF1", "dMF1",
                 "P4 MF1(NS)", "P7 MF1(NS)"], body))
    print()
    print("== Recall by class ==")
    print(table(["model", "cond", "correct", "functional", "runtime", "syntax"], per_class))
    print()
    for model, d in payload.items():
        print(f"{model}:")
        for cond in ("p4", "p7"):
            m = d[cond]
            print(f"  {cond}: TP={m['tp']} FP={m['fp']} FN={m['fn']}  "
                  f"P={ {k: round(v,3) for k, v in m['precision'].items()} }")
        print()

    (OUT / "a4_06_phase4_vs_phase7_paired.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"wrote {OUT / 'a4_06_phase4_vs_phase7_paired.json'}")


if __name__ == "__main__":
    main()
