"""A4.4 - Phase-4 / Phase-7 metric denominators, coverage and pairing.

Recomputes the Phase-4 metrics exactly as `src/evaluations/run.py` does and as
`notebooks/phase_results.ipynb` does, then adds the deduplicated (per unique
program) variant. Also audits coverage, duplicate rows and Phase-7 pairing.

Usage: uv run python sqj/revisao/scripts/a4_04_phase4_metrics.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a4_lib import EVALPLUS, LEVELS, OUT, PHASE7, pct, table  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SPLIT = ROOT / "sqj" / "revisao" / "a4_split_dump.json"


def load_jsonl(path: Path):
    with path.open() as fh:
        return [json.loads(l) for l in fh if l.strip()]


def multilabel(rows, expected_key="expected_levels", predicted_key="predicted_levels"):
    """tp/fp/fn per label, mirroring metrics.add_classification_metrics."""
    tp = dict.fromkeys(LEVELS, 0)
    fp = dict.fromkeys(LEVELS, 0)
    fn = dict.fromkeys(LEVELS, 0)
    exact = 0
    for r in rows:
        exp = set(r.get(expected_key) or [])
        pred = set(r.get(predicted_key) or [])
        for lv in LEVELS:
            if lv in exp and lv in pred:
                tp[lv] += 1
            elif lv not in exp and lv in pred:
                fp[lv] += 1
            elif lv in exp and lv not in pred:
                fn[lv] += 1
        if pred and pred == exp:
            exact += 1
    n = len(rows)
    prec = {lv: (tp[lv] / (tp[lv] + fp[lv]) if tp[lv] + fp[lv] else 0.0) for lv in LEVELS}
    rec = {lv: (tp[lv] / (tp[lv] + fn[lv]) if tp[lv] + fn[lv] else 0.0) for lv in LEVELS}
    f1 = {lv: (2 * tp[lv] / (2 * tp[lv] + fp[lv] + fn[lv]) if (2 * tp[lv] + fp[lv] + fn[lv]) else 0.0)
          for lv in LEVELS}
    macro_f1 = sum(f1.values()) / len(LEVELS)
    macro_f1_ns = sum(f1[lv] for lv in ("correct", "functional", "runtime")) / 3
    macro_recall = sum(rec.values()) / len(LEVELS)
    return {
        "n": n, "acc": exact / n if n else 0.0, "macro_f1": macro_f1,
        "macro_f1_ns": macro_f1_ns, "macro_recall": macro_recall,
        "precision": prec, "recall": rec, "f1": f1,
    }


def main() -> None:
    split = json.load(SPLIT.open())
    test = split["test"]
    # sample_index enumerates dataset_split in order -> map to the split dump
    index_to_sha = [r["code_sha"] for r in test]

    rows = load_jsonl(EVALPLUS / "evaluation_results.jsonl")
    print("== evaluation_results.jsonl ==")
    print(f"  total persisted rows       {len(rows)}")
    print(f"  models                     {len({(r['model_id'], r['kind']) for r in rows})}")
    print(f"  rows with error field set  {sum(1 for r in rows if r.get('error'))}")
    print(f"  rows with empty prediction {sum(1 for r in rows if not r.get('predicted_levels'))}")
    print(f"  rows with analysis present {sum(1 for r in rows if (r.get('judge_response') or {}).get('analysis'))}")
    print()

    by_model = defaultdict(list)
    for r in rows:
        by_model[(r["model_id"], r["kind"])].append(r)

    # --- consistency of sample_index -> split position ----------------------
    exp_mismatch = 0
    checked = 0
    for key, mrows in by_model.items():
        for r in mrows[:200]:
            idx = r["sample_index"]
            if 0 <= idx < len(test):
                checked += 1
                if sorted(set(r["expected_levels"])) != sorted(set(test[idx]["levels"])):
                    exp_mismatch += 1
    print(f"== sample_index -> split alignment ==")
    print(f"  checked {checked} rows; expected_levels mismatch vs split dump: {exp_mismatch}")
    print()

    # --- duplicate (model, sample_index) rows ------------------------------
    dup = Counter((r["model_id"], r["sample_index"]) for r in rows)
    dups = {k: v for k, v in dup.items() if v > 1}
    print(f"== duplicate (model, sample_index) rows ==")
    print(f"  duplicate keys            {len(dups)} (extra rows {sum(v - 1 for v in dups.values())})")
    if dups:
        ex = list(dups.items())[:6]
        print(f"  examples                  {ex}")
    print()

    # --- per-model metrics under four denominator policies ------------------
    print("== Per-model metrics ==")
    body = []
    detail = {}
    for key in sorted(by_model):
        mrows = by_model[key]
        model_id = key[0]
        non_err = [r for r in mrows if not r.get("error")]
        m_all = multilabel(mrows)          # notebook: every persisted row
        m_run = multilabel(non_err)        # run.py: error rows excluded
        # dedup by program identity (code_sha), keep the first occurrence
        seen = {}
        for r in non_err:
            idx = r["sample_index"]
            sha = index_to_sha[idx] if 0 <= idx < len(index_to_sha) else f"idx{idx}"
            seen.setdefault(sha, r)
        m_ded = multilabel(list(seen.values()))
        detail[model_id] = {"rows": len(mrows), "non_error": len(non_err),
                            "unique_programs": len(seen),
                            "all": m_all, "run": m_run, "dedup": m_ded}
        body.append([model_id.replace("google/", ""), len(mrows), len(non_err), len(seen),
                     f"{m_all['acc']*100:.1f}", f"{m_run['acc']*100:.1f}", f"{m_ded['acc']*100:.1f}",
                     f"{m_run['macro_f1']*100:.1f}", f"{m_ded['macro_f1']*100:.1f}",
                     f"{m_run['macro_f1_ns']*100:.1f}"])
    print(table(["model", "rows", "valid", "uniq prog", "Acc(all)", "Acc(valid)", "Acc(dedup)",
                 "MF1", "MF1 dedup", "MF1(NS)"], body))
    print()

    # --- replica determinism ------------------------------------------------
    print("== Replica determinism (do the 3 judge replicas get the same prediction?) ==")
    body = []
    for key in sorted(by_model):
        mrows = [r for r in by_model[key] if not r.get("error")]
        groups = defaultdict(list)
        for r in mrows:
            idx = r["sample_index"]
            sha = index_to_sha[idx] if 0 <= idx < len(index_to_sha) else f"idx{idx}"
            groups[sha].append(tuple(sorted(r.get("predicted_levels") or [])))
        unstable = sum(1 for v in groups.values() if len(set(v)) > 1)
        body.append([key[0].replace("google/", ""), len(groups), unstable,
                     pct(unstable, len(groups))])
    print(table(["model", "programs", "programs with >1 distinct prediction", "share"], body))
    print()

    # --- coverage / pairing -------------------------------------------------
    print("== Coverage and pairing across models ==")
    sets = {k[0]: {r["sample_index"] for r in v} for k, v in by_model.items()}
    union = set().union(*sets.values())
    inter = set.intersection(*sets.values())
    print(f"  union of sample_index      {len(union)}")
    print(f"  intersection across models {len(inter)}")
    print(f"  models with full coverage  {sum(1 for s in sets.values() if s == union)}/{len(sets)}")
    body = []
    for m in sorted(sets):
        missing = union - sets[m]
        n_err = sum(1 for r in by_model[(m, next(k[1] for k in by_model if k[0] == m))] if r.get("error"))
        if missing or n_err or len(sets[m]) != len(union):
            body.append([m.replace("google/", ""), len(sets[m]), len(missing), n_err,
                         ",".join(str(x) for x in sorted(missing)[:8])])
    if body:
        print(table(["model", "distinct idx", "missing idx", "error rows", "first missing"], body))
    else:
        print("  all models share an identical sample_index set with no error rows")
    print()

    # --- per-class recall table (dedup) ------------------------------------
    print("== Per-class precision / recall / F1 (deduplicated programs) ==")
    body = []
    for key in sorted(by_model):
        d = detail[key[0]]["dedup"]
        body.append([key[0].replace("google/", "")]
                    + [f"{d['precision'][lv]*100:.1f}" for lv in ("correct", "functional", "runtime", "syntax")]
                    + [f"{d['recall'][lv]*100:.1f}" for lv in ("correct", "functional", "runtime", "syntax")])
    print(table(["model", "P cor", "P fun", "P run", "P syn", "R cor", "R fun", "R run", "R syn"], body))
    print()

    # --- label support on the test side ------------------------------------
    print("== Ground-truth support on the test side ==")
    supp = Counter()
    for r in test:
        supp.update(r["levels"])
    dedup_supp = Counter()
    seen = set()
    for r in test:
        if r["code_sha"] in seen:
            continue
        seen.add(r["code_sha"])
        dedup_supp.update(r["levels"])
    print(f"  judge-replica rows {len(test)}: {dict(supp)}")
    print(f"  unique programs    {len(seen)}: {dict(dedup_supp)}")
    print()

    # --- Phase 7 ------------------------------------------------------------
    p7 = load_jsonl(PHASE7)
    print("== phase7/classification_with_tools.jsonl ==")
    print(f"  rows {len(p7)}   models {len({r['model_id'] for r in p7})}")
    per = Counter(r["model_id"] for r in p7)
    errs = Counter(r["model_id"] for r in p7 if r.get("error"))
    parsed = Counter(r["model_id"] for r in p7 if (r.get("judge_response") or {}).get("analysis"))
    sid = defaultdict(set)
    for r in p7:
        sid[r["model_id"]].add(r["sample_id"])
    body = []
    for m in sorted(per):
        body.append([m, per[m], len(sid[m]), errs.get(m, 0), parsed.get(m, 0),
                     pct(parsed.get(m, 0), per[m])])
    print(table(["model", "rows", "distinct sample_id", "error rows", "parsed", "parsed share"], body))
    allsets = [sid[m] for m in sid]
    print(f"  union sample_id {len(set().union(*allsets))}   intersection {len(set.intersection(*allsets))}")
    print()

    # Phase-7 sample ids are (task, model); map to the 1116 unique programs
    print("== Phase-7 vs Phase-4 unit mismatch ==")
    prog_keys = {(r["task_id"], r["code_sha"]) for r in test}
    print(f"  Phase-4 classification requests (judge replicas) {len(test)}")
    print(f"  Phase-4 distinct (task, program) units           {len(prog_keys)}")
    print(f"  Phase-7 distinct sample_id (task, generator)     {len(set().union(*allsets))}")
    print()

    out = {
        "rows": len(rows),
        "per_model": {
            m: {
                "rows": d["rows"], "non_error": d["non_error"], "unique_programs": d["unique_programs"],
                "acc_all": d["all"]["acc"], "acc_valid": d["run"]["acc"], "acc_dedup": d["dedup"]["acc"],
                "macro_f1_valid": d["run"]["macro_f1"], "macro_f1_dedup": d["dedup"]["macro_f1"],
                "macro_f1_ns_valid": d["run"]["macro_f1_ns"],
                "recall_dedup": d["dedup"]["recall"], "precision_dedup": d["dedup"]["precision"],
            }
            for m, d in detail.items()
        },
        "union_sample_index": len(union),
        "intersection_sample_index": len(inter),
        "duplicate_keys": len(dups),
        "test_rows": len(test),
        "test_unique_programs": len(prog_keys),
        "phase7_rows": len(p7),
        "phase7_models": sorted(per),
        "phase7_union_sample_ids": len(set().union(*allsets)),
    }
    (OUT / "a4_04_phase4_metrics.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"wrote {OUT / 'a4_04_phase4_metrics.json'}")


if __name__ == "__main__":
    main()
