#!/usr/bin/env python3
"""V02 - Syntax/contract boundary, raw vs normalized compilation, Mbpp/638 and Mbpp/249."""
from __future__ import annotations
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "analysis/rq3_evidence_investigation/scripts"))
import rq3_common as c

OUT = ROOT / "analysis/rq3_evidence_investigation/final_verification"
P4_CANON = ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"


def compile_ok(code: str) -> bool:
    try:
        compile(code, "<c>", "exec"); return True
    except Exception:
        return False


def main():
    db = c.dataset_base()
    ex_by = c.examples_by_task()
    from src.evaluations.classify import _build_candidate_code
    from src.evaluations.extraction import extract
    # test candidates
    import csv as _csv
    test_keys = set()
    for r in _csv.DictReader(P4_CANON.open(encoding="utf-8")):
        test_keys.add(r["candidate_key"])
    syntax_keys = [k for k in test_keys if "syntax" in c.pipe_labels(
        next(r["expected_labels"] for r in _csv.DictReader(P4_CANON.open(encoding="utf-8")) if r["candidate_key"] == k))] if False else []
    # build ref map once
    ref = {}
    for r in _csv.DictReader(P4_CANON.open(encoding="utf-8")):
        ref[r["candidate_key"]] = c.pipe_labels(r["expected_labels"])
    keys = sorted(k for k in test_keys if "syntax" in ref[k])
    # phase 5 / 7 compile signals per candidate
    p5, p7 = {}, {}
    for line in c.PHASE5.open():
        r = json.loads(line)
        if r["tool"] != "compile" or not bool(r["is_test"]): continue
        task, _, gen = c.sample_parts(r["sample_id"]); base = db.get((task, gen))
        if base: p5[c.candidate_key(task, gen, base["code"])] = bool(r["predicted_syntax"])
    for path in (c.PHASE7_LOCAL, c.PHASE7_HOSTED):
        for line in path.open():
            r = json.loads(line)
            task, _, gen = c.sample_parts(r["sample_id"]); base = db.get((task, gen))
            if not base: continue
            key = c.candidate_key(task, gen, base["code"])
            tf = r.get("tool_feedback") or {}
            p7.setdefault(key, {})[r["model_id"]] = dict(compile_ok=bool(tf.get("compile_ok")),
                                                         error=bool(r.get("error")),
                                                         empty=not c.pipe_labels(r["predicted_levels"]))
    rows = []
    for key in keys:
        task, sha, gen = key.split(":", 1)[0], key.split(":")[1], key.split(":", 2)[2]
        base = db[(task, gen)]
        raw = base["code"]
        ex = ex_by.get(task)
        extracted = extract(raw, ex.entry_point if ex else None, trim_prose=not (ex.is_completion if ex else False)).code if ex else ""
        normalized = _build_candidate_code(ex, raw) if ex else raw
        raw_ok = compile_ok(raw)
        norm_ok = compile_ok(normalized)
        flags = []
        if not extracted.strip(): flags.append("no_usable_code")
        if not raw_ok: flags.append("raw_grammar_failure")
        if not norm_ok: flags.append("normalized_grammar_failure")
        if (not raw_ok or ("```" in raw) or (raw.strip() and not raw.lstrip().startswith(("def ", "import ", "from ", "class ", "@")))) and norm_ok:
            flags.append("contract_mismatch")
        rows.append(dict(candidate_key=key, task=task, generator=gen,
                         reference="syntax", fences=("```" in raw), raw_compiles=raw_ok,
                         normalized_compiles=norm_ok, flags="|".join(flags),
                         phase5_compile_signal=p5.get(key), phase7_compile_ok=p7.get(key, {}).get("google/gemma-4-E4B-it", {}).get("compile_ok"),
                         phase7_error_detectors=sum(1 for v in p7.get(key, {}).values() if v["error"]),
                         evidence=" || ".join((base["evidences"] or [])[:2])))
    with (OUT / "tables/V02-syntax-ledger.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    crit_a = Counter("grammar" if not r["normalized_compiles"] else "contract" for r in rows)
    crit_b = Counter()
    for r in rows:
        if "```" in r["flags"] or "contract_mismatch" in r["flags"]:
            crit_b["contract_or_format"] += 1
        elif not r["raw_compiles"]:
            crit_b["raw_failure_not_recovered"] += 1
        else:
            crit_b["other"] += 1
    # pipeline differences and affected cells
    diffs = []
    for key in p7:
        if key not in p5: continue
        ok7 = p7[key].get("google/gemma-4-E4B-it", {}).get("compile_ok")
        if ok7 is None: continue
        sig5 = p5[key]  # True = compile failed
        if sig5 != (not ok7):
            diffs.append(dict(candidate_key=key, phase5_compile_failed=sig5, phase7_compile_ok=ok7,
                              reference="|".join(ref.get(key, ())),
                              detectors_with_phase7_failure=sum(1 for v in p7.get(key, {}).values() if v["error"])))
    with (OUT / "tables/V02-pipeline-differences.csv").open("w", newline="", encoding="utf-8") as h:
        fields = ["candidate_key", "phase5_compile_failed", "phase7_compile_ok", "reference", "detectors_with_phase7_failure"]
        w = csv.DictWriter(h, fieldnames=fields); w.writeheader(); w.writerows(diffs)
    print(json.dumps({"syntax_candidates": len(rows), "criterion_normalized": dict(crit_a),
                      "criterion_flags": dict(crit_b), "pipeline_differences": diffs,
                      "per_candidate": rows}, indent=1)[:4000])


if __name__ == "__main__":
    main()
