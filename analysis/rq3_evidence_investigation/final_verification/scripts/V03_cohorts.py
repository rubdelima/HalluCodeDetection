#!/usr/bin/env python3
"""V03 - cohort scopes, tool metrics, complementarity and conditional denominators."""
from __future__ import annotations
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "analysis/rq3_evidence_investigation/scripts"))
import rq3_common as c

OUT = ROOT / "analysis/rq3_evidence_investigation/final_verification"
P4_CANON = ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"


def met(pairs):
    tp = sum(1 for y, p in pairs if y and p); fp = sum(1 for y, p in pairs if p and not y)
    fn = sum(1 for y, p in pairs if y and not p); tn = sum(1 for y, p in pairs if not y and not p)
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, support=tp + fn, negatives=fp + tn,
                precision=(round(tp / (tp + fp), 6) if tp + fp else None),
                recall=(round(tp / (tp + fn), 6) if tp + fn else None),
                fpr=(round(fp / (fp + tn), 6) if fp + tn else None))


def main():
    rows5 = [json.loads(l) for l in c.PHASE5.open()]
    scopes = {"test": [r for r in rows5 if bool(r["is_test"])],
              "non_test": [r for r in rows5 if not bool(r["is_test"])],
              "all": rows5}
    out = []
    for scope, subset in scopes.items():
        for tool, target in (("compile", "syntax"), ("pyright", "runtime")):
            sel = [r for r in subset if r["tool"] == tool]
            m = met([(bool(r[f"expected_{target}"]), bool(r[f"predicted_{target}"])) for r in sel])
            out.append(dict(scope=scope, candidates=len({r["sample_id"] for r in subset}),
                            tool=tool, **m, status_errors=sum(1 for r in sel if r["status"] != "ok")))
    with (OUT / "tables/V03-tool-scopes.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    # tool signals per candidate (test)
    db = c.dataset_base(); tool = {}
    for r in rows5:
        if not bool(r["is_test"]) or r["tool"] not in ("compile", "pyright"): continue
        task, _, gen = c.sample_parts(r["sample_id"]); base = db.get((task, gen))
        if not base: continue
        key = c.candidate_key(task, gen, base["code"])
        tool.setdefault(key, {})[r["tool"]] = bool(r["predicted_syntax"]) or bool(r["predicted_runtime"])
    # failing candidates covered by tools alone
    ref = {}
    for r in csv.DictReader(P4_CANON.open(encoding="utf-8")):
        ref[r["candidate_key"]] = c.pipe_labels(r["expected_labels"])
    failing = [k for k in ref if c.alert(ref[k])]
    covered = [k for k in failing if any(tool.get(k, {}).values())]
    # complementarity OR/AND per detector
    per = defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader(P4_CANON.open(encoding="utf-8")):
        per[r["detector_model"]][r["candidate_key"]].append(c.pipe_labels(r["predicted_labels"]))
    p4 = {m: {k: c.majority(v) for k, v in d.items()} for m, d in per.items()}
    combos = []
    for m, pred in sorted(p4.items()):
        keys = [k for k in ref if pred.get(k) is not None and k in tool]
        slm = {k: c.alert(pred[k]) for k in keys}
        tls = {k: bool(tool[k].get("compile") or tool[k].get("pyright")) for k in keys}
        y = {k: c.alert(ref[k]) for k in keys}
        for rule, fn in (("slm_only", lambda k: slm[k]), ("tool_only", lambda k: tls[k]),
                         ("or", lambda k: slm[k] or tls[k]), ("and", lambda k: slm[k] and tls[k])):
            mm = met([(y[k], fn(k)) for k in keys])
            combos.append(dict(detector=m, rule=rule, n=len(keys), **mm))
    with (OUT / "tables/V03-combinations.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(combos[0])); w.writeheader(); w.writerows(combos)
    agg = []
    for rule in ("slm_only", "tool_only", "or", "and"):
        sel = [x for x in combos if x["rule"] == rule]
        agg.append(dict(rule=rule, detectors=len(sel),
                        mean_tp=round(sum(x["tp"] for x in sel) / len(sel), 2),
                        mean_fp=round(sum(x["fp"] for x in sel) / len(sel), 2),
                        mean_fn=round(sum(x["fn"] for x in sel) / len(sel), 2),
                        mean_precision=round(sum(x["precision"] or 0 for x in sel) / len(sel), 6),
                        mean_recall=round(sum(x["recall"] or 0 for x in sel) / len(sel), 6)))
    with (OUT / "tables/V03-combination-aggregates.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(agg[0])); w.writeheader(); w.writerows(agg)
    print(json.dumps({"scopes": out, "failing": len(failing), "tools_alone_covered": len(covered), "agg": agg}, indent=1))


if __name__ == "__main__":
    main()
