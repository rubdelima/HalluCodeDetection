#!/usr/bin/env python3
"""S5 - label integrity for the five RQ2 conditions."""
from __future__ import annotations
import csv, json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CANON = ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"
OUT = ROOT / "analysis/rq2_evidence_investigation/audit_labels"
LEVELS = ("syntax", "runtime", "functional", "correct")
CONDS = {"base-e4b": "google/gemma-4-E4B-it", "ft-best": "trained/gemma-4-e4b-best",
         "ft-weighted-mf1": "trained/gemma-4-e4b-weighted-macro-f1-best",
         "ft-balanced-mf1": "trained/gemma-4-e4b-balanced-macro-f1-best",
         "ft-balanced-acc": "trained/gemma-4-e4b-balanced-accuracy-retrained"}


def ls(t): return tuple(sorted(x for x in (t or "").split("|") if x))


def majority(v):
    top = Counter(v).most_common()
    return None if len(top) > 1 and top[0][1] == top[1][1] else top[0][0]


def load():
    per = defaultdict(lambda: defaultdict(list)); ref_rows = defaultdict(set); expected = {}
    with CANON.open(encoding="utf-8") as h:
        for r in csv.DictReader(h):
            name = next((n for n, m in CONDS.items() if m == r["detector_model"]), None)
            if name is None:
                continue
            p = ls(r["predicted_labels"])
            per[name][r["candidate_key"]].append(p)
            ref_rows[r["candidate_key"]].add(ls(r["expected_labels"]))
            expected[r["candidate_key"]] = ls(r["expected_labels"])
    return per, ref_rows, expected


def alert(p): return any(x in p for x in LEVELS[:3])


def metrics(pred, expected, keys):
    n = len(keys); exact = sum(1 for c in keys if pred[c] == expected[c]); f1s = []
    out = {}
    for lv in LEVELS:
        tp = sum(1 for c in keys if lv in pred[c] and lv in expected[c])
        fp = sum(1 for c in keys if lv in pred[c] and lv not in expected[c])
        fn = sum(1 for c in keys if lv not in pred[c] and lv in expected[c])
        f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0
        f1s.append(f1); out[lv] = (tp, fp, fn, f1)
    a = dict(tp=0, fp=0, fn=0, tn=0)
    for c in keys:
        y, p = alert(expected[c]), alert(pred[c])
        a["tp" if y and p else "fp" if p else "fn" if y else "tn"] += 1
    return dict(n=n, exact_n=exact, exact=round(exact / n, 6), macro_f1=round(sum(f1s) / 4, 6),
                alert=a, alert_p=round(a["tp"] / (a["tp"] + a["fp"]), 6) if a["tp"] + a["fp"] else None,
                alert_r=round(a["tp"] / (a["tp"] + a["fn"]), 6) if a["tp"] + a["fn"] else None)


def main():
    per, ref_rows, expected = load(); OUT.mkdir(parents=True, exist_ok=True)
    off, incons = [], []
    for name, d in per.items():
        for cand, reps in d.items():
            for i, p in enumerate(reps):
                bad = [x for x in p if x not in LEVELS]
                if bad:
                    off.append(dict(condition=name, candidate_key=cand, replica=i + 1,
                                    prediction="|".join(p), offending="|".join(bad)))
    with (OUT / "RQ2-offvocabulary.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=["condition", "candidate_key", "replica", "prediction", "offending"])
        w.writeheader(); w.writerows(off)
    # inconsistencies per condition
    for name, d in per.items():
        for cand, reps in d.items():
            maj = majority(reps)
            empty = sum(1 for p in reps if not p)
            dups = sum(1 for p in reps if len(p) != len(set(p)))
            contra = sum(1 for p in reps if "correct" in p and len(set(p)) > 1)
            offc = sum(1 for p in reps if any(x not in LEVELS for x in p))
            if empty or dups or contra or offc:
                incons.append(dict(condition=name, candidate_key=cand, empty_replicas=empty,
                                   duplicate_label_replicas=dups, correct_plus_error_replicas=contra,
                                   offvocabulary_replicas=offc, majority="|".join(maj) if maj else "TIE"))
    with (OUT / "RQ2-label-inconsistencies.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=["condition", "candidate_key", "empty_replicas", "duplicate_label_replicas",
                                          "correct_plus_error_replicas", "offvocabulary_replicas", "majority"])
        w.writeheader(); w.writerows(incons)
    # influence on ft-balanced-acc: as stored vs vocabulary-filtered vs candidate excluded
    keys = list(expected); d = per["ft-balanced-acc"]
    stored = {c: majority(v) for c, v in d.items()}
    filtered = {c: tuple(x for x in stored[c] if x in LEVELS) if stored[c] else stored[c] for c in stored}
    affected = sorted({r["candidate_key"] for r in off})
    rows = []
    for label, pred, ks in (("as_stored", stored, keys), ("vocabulary_filtered", filtered, keys),
                            ("affected_candidate_excluded", stored, [c for c in keys if c not in affected])):
        m = metrics(pred, expected, ks)
        rows.append(dict(condition="ft-balanced-acc", treatment=label, **m,
                         alert_tp=m["alert"]["tp"], alert_fp=m["alert"]["fp"],
                         alert_fn=m["alert"]["fn"], alert_tn=m["alert"]["tn"]))
    with (OUT / "RQ2-label-sensitivity.csv").open("w", newline="", encoding="utf-8") as h:
        fields = ["condition", "treatment", "n", "exact_n", "exact", "macro_f1", "alert_p", "alert_r",
                  "alert_tp", "alert_fp", "alert_fn", "alert_tn"]
        w = csv.DictWriter(h, fieldnames=fields); w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})
    # expected-label integrity
    multi = [c for c in keys if len(ref_rows[c]) > 1]
    outside = [c for c in keys if any(x not in LEVELS for x in expected[c])]
    print(json.dumps({"offvocabulary_rows": len(off), "affected_candidates": affected,
                      "conditions_with_offvocabulary": sorted({r["condition"] for r in off}),
                      "inconsistency_candidates": len(incons), "expected_inconsistent": len(multi),
                      "expected_outside_vocabulary": len(outside), "sensitivity": rows}, indent=1, default=str))


if __name__ == "__main__":
    main()
