#!/usr/bin/env python3
"""E03 - independent SLM/tool complementarity and offline OR/AND combinations."""
from __future__ import annotations
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rq3_common as c

OUT = c.ROOT / "analysis/rq3_evidence_investigation/complementarity"
P4_CANON = c.ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"


def main():
    db = c.dataset_base()
    # candidate_key -> (task, generator)
    key_meta = {}
    for (task, model), rec in db.items():
        key_meta[c.candidate_key(task, model, rec["code"])] = (task, model)
    # phase 5 test rows -> compile/pyright per candidate
    tool = {}
    for line in c.PHASE5.open():
        r = json.loads(line)
        if not bool(r["is_test"]):
            continue
        task, _, model = c.sample_parts(r["sample_id"])
        key = c.candidate_key(task, model, db[(task, model)]["code"])
        slot = tool.setdefault(key, {})
        if r["tool"] in ("compile", "pyright"):
            slot[r["tool"]] = dict(syntax=bool(r["predicted_syntax"]), runtime=bool(r["predicted_runtime"]),
                                   status=r["status"])
    # phase 4 majority
    per = defaultdict(lambda: defaultdict(list)); ref = {}
    with P4_CANON.open(encoding="utf-8") as h:
        for r in csv.DictReader(h):
            per[r["detector_model"]][r["candidate_key"]].append(c.pipe_labels(r["predicted_labels"]))
            ref[r["candidate_key"]] = c.pipe_labels(r["expected_labels"])
    pred = {m: {k: c.majority(v) for k, v in d.items()} for m, d in per.items()}
    # roster blocks
    block = {}
    for m in pred:
        if m.startswith("trained/"):
            block[m] = "fine_tuned"
        elif m in ("deepseek-v4.1-flash", "mimo-v2.6-flash"):
            block[m] = "hosted"
        elif m.startswith("google/"):
            block[m] = "general_hf_gemma"
        else:
            block[m] = "general_local"
    def mets(pairs):
        tp = sum(1 for y, p in pairs if y and p); fp = sum(1 for y, p in pairs if p and not y)
        fn = sum(1 for y, p in pairs if y and not p); tn = sum(1 for y, p in pairs if not y and not p)
        return dict(tp=tp, fp=fp, fn=fn, tn=tn,
                    precision=(round(tp / (tp + fp), 6) if tp + fp else None),
                    recall=(round(tp / (tp + fn), 6) if tp + fn else None),
                    f1=(round(2 * tp / (2 * tp + fp + fn), 6) if 2 * tp + fp + fn else None),
                    fpr=(round(fp / (fp + tn), 6) if fp + tn else None))
    def _r(x): return None if x is None or x != x else round(x, 6)
    combos, per_model, uncovered = [], [], []
    for m, p in pred.items():
        keys = [k for k in ref if p.get(k) is not None and k in tool]
        # binary any-failure: SLM alert vs tool alert (compile fail or pyright runtime)
        slm = {k: c.alert(p[k]) for k in keys}
        tls = {k: (tool[k].get("compile", {}).get("syntax", False) or tool[k].get("pyright", {}).get("runtime", False)) for k in keys}
        y = {k: c.alert(ref[k]) for k in keys}
        for rule, fn in (("slm_only", lambda k: slm[k]), ("tool_or", lambda k: tls[k]),
                         ("or", lambda k: slm[k] or tls[k]), ("and", lambda k: slm[k] and tls[k])):
            mm = mets([(y[k], fn(k)) for k in keys])
            combos.append(dict(detector=m, block=block[m], rule=rule, n=len(keys), **mm))
        # class-specific positive coverage
        for cl, tkey, tfield in (("syntax", "compile", "syntax"), ("runtime", "pyright", "runtime")):
            pos = [k for k in keys if cl in ref[k]]
            s_tp = sum(1 for k in pos if cl in p[k])
            t_tp = sum(1 for k in pos if tool[k].get(tkey, {}).get(tfield, False))
            both = sum(1 for k in pos if cl in p[k] and tool[k].get(tkey, {}).get(tfield, False))
            none = len(pos) - s_tp - t_tp + both
            per_model.append(dict(detector=m, block=block[m], label=cl, support=len(pos),
                                  slm_tp=s_tp, tool_tp=t_tp, both_tp=both, neither_tp=none,
                                  union_tp=len(pos) - none))
        # uncovered cases among positives: neither SLM nor any tool
        miss = [k for k in keys if c.alert(ref[k]) and not slm[k] and not tls[k]]
        if miss:
            uncovered.append(dict(detector=m, block=block[m], uncovered_positives=len(miss),
                                  candidates="|".join(miss[:10])))
    c.write_csv(OUT / "RQ3-combinations.csv", combos)
    c.write_csv(OUT / "RQ3-coverage-intersections.csv", per_model)
    c.write_csv(OUT / "RQ3-uncovered-cases.csv", uncovered)
    # aggregate by block (mean over detectors, counts pooled)
    agg = []
    for b in sorted(set(block.values())):
        members = [m for m in pred if block[m] == b]
        for rule in ("slm_only", "tool_or", "or", "and"):
            sel = [x for x in combos if x["block"] == b and x["rule"] == rule]
            agg.append(dict(block=b, detectors=len(sel), rule=rule,
                            mean_tp=round(sum(x["tp"] for x in sel) / len(sel), 2),
                            mean_fp=round(sum(x["fp"] for x in sel) / len(sel), 2),
                            mean_fn=round(sum(x["fn"] for x in sel) / len(sel), 2),
                            mean_precision=round(sum(x["precision"] or 0 for x in sel) / len(sel), 6),
                            mean_recall=round(sum(x["recall"] or 0 for x in sel) / len(sel), 6)))
    c.write_csv(OUT / "RQ3-block-aggregates.csv", agg)
    print(json.dumps({"combos": len(combos), "per_model": len(per_model), "agg": agg}, indent=1)[:3000])


if __name__ == "__main__":
    main()
