#!/usr/bin/env python3
"""E05 - conditional usefulness/harm of feedback by observable tool state."""
from __future__ import annotations
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rq3_common as c

OUT = c.ROOT / "analysis/rq3_evidence_investigation/feedback"
P4_CANON = c.ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"


def block_of(m):
    if m.startswith("trained/"): return "fine_tuned"
    if m in ("deepseek-v4.1-flash", "mimo-v2.6-flash"): return "hosted"
    if m.startswith("google/"): return "general_hf_gemma"
    return "general_local"


def main():
    db = c.dataset_base()
    per4 = defaultdict(lambda: defaultdict(list)); ref = {}
    with P4_CANON.open(encoding="utf-8") as h:
        for r in csv.DictReader(h):
            per4[r["detector_model"]][r["candidate_key"]].append(c.pipe_labels(r["predicted_labels"]))
            ref[r["candidate_key"]] = c.pipe_labels(r["expected_labels"])
    p4 = {m: {k: c.majority(v) for k, v in d.items()} for m, d in per4.items()}
    p7, fb = {}, {}
    for path in (c.PHASE7_LOCAL, c.PHASE7_HOSTED):
        for line in path.open():
            r = json.loads(line)
            task, _, gen = c.sample_parts(r["sample_id"])
            base = db.get((task, gen))
            if not base:
                continue
            key = c.candidate_key(task, gen, base["code"])
            p7.setdefault(r["model_id"], {})[key] = c.pipe_labels(r["predicted_levels"])
            tf = r.get("tool_feedback") or {}
            fb[key] = dict(compile_ok=bool(tf.get("compile_ok")),
                           pyright_ok=bool(tf.get("pyright_ok")),
                           compile_diags=len(tf.get("compile_diagnostics") or []),
                           pyright_diags=len(tf.get("pyright_diagnostics") or []))
    rows, cond = [], []
    for m in sorted(set(p7) & set(p4)):
        keys = [k for k in ref if p4[m].get(k) is not None and k in p7[m]]
        # tool-state strata
        strata = defaultdict(list)
        for k in keys:
            f = fb.get(k, {})
            if not f.get("compile_ok", True): state = "compile_failed"
            elif not f.get("pyright_ok", True): state = "pyright_diagnostics"
            else: state = "static_clean"
            strata[state].append(k)
        for state, ks in strata.items():
            if not ks: continue
            before = sum(1 for k in ks if p4[m][k] == ref[k])
            after = sum(1 for k in ks if p7[m][k] == ref[k])
            cond.append(dict(detector=m, block=block_of(m), tool_state=state, n=len(ks),
                             exact_before=round(before / len(ks), 6), exact_after=round(after / len(ks), 6),
                             corrected=sum(1 for k in ks if p4[m][k] != ref[k] and p7[m][k] == ref[k]),
                             regressed=sum(1 for k in ks if p4[m][k] == ref[k] and p7[m][k] != ref[k]),
                             alert_new=sum(1 for k in ks if c.alert(ref[k]) and not c.alert(p4[m][k]) and c.alert(p7[m][k])),
                             alert_lost=sum(1 for k in ks if c.alert(ref[k]) and c.alert(p4[m][k]) and not c.alert(p7[m][k])),
                             false_alarm_introduced=sum(1 for k in ks if not c.alert(ref[k]) and not c.alert(p4[m][k]) and c.alert(p7[m][k])),
                             false_alarm_removed=sum(1 for k in ks if not c.alert(ref[k]) and c.alert(p4[m][k]) and not c.alert(p7[m][k]))))
        # conditional on compile diagnostic correctness for Syntax
        for k in keys:
            f = fb.get(k, {})
            compile_signal = not f.get("compile_ok", True)
            syntax_ref = "syntax" in ref[k]
            pyright_signal = f.get("compile_ok", True) and not f.get("pyright_ok", True)
            runtime_ref = "runtime" in ref[k]
            rows.append(dict(detector=m, block=block_of(m), candidate_key=k,
                             syntax_ref=syntax_ref, compile_signal=compile_signal,
                             runtime_ref=runtime_ref, pyright_signal=pyright_signal,
                             before_exact=p4[m][k] == ref[k], after_exact=p7[m][k] == ref[k]))
    c.write_csv(OUT / "RQ3-conditional-by-state.csv", cond)
    # conditional reliability tables (pooled per block)
    pooled = []
    for b in sorted({x["block"] for x in rows}):
        sel = [x for x in rows if x["block"] == b]
        for name, ykey, skey in (("syntax_compile", "syntax_ref", "compile_signal"),
                                 ("runtime_pyright", "runtime_ref", "pyright_signal")):
            for yv, sv in ((True, True), (True, False), (False, True), (False, False)):
                cell = [x for x in sel if x[ykey] == yv and x[skey] == sv]
                if not cell: continue
                pooled.append(dict(block=b, condition=name, reference=str(yv), signal=str(sv),
                                   n=len(cell), corrected=sum(1 for x in cell if not x["before_exact"] and x["after_exact"]),
                                   regressed=sum(1 for x in cell if x["before_exact"] and not x["after_exact"]),
                                   exact_before=round(sum(1 for x in cell if x["before_exact"]) / len(cell), 6),
                                   exact_after=round(sum(1 for x in cell if x["after_exact"]) / len(cell), 6)))
    c.write_csv(OUT / "RQ3-conditional-reliability.csv", pooled)
    print(json.dumps({"state_rows": len(cond), "pooled": pooled}, indent=1)[:3000])


if __name__ == "__main__":
    main()
