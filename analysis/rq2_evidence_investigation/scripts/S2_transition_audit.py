#!/usr/bin/env python3
"""S2 - reconcile exact-set transitions with binary alert transitions."""
from __future__ import annotations
import csv, json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CANON = ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"
OUT = ROOT / "analysis/rq2_evidence_investigation/audit_transitions"
BASE = "google/gemma-4-E4B-it"
VARS = {
    "ft-best": "trained/gemma-4-e4b-best",
    "ft-weighted-mf1": "trained/gemma-4-e4b-weighted-macro-f1-best",
    "ft-balanced-mf1": "trained/gemma-4-e4b-balanced-macro-f1-best",
    "ft-balanced-acc": "trained/gemma-4-e4b-balanced-accuracy-retrained",
}


def ls(t): return tuple(sorted(x for x in (t or "").split("|") if x))


def majority(v):
    top = Counter(v).most_common()
    return None if len(top) > 1 and top[0][1] == top[1][1] else top[0][0]


def load():
    per = defaultdict(lambda: defaultdict(list)); ref = {}; task = {}
    with CANON.open(encoding="utf-8") as h:
        for r in csv.DictReader(h):
            m = r["detector_model"]
            if m != BASE and m not in VARS.values():
                continue
            per[m][r["candidate_key"]].append(ls(r["predicted_labels"]))
            ref[r["candidate_key"]] = ls(r["expected_labels"]); task[r["candidate_key"]] = r["task_id"]
    return {m: {c: majority(v) for c, v in d.items()} for m, d in per.items()}, ref, task


def alert(p): return any(x in p for x in ("syntax", "runtime", "functional"))


def main():
    pred, ref, task = load(); OUT.mkdir(parents=True, exist_ok=True)
    keys = [c for c in ref if pred[BASE].get(c) is not None]
    fail = [c for c in keys if alert(ref[c])]
    corr = [c for c in keys if not alert(ref[c])]
    exact_rows, alert_rows, cross, strata, conc = [], [], [], [], []
    for name, model in VARS.items():
        p, b = pred[model], pred[BASE]
        def cls(c):
            y, x, z = ref[c], b[c], p[c]
            if alert(y) and not alert(x) and alert(z): return "newly_signalled"
            if alert(y) and alert(x) and not alert(z): return "cleared"
            if alert(y) and alert(x) and alert(z): return "both_alert"
            if alert(y): return "both_silent"
            if not alert(x) and alert(z): return "false_alarm_introduced"
            if alert(x) and not alert(z): return "false_alarm_removed"
            if alert(x) and alert(z): return "both_alert"
            return "both_silent"
        exact = Counter()
        for c in keys:
            x, z = b[c], p[c]
            exact["both_right" if (x == ref[c] and z == ref[c]) else
                  "corrected" if (x != ref[c] and z == ref[c]) else
                  "regressed" if (x == ref[c] and z != ref[c]) else "both_wrong"] += 1
        exact_rows.append(dict(condition=name, n=len(keys), **exact,
                               net=exact["corrected"] - exact["regressed"]))
        at = Counter(cls(c) for c in keys)
        alert_rows.append(dict(condition=name,
                               failing_newly_signalled=sum(1 for c in fail if cls(c) == "newly_signalled"),
                               failing_cleared=sum(1 for c in fail if cls(c) == "cleared"),
                               failing_net_on_alerted=sum(1 for c in fail if cls(c) == "newly_signalled") - sum(1 for c in fail if cls(c) == "cleared"),
                               failing_both_alert=sum(1 for c in fail if cls(c) == "both_alert"),
                               failing_both_silent=sum(1 for c in fail if cls(c) == "both_silent"),
                               correct_false_alarm_removed=sum(1 for c in corr if cls(c) == "false_alarm_removed"),
                               correct_false_alarm_introduced=sum(1 for c in corr if cls(c) == "false_alarm_introduced"),
                               correct_both_alert=sum(1 for c in corr if cls(c) == "both_alert"),
                               correct_both_silent=sum(1 for c in corr if cls(c) == "both_silent")))
        # crosswalk: alert category x exact transition, per stratum
        for stratum, subset in (("failing", fail), ("correct", corr)):
            tab = Counter((cls(c), "both_right" if (b[c] == ref[c] and p[c] == ref[c]) else
                           "corrected" if (b[c] != ref[c] and p[c] == ref[c]) else
                           "regressed" if (b[c] == ref[c] and p[c] != ref[c]) else "both_wrong") for c in subset)
            for (a, e), n in sorted(tab.items()):
                cross.append(dict(condition=name, stratum=stratum, binary_alert_change=a, exact_transition=e, n=n))
        strata.append(dict(condition=name, correct_stratum=len(corr), failing_stratum=len(fail),
                           false_alarm_change=sum(1 for c in corr if cls(c) == "false_alarm_removed") - sum(1 for c in corr if cls(c) == "false_alarm_introduced"),
                           missed_change=sum(1 for c in fail if cls(c) == "cleared") - sum(1 for c in fail if cls(c) == "newly_signalled"),
                           note="both changes have their own denominator; do not combine"))
        corr_ids = [c for c in keys if b[c] != ref[c] and p[c] == ref[c]]
        reg_ids = [c for c in keys if b[c] == ref[c] and p[c] != ref[c]]
        tc = Counter(task[c] for c in corr_ids)
        gen = Counter(c.split(":", 2)[2] for c in corr_ids)
        conc.append(dict(condition=name, corrections=len(corr_ids), tasks_covered=len(tc),
                         top5_task_share=round(sum(v for _, v in tc.most_common(5)) / max(1, len(corr_ids)), 4),
                         generators_covered=len(gen),
                         largest_generator_share=round(max(gen.values()) / max(1, len(corr_ids)), 4) if gen else 0,
                         regressions=len(reg_ids), regression_tasks=len({task[c] for c in reg_ids})))
    def dump(path, rows, fields=None):
        fields = fields or list(rows[0])
        with path.open("w", newline="", encoding="utf-8") as h:
            w = csv.DictWriter(h, fieldnames=fields); w.writeheader(); w.writerows(rows)
    dump(OUT / "RQ2-exact-transitions.csv", exact_rows)
    dump(OUT / "RQ2-alert-transitions.csv", alert_rows)
    dump(OUT / "RQ2-transition-crosswalk.csv", cross)
    dump(OUT / "RQ2-stratum-denominators.csv", strata)
    dump(OUT / "RQ2-transition-concentration.csv", conc)
    print(json.dumps({"exact": exact_rows, "alert": alert_rows, "strata": strata, "concentration": conc}, indent=1))


if __name__ == "__main__":
    main()
