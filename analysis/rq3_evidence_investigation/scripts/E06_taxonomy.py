#!/usr/bin/env python3
"""E06 - subtype sensitivities and multilabel crosswalk for RQ3."""
from __future__ import annotations
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rq3_common as c

OUT = c.ROOT / "analysis/rq3_evidence_investigation/taxonomy"
P4_CANON = c.ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"


def main():
    db = c.dataset_base()
    ex_by = c.examples_by_task()
    from src.evaluations.classify import _build_candidate_code
    # subtype of each test candidate
    ref, subtype = {}, {}
    for (task, model), rec in db.items():
        key = c.candidate_key(task, model, rec["code"])
        ref[key] = rec["levels"]
        st = []
        if "syntax" in rec["levels"]:
            compiles = None
            ex = ex_by.get(task)
            if ex is not None:
                try:
                    compile(_build_candidate_code(ex, rec["code"]), "<c>", "exec"); compiles = True
                except SyntaxError:
                    compiles = False
                except Exception:
                    compiles = None
            st.append("syntax_contract" if compiles else "syntax_grammar")
        if "runtime" in rec["levels"]:
            st.append("runtime_timeout" if rec["exception_type"] == "Timeout" else "runtime_exception")
        if "functional" in rec["levels"]:
            st.append("functional")
        if not st:
            st.append("correct")
        subtype[key] = tuple(sorted(st))
    # phase4 / phase7
    per4 = defaultdict(lambda: defaultdict(list))
    with P4_CANON.open(encoding="utf-8") as h:
        for r in csv.DictReader(h):
            per4[r["detector_model"]][r["candidate_key"]].append(c.pipe_labels(r["predicted_labels"]))
    p4 = {m: {k: c.majority(v) for k, v in d.items()} for m, d in per4.items()}
    p7 = {}
    for path in (c.PHASE7_LOCAL, c.PHASE7_HOSTED):
        for line in path.open():
            r = json.loads(line)
            task, _, gen = c.sample_parts(r["sample_id"])
            base = db.get((task, gen))
            if not base: continue
            p7.setdefault(r["model_id"], {})[c.candidate_key(task, gen, base["code"])] = c.pipe_labels(r["predicted_levels"])
    # subtype metrics restricted to the held-out test cohort
    test_keys = set(p4["gpt-oss:20b"]) & set(ref)
    subtype = {k: v for k, v in subtype.items() if k in test_keys}
    rows = []
    for grp, name in ((subtype, "test_cohort"),):
        cnt = Counter()
        for key, st in subtype.items():
            for s in st: cnt[s] += 1
        for s, n in sorted(cnt.items()):
            rows.append(dict(cohort=name, subtype=s, candidates=n, share=round(n / len(subtype), 6)))
    c.write_csv(OUT / "RQ3-subtype-counts.csv", rows)
    # per subtype detection before/after (mean over detectors with match)
    per = []
    for s in ("syntax_grammar", "syntax_contract", "runtime_exception", "runtime_timeout", "functional"):
        keys = [k for k, st in subtype.items() if s in st]
        if not keys: continue
        parent = s.split("_")[0]
        for m in sorted(set(p4) & set(p7)):
            ks = [k for k in keys if p4[m].get(k) is not None and k in p7[m]]
            if not ks: continue
            before = sum(1 for k in ks if parent in p4[m][k])
            after = sum(1 for k in ks if parent in p7[m][k])
            per.append(dict(subtype=s, detector=m, n=len(ks),
                            detected_before=before, detected_after=after,
                            recall_before=round(before / len(ks), 6), recall_after=round(after / len(ks), 6),
                            delta=round((after - before) / len(ks), 6)))
    c.write_csv(OUT / "RQ3-subtype-metrics.csv", per)
    # multilabel crosswalk
    cross = Counter((tuple(sorted(ref[k])), subtype[k]) for k in subtype)
    c.write_csv(OUT / "RQ3-multilabel-crosswalk.csv",
                [dict(reference_labels="|".join(k[0]), subtypes="|".join(k[1]), candidates=v) for k, v in sorted(cross.items())])
    print(json.dumps({"subtypes": rows, "subtype_detection_sample": per[:6]}, indent=1))


if __name__ == "__main__":
    main()
