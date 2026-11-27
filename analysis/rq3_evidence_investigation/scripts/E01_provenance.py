#!/usr/bin/env python3
"""E01 - provenance, cohort inventory and pairing audit for RQ3."""
from __future__ import annotations
import hashlib, json
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rq3_common as c

OUT = c.ROOT / "analysis/rq3_evidence_investigation"
P4_CANON = c.ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"


def fingerprint(path: Path) -> dict:
    raw = path.read_bytes()
    rows = 0
    if path.suffix in {".jsonl", ".json"}:
        text = raw.decode("utf-8", "ignore")
        rows = text.count("\n") if path.suffix == ".jsonl" else 1
    return dict(path=str(path.relative_to(c.ROOT)), bytes=len(raw),
                sha256=hashlib.sha256(raw).hexdigest(), rows=rows)


def main():
    db = c.dataset_base()
    # ---- fingerprints
    files = [c.PHASE5, c.PHASE7_LOCAL, c.PHASE7_HOSTED, c.PHASE6_DIRECT, c.PHASE6_AGENTIC,
             c.PHASE6_HOSTED, c.PHASE4, c.DATASET_BASE, c.SPLIT_DUMP, P4_CANON]
    fp = [fingerprint(p) for p in files]
    c.write_csv(OUT / "provenance/file-fingerprints.csv", fp)
    # ---- phase 4 canonical rows
    import csv
    p4 = list(csv.DictReader(P4_CANON.open(encoding="utf-8")))
    p4_models = Counter(r["detector_model"] for r in p4)
    p4_cands = defaultdict(set)
    for r in p4:
        p4_cands[r["detector_model"]].add(r["candidate_key"])
    # ---- phase 7
    p7_rows = []
    for path in (c.PHASE7_LOCAL, c.PHASE7_HOSTED):
        for line in path.open():
            p7_rows.append(json.loads(line))
    p7_models = Counter(r["model_id"] for r in p7_rows)
    p7_cands = defaultdict(set); p7_feedback_keys = Counter(); p7_errors = 0; p7_empty = 0
    for r in p7_rows:
        task, _, model = c.sample_parts(r["sample_id"])
        base = db.get((task, model))
        if base is None:
            continue
        p7_cands[r["model_id"]].add(c.candidate_key(task, model, base["code"]))
        tf = r.get("tool_feedback") or {}
        if isinstance(tf, str):
            try: tf = json.loads(tf.replace("'", '"'))
            except Exception: tf = {}
        p7_feedback_keys.update(tf.keys())
        if r.get("error"): p7_errors += 1
        if not r.get("predicted_levels"): p7_empty += 1
    # ---- phase 5
    p5 = [json.loads(l) for l in c.PHASE5.open()]
    p5_status = Counter(r["status"] for r in p5)
    p5_tools = Counter(r["tool"] for r in p5)
    p5_test = Counter(r["is_test"] for r in p5)
    p5_samples = {(r["sample_id"]) for r in p5}
    p7_samples = {r["sample_id"] for r in p7_rows}
    # ---- phase 6
    p6 = {}
    for name, path in (("direct", c.PHASE6_DIRECT), ("agentic", c.PHASE6_AGENTIC), ("hosted", c.PHASE6_HOSTED)):
        rows = [json.loads(l) for l in path.open()]
        p6[name] = dict(rows=len(rows), models=len({r["model"] for r in rows}),
                        rounds=Counter(len(r.get("rounds") or []) for r in rows),
                        with_final=sum(1 for r in rows if (r.get("final_code") or "").strip()),
                        errors=sum(1 for r in rows if r.get("error")))
    # ---- cohorts table
    cohorts = [
        dict(setting="1_standalone_static", cohort="phase5_T1_corpus", source=str(c.PHASE5.relative_to(c.ROOT)),
             unit="tool x candidate", rows=len(p5), candidates=len({r["sample_id"] for r in p5}),
             models=1, notes=f"6 tools x 6,193 candidates; test subset {p5_test['True']} rows"),
        dict(setting="2_paired_feedback", cohort="phase4_no_feedback", source=str(P4_CANON.relative_to(c.ROOT)),
             unit="detector x candidate (3 replicas)", rows=len(p4), candidates=len({r["candidate_key"] for r in p4}),
             models=len(p4_models), notes="20 detectors; canonical majority per candidate"),
        dict(setting="2_paired_feedback", cohort="phase7_with_feedback_local", source=str(c.PHASE7_LOCAL.relative_to(c.ROOT)),
             unit="detector x candidate", rows=sum(1 for r in p7_rows if Path(str(c.PHASE7_LOCAL)).exists()),
             candidates=len({r["sample_id"] for r in p7_rows if r["model_id"] in p7_models and r["model_id"] in {
                 m for m, n in p7_models.items() if n == 1243}}), models=len(p7_models),
             notes="18 local+HF+fine-tuned detectors x 1,243; hosted rows in separate file"),
        dict(setting="3_iterative_revision", cohort="phase6_direct", source=str(c.PHASE6_DIRECT.relative_to(c.ROOT)),
             unit="model x task", rows=p6["direct"]["rows"], candidates=p6["direct"]["rows"],
             models=p6["direct"]["models"], notes=f"rounds histogram {dict(p6['direct']['rounds'])}"),
        dict(setting="3_iterative_revision", cohort="phase6_agentic", source=str(c.PHASE6_AGENTIC.relative_to(c.ROOT)),
             unit="model x task", rows=p6["agentic"]["rows"], candidates=p6["agentic"]["rows"],
             models=p6["agentic"]["models"], notes=f"rounds histogram {dict(p6['agentic']['rounds'])}"),
        dict(setting="3_iterative_revision", cohort="phase6_hosted", source=str(c.PHASE6_HOSTED.relative_to(c.ROOT)),
             unit="model x task", rows=p6["hosted"]["rows"], candidates=p6["hosted"]["rows"],
             models=p6["hosted"]["models"], notes=f"rounds histogram {dict(p6['hosted']['rounds'])}"),
    ]
    c.write_csv(OUT / "provenance/experiment-cohorts.csv", cohorts)
    roster = []
    for m, n in sorted(p4_models.items()):
        roster.append(dict(setting="phase4", model_id=m, role="general", rows=n, candidates=len(p4_cands[m])))
    for m, n in sorted(p7_models.items()):
        roster.append(dict(setting="phase7", model_id=m, role="general_or_finetuned", rows=n, candidates=len(p7_cands[m])))
    c.write_csv(OUT / "provenance/model-roster.csv", roster)
    # ---- matching audit
    checks = []
    for m in sorted(set(p4_cands) | set(p7_cands)):
        a, b = p4_cands.get(m, set()), p7_cands.get(m, set())
        checks.append(dict(detector=m, phase4_candidates=len(a), phase7_candidates=len(b),
                           intersection=len(a & b), phase4_only=len(a - b), phase7_only=len(b - a)))
    c.write_csv(OUT / "provenance/matching-audit.csv", checks)
    manifest = {
        "fingerprints": fp,
        "phase4": {"rows": len(p4), "models": len(p4_models)},
        "phase7": {"rows": len(p7_rows), "models": len(p7_models), "errors": p7_errors,
                   "empty_predictions": p7_empty, "feedback_keys": dict(p7_feedback_keys),
                   "feedback_rows_with_compile": sum(1 for r in p7_rows if isinstance(r.get("tool_feedback"), dict) and "compile_ok" in r["tool_feedback"])},
        "phase5": {"rows": len(p5), "tools": dict(p5_tools), "status": dict(p5_status), "is_test": dict(p5_test),
                   "sample_coverage_of_phase7": len(p5_samples & p7_samples)},
        "phase6": p6,
        "pairing": {"models_fully_matched": sum(1 for x in checks if x["phase4_only"] == 0 and x["phase7_only"] == 0),
                    "models_total": len(checks)},
    }
    (OUT / "provenance/RQ3-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2)[:4000])


if __name__ == "__main__":
    main()
