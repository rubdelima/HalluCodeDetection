#!/usr/bin/env python3
"""E09 - audited qualitative cases across the three RQ3 settings."""
from __future__ import annotations
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rq3_common as c

OUT = c.ROOT / "analysis/rq3_evidence_investigation/cases"
P4_CANON = c.ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"


def main():
    OUT.mkdir(parents=True, exist_ok=True); (OUT / "evidence").mkdir(exist_ok=True)
    db = c.dataset_base()
    # phase 4 majority and raw response index
    per4 = defaultdict(lambda: defaultdict(list)); ref = {}; idx4 = {}
    with P4_CANON.open(encoding="utf-8") as h:
        for r in csv.DictReader(h):
            per4[r["detector_model"]][r["candidate_key"]].append(c.pipe_labels(r["predicted_labels"]))
            ref[r["candidate_key"]] = c.pipe_labels(r["expected_labels"])
            idx4[(r["detector_model"], r["candidate_key"])] = r["sample_index"]
    p4 = {m: {k: c.majority(v) for k, v in d.items()} for m, d in per4.items()}
    raw4 = {}
    for line in c.PHASE4.open():
        r = json.loads(line)
        raw4[(r["model_id"], r["sample_index"])] = r["judge_response"].get("raw_response", "")
    # phase 7 labels/feedback/raw
    p7, fb, raw7 = {}, {}, {}
    for path in (c.PHASE7_LOCAL, c.PHASE7_HOSTED):
        for line in path.open():
            r = json.loads(line)
            task, _, gen = c.sample_parts(r["sample_id"])
            base = db.get((task, gen))
            if not base: continue
            key = c.candidate_key(task, gen, base["code"])
            p7.setdefault(r["model_id"], {})[key] = c.pipe_labels(r["predicted_levels"])
            fb[key] = r.get("tool_feedback") or {}
            raw7[(r["model_id"], key)] = r["judge_response"].get("raw_response", "")
    # phase 5 signals
    tool = {}
    for line in c.PHASE5.open():
        r = json.loads(line)
        if not bool(r["is_test"]) or r["tool"] not in ("compile", "pyright"): continue
        task, _, gen = c.sample_parts(r["sample_id"])
        base = db.get((task, gen))
        if not base: continue
        key = c.candidate_key(task, gen, base["code"])
        tool.setdefault(key, {})[r["tool"]] = dict(sig=bool(r["predicted_syntax"]) or bool(r["predicted_runtime"]),
                                                  diagnostics=(r["diagnostics"] if isinstance(r["diagnostics"], list) else json.loads(r["diagnostics"])))
    # candidate pool
    pool = []
    for m in p7:
        for k in p7[m]:
            if k not in ref or k not in tool or m not in p4: continue
            if p4[m].get(k) is None: continue
            f = fb.get(k, {})
            pool.append(dict(model=m, key=k, task=k.split(":", 1)[0], gen=k.split(":", 2)[2],
                             ref=ref[k], before=p4[m][k], after=p7[m][k],
                             compile_sig=not bool(f.get("compile_ok", True)),
                             pyright_sig=bool(f.get("compile_ok", True)) and not bool(f.get("pyright_ok", True)),
                             compile_ok=bool(f.get("compile_ok", True)), pyright_ok=bool(f.get("pyright_ok", True))))
    strata = {}
    used_models, used_keys, used_tasks = set(), set(), set()
    def pick(name, cond, prefer=None):
        cands = [x for x in pool if cond(x) and x["key"] not in used_keys]
        if prefer: cands.sort(key=prefer)
        fresh = [x for x in cands if x["model"] not in used_models and x["task"] not in used_tasks]
        chosen = (fresh or [x for x in cands if x["model"] not in used_models] or cands)
        if chosen:
            strata[name] = chosen[0]
            used_models.add(chosen[0]["model"]); used_keys.add(chosen[0]["key"]); used_tasks.add(chosen[0]["task"])
    pick("S1_compile_corrects_missed_syntax",
         lambda x: "syntax" in x["ref"] and x["compile_sig"] and "syntax" not in x["before"] and "syntax" in x["after"],
         lambda x: (x["model"], x["task"]))
    pick("S2_slm_runtime_survives_without_pyright",
         lambda x: "runtime" in x["ref"] and "runtime" in x["before"] and "runtime" in x["after"] and not x["pyright_sig"],
         lambda x: (x["model"], x["task"]))
    pick("S3_pyright_unique_runtime_detection",
         lambda x: "runtime" in x["ref"] and x["pyright_sig"] and "runtime" not in x["before"] and "runtime" in x["after"],
         lambda x: (x["model"], x["task"]))
    pick("S4_false_static_evidence_harms",
         lambda x: x["pyright_sig"] and "runtime" not in x["ref"] and x["before"] == x["ref"] and x["after"] != x["ref"],
         lambda x: (x["model"], x["task"]))
    pick("S5_true_static_evidence_helps",
         lambda x: (x["pyright_sig"] or x["compile_sig"]) and x["before"] != x["ref"] and x["after"] == x["ref"],
         lambda x: (x["model"], x["task"]))
    pick("S6_feedback_regression",
         lambda x: x["before"] == x["ref"] and x["after"] != x["ref"],
         lambda x: (x["model"], x["task"]))
    pick("S10_clean_to_tools_failing_tests",
         lambda x: x["compile_ok"] and x["pyright_ok"] and "functional" in x["ref"],
         lambda x: (x["model"], x["task"]))
    registry = []
    for name, x in strata.items():
        base = db[(x["task"], x["gen"])]
        registry.append(dict(case_id=f"RQ3-{name}", stratum=name, model=x["model"], task_id=x["task"],
                             generator=x["gen"], candidate_key=x["key"], reference="|".join(x["ref"]),
                             before="|".join(x["before"]), after="|".join(x["after"]),
                             compile_signal=x["compile_sig"], pyright_signal=x["pyright_sig"],
                             compile_ok=x["compile_ok"], pyright_ok=x["pyright_ok"],
                             reference_evidence=" || ".join((base["evidences"] or [])[:3]),
                             exception_type=base["exception_type"], failure_stage=base["failure_stage"]))
        ev = OUT / "evidence" / f"{name}.md"
        lines = [f"# {name}", "", f"- model: `{x['model']}`", f"- task: `{x['task']}`",
                 f"- generator: `{x['gen']}`", f"- candidate: `{x['key']}`",
                 f"- reference: `{'|'.join(x['ref'])}`", f"- before: `{'|'.join(x['before'])}`",
                 f"- after: `{'|'.join(x['after'])}`", f"- compile signal: {x['compile_sig']} | pyright signal: {x['pyright_sig']}",
                 "", "## Stored evidence", "", *[f"- {e}" for e in (base["evidences"] or [])[:5]],
                 "", "## Code (first 1200 chars)", "", "```python", (base["code"] or "")[:1200], "```",
                 "", "## Phase 7 tool feedback", "", "```json", json.dumps(fb.get(x["key"], {}), indent=1)[:2000], "```",
                 "", "## Raw responses", "", "### Before (Phase 4)", "", "```", raw4.get((x["model"], idx4.get((x["model"], x["key"]))), "NOT_AVAILABLE")[:800], "```",
                 "", "### After (Phase 7)", "", "```", str(raw7.get((x["model"], x["key"]), "NOT_AVAILABLE"))[:800], "```"]
        ev.write_text("\n".join(lines), encoding="utf-8")
    # ---- revision cases
    eff = c.ROOT / "analysis/rq3_evidence_investigation/revision/RQ3-revision-effects.csv"
    if eff.exists():
        import csv as _csv
        rows = list(_csv.DictReader(eff.open(encoding="utf-8")))
        proto_raw = {}
        for name, path in (("direct", c.PHASE6_DIRECT), ("agentic", c.PHASE6_AGENTIC), ("hosted", c.PHASE6_HOSTED)):
            for line in path.open():
                r = json.loads(line)
                proto_raw[(name, r["task_id"], r["model"])] = r
        def tf_last(row):
            rounds = row.get("rounds") or []
            if not rounds: return {}
            raw = rounds[-1].get("tool_feedback")
            if isinstance(raw, dict): return raw
            try: return json.loads(str(raw).replace("'", '"'))
            except Exception: return {}
        rev_used = set()
        def add_rev(case, matcher):
            cands = []
            for r in rows:
                row = proto_raw.get((r["protocol"], r["task_id"], r["model"]))
                if row is None: continue
                f = tf_last(row)
                if matcher(r, row, f): cands.append((r, row, f))
            cands.sort(key=lambda x: (x[0]["model"] in used_models, x[0]["model"] in rev_used,
                                      x[0]["protocol"] != "direct", x[0]["model"], x[0]["task_id"]))
            if not cands: return
            r, row, f = cands[0]
            rev_used.add(r["model"]); used_models.add(r["model"])
            code0 = (row.get("rounds") or [{}])[0].get("code") or ""
            ev = OUT / "evidence" / f"{case}.md"
            ev.write_text("\n".join([
                f"# {case}", "", f"- protocol: `{r['protocol']}`", f"- model: `{r['model']}`",
                f"- task: `{r['task_id']}`", f"- transition: `{r['transition']}`",
                f"- initial labels: `{r['initial_labels']}`", f"- final labels: `{r['final_labels']}`",
                f"- cycles: {len(row.get('rounds') or [])}", f"- final compile_ok: {f.get('compile_ok')}",
                f"- final pyright_ok: {f.get('pyright_ok')}", "",
                "## Initial code", "", "```python", code0[:1000], "```", "",
                "## Final code", "", "```python", (row.get('final_code') or '')[:1000], "```", "",
                "## Final evidence", "", *[f"- {e}" for e in (row['levels'][0]['evidences'][:3] if row.get('levels') else [])],
                "", "## Final tool feedback", "", "```json", json.dumps(f, indent=1)[:1200], "```"]), encoding="utf-8")
            registry.append(dict(case_id=f"RQ3-{case}", stratum=case, model=r["model"], task_id=r["task_id"],
                                 generator=r["model"], candidate_key="", reference="",
                                 before=r["initial_labels"], after=r["final_labels"],
                                 compile_signal="", pyright_signal="",
                                 compile_ok=f.get("compile_ok"), pyright_ok=f.get("pyright_ok"),
                                 reference_evidence="", exception_type=r.get("final_exception"),
                                 failure_stage=r.get("final_stage")))
        add_rev("R1_revision_corrects", lambda r, row, f: r["transition"] == "failing_to_correct")
        add_rev("R2_revision_regresses", lambda r, row, f: r["transition"] == "correct_to_failing")
        add_rev("R3_revision_fixes_static_keeps_functional",
                lambda r, row, f: r["transition"] == "both_failing" and "functional" in r["final_labels"]
                and bool(f.get("compile_ok")) and bool(f.get("pyright_ok")))
    c.write_csv(OUT / "RQ3-case-registry.csv", registry)
    print(json.dumps({"cases": [r["case_id"] for r in registry]}, indent=1))


if __name__ == "__main__":
    main()
