#!/usr/bin/env python3
"""V01 - account for all 24,860 feedback pairs and every exclusion reason."""
from __future__ import annotations
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "analysis/rq3_evidence_investigation/scripts"))
import rq3_common as c

OUT = ROOT / "analysis/rq3_evidence_investigation/final_verification"
P4_CANON = ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"


def main():
    db = c.dataset_base()
    # phase 4: majority per (detector, candidate_key); track ties
    per = defaultdict(lambda: defaultdict(list)); ref = {}; idx4 = {}
    with P4_CANON.open(encoding="utf-8") as h:
        for r in csv.DictReader(h):
            per[r["detector_model"]][r["candidate_key"]].append(c.pipe_labels(r["predicted_labels"]))
            ref[r["candidate_key"]] = c.pipe_labels(r["expected_labels"])
            idx4[(r["detector_model"], r["candidate_key"])] = r["sample_index"]
    p4 = {}; p4_tie = set()
    for m, d in per.items():
        for k, vals in d.items():
            maj = c.majority(vals)
            if maj is None: p4_tie.add((m, k))
            else: p4[(m, k)] = maj
    # phase 7
    p7 = {}; flags = {}
    for path in (c.PHASE7_LOCAL, c.PHASE7_HOSTED):
        for line in path.open():
            r = json.loads(line)
            task, _, gen = c.sample_parts(r["sample_id"])
            base = db.get((task, gen))
            if not base: continue
            key = c.candidate_key(task, gen, base["code"])
            labels = c.pipe_labels(r["predicted_levels"])
            error = bool(r.get("error"))
            raw = r.get("judge_response", {}).get("raw_response", "")
            empty = not labels
            p7[(r["model_id"], key)] = labels
            flags[(r["model_id"], key)] = dict(error=error, empty=empty, raw_empty=(raw == ""))
    detectors = sorted({m for m, _ in p4} | {m for m, _ in p7})
    keys = sorted(ref)
    status = Counter(); rows = []
    for m in detectors:
        for k in keys:
            has4 = (m, k) in p4 or (m, k) in p4_tie
            has7 = (m, k) in p7
            tie4 = (m, k) in p4_tie
            fl = flags.get((m, k), {})
            if tie4:
                primary = "phase4_tie"
            elif not has4:
                primary = "phase4_missing"
            elif not has7:
                primary = "phase7_request_missing"
            elif fl.get("error"):
                primary = "phase7_error"
            elif fl.get("empty"):
                primary = "phase7_empty_prediction"
            else:
                primary = "valid"
            status[primary] += 1
            rows.append(dict(detector=m, candidate_key=k, reference="|".join(ref[k]),
                             before="|".join(p4.get((m, k), ())), after="|".join(p7.get((m, k), ())),
                             phase4_tie=tie4, phase7_error=fl.get("error", False),
                             phase7_empty=fl.get("empty", False), primary_status=primary))
    with (OUT / "tables/V01-pair-status.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    # transitions over valid pairs, and sensitivity including empty predictions as empty sets
    def transitions(filter_fn):
        cnt = Counter()
        for r in rows:
            if not filter_fn(r): continue
            y = c.pipe_labels(r["reference"]); a = c.pipe_labels(r["before"]); b = c.pipe_labels(r["after"])
            tr = "both_right" if a == y and b == y else "corrected" if a != y and b == y else \
                 "regressed" if a == y and b != y else "both_wrong"
            cnt[tr] += 1
        return cnt
    valid_only = transitions(lambda r: r["primary_status"] == "valid")
    include_empty = transitions(lambda r: r["primary_status"] in ("valid", "phase7_empty_prediction"))
    def row(cohort, cnt):
        return dict(cohort=cohort, total=sum(cnt.values()) if cohort == "all pairs" else "",
                    valid=cnt.get("valid", ""), phase4_tie=cnt.get("phase4_tie", ""),
                    phase4_missing=cnt.get("phase4_missing", ""), phase7_missing=cnt.get("phase7_request_missing", ""),
                    phase7_error=cnt.get("phase7_error", ""), phase7_empty=cnt.get("phase7_empty_prediction", ""),
                    both_right=cnt.get("both_right", ""), corrected=cnt.get("corrected", ""),
                    regressed=cnt.get("regressed", ""), both_wrong=cnt.get("both_wrong", ""))
    summary = [row("all pairs", status), row("valid only", valid_only), row("valid + empty-as-empty", include_empty)]
    with (OUT / "tables/V01-denominators.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)
    # detailed accounting for the six error rows and the 19 ties
    errors = [r for r in rows if r["phase7_error"]]
    ties = [r for r in rows if r["phase4_tie"]]
    empty_rows = [r for r in rows if r["phase7_empty"]]
    def tr_of(r):
        y = c.pipe_labels(r["reference"]); a = c.pipe_labels(r["before"]); b = c.pipe_labels(r["after"])
        return ("both_right" if a == y and b == y else "corrected" if a != y and b == y else
                "regressed" if a == y and b != y else "both_wrong")
    err_detail = [dict(detector=r["detector"], candidate_key=r["candidate_key"],
                       transition=tr_of(r), reference=r["reference"], after=r["after"], empty=r["phase7_empty"])
                  for r in errors]
    tie_detail = [dict(detector=r["detector"], candidate_key=r["candidate_key"]) for r in ties]
    with (OUT / "tables/V01-error-and-tie-rows.csv").open("w", newline="", encoding="utf-8") as h:
        fields = ["kind", "detector", "candidate_key", "transition", "reference", "after", "empty"]
        w = csv.DictWriter(h, fieldnames=fields); w.writeheader()
        for r in err_detail:
            w.writerow(dict(kind="phase7_error", **r))
        for r in tie_detail:
            w.writerow(dict(kind="phase4_tie", **r))
    # per-detector deltas over valid pairs
    per_det = []
    for m in detectors:
        sel = [r for r in rows if r["detector"] == m and r["primary_status"] == "valid"]
        if not sel: continue
        eb = sum(1 for r in sel if c.pipe_labels(r["before"]) == c.pipe_labels(r["reference"]))
        ea = sum(1 for r in sel if c.pipe_labels(r["after"]) == c.pipe_labels(r["reference"]))
        def rec(arm):
            tp = sum(1 for r in sel if c.alert(c.pipe_labels(r["reference"])) and c.alert(c.pipe_labels(r[arm])))
            fn = sum(1 for r in sel if c.alert(c.pipe_labels(r["reference"])) and not c.alert(c.pipe_labels(r[arm])))
            return tp / (tp + fn) if tp + fn else None
        per_det.append(dict(detector=m, n=len(sel), exact_before=round(eb / len(sel), 6),
                            exact_after=round(ea / len(sel), 6), exact_delta=round((ea - eb) / len(sel), 6),
                            recall_before=None if rec("before") is None else round(rec("before"), 6),
                            recall_after=None if rec("after") is None else round(rec("after"), 6)))
    with (OUT / "tables/V01-per-detector.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(per_det[0])); w.writeheader(); w.writerows(per_det)
    print(json.dumps({"status": dict(status), "valid": dict(valid_only),
                      "errors": err_detail, "ties": tie_detail,
                      "empty_rows": len(empty_rows),
                      "mean_exact_delta": round(sum(x["exact_delta"] for x in per_det) / len(per_det), 6)}, indent=1))


if __name__ == "__main__":
    main()
