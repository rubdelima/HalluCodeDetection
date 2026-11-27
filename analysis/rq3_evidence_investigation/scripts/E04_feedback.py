#!/usr/bin/env python3
"""E04 - paired detection with and without compiler/Pyright feedback (Phase 4 vs Phase 7)."""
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


def metrics(pairs):
    tp = sum(1 for y, p in pairs if y and p); fp = sum(1 for y, p in pairs if p and not y)
    fn = sum(1 for y, p in pairs if y and not p); tn = sum(1 for y, p in pairs if not y and not p)
    return dict(tp=tp, fp=fp, fn=fn, tn=tn,
                precision=(round(tp / (tp + fp), 6) if tp + fp else None),
                recall=(round(tp / (tp + fn), 6) if tp + fn else None),
                f1=(round(2 * tp / (2 * tp + fp + fn), 6) if 2 * tp + fp + fn else None),
                fpr=(round(fp / (fp + tn), 6) if fp + tn else None))


def main():
    db = c.dataset_base()
    # phase 4 majority
    per4 = defaultdict(lambda: defaultdict(list)); ref = {}
    with P4_CANON.open(encoding="utf-8") as h:
        for r in csv.DictReader(h):
            per4[r["detector_model"]][r["candidate_key"]].append(c.pipe_labels(r["predicted_labels"]))
            ref[r["candidate_key"]] = c.pipe_labels(r["expected_labels"])
    p4 = {m: {k: c.majority(v) for k, v in d.items()} for m, d in per4.items()}
    # phase 7
    rows7 = []
    for path in (c.PHASE7_LOCAL, c.PHASE7_HOSTED):
        rows7.extend(json.loads(l) for l in path.open())
    p7, feedback = {}, {}
    for r in rows7:
        task, _, gen = c.sample_parts(r["sample_id"])
        base = db.get((task, gen))
        if not base:
            continue
        key = c.candidate_key(task, gen, base["code"])
        labels = c.pipe_labels(r["predicted_levels"])
        p7.setdefault(r["model_id"], {})[key] = labels
        tf = r.get("tool_feedback") or {}
        feedback[key] = tf
    cond, exact_tr, alert_tr, perclass = [], [], [], []
    for m in sorted(set(p7) & set(p4)):
        keys = [k for k in ref if p4[m].get(k) is not None and k in p7[m]]
        pair = [(ref[k], p4[m][k], p7[m][k]) for k in keys]
        # aggregate exact-set and alert
        base_exact = sum(1 for y, a, b in pair if a == y); new_exact = sum(1 for y, a, b in pair if b == y)
        base_alert = metrics([(c.alert(y), c.alert(a)) for y, a, b in pair])
        new_alert = metrics([(c.alert(y), c.alert(b)) for y, a, b in pair])
        cond.append(dict(detector=m, block=block_of(m), n=len(keys),
                         exact_before=round(base_exact / len(keys), 6), exact_after=round(new_exact / len(keys), 6),
                         exact_delta=round((new_exact - base_exact) / len(keys), 6),
                         alert_precision_before=base_alert["precision"], alert_precision_after=new_alert["precision"],
                         alert_recall_before=base_alert["recall"], alert_recall_after=new_alert["recall"],
                         alert_fp_before=base_alert["fp"], alert_fp_after=new_alert["fp"],
                         invalid_after=sum(1 for k in keys if not p7[m][k])))
        # exact transitions
        for k in keys:
            y, a, b = ref[k], p4[m][k], p7[m][k]
            ex = ("both_right" if a == y and b == y else "corrected" if a != y and b == y else
                  "regressed" if a == y and b != y else "both_wrong")
            exact_tr.append(dict(detector=m, candidate_key=k, transition=ex,
                                 reference="|".join(y), before="|".join(a), after="|".join(b)))
            # alert transitions on the matching stratum
            stratum = "failing" if c.alert(y) else "correct"
            at = ("newly_flagged" if stratum == "failing" and not c.alert(a) and c.alert(b) else
                  "lost_alert" if stratum == "failing" and c.alert(a) and not c.alert(b) else
                  "both_alert" if stratum == "failing" and c.alert(a) and c.alert(b) else
                  "both_silent" if stratum == "failing" else
                  "false_alarm_removed" if c.alert(a) and not c.alert(b) else
                  "false_alarm_introduced" if not c.alert(a) and c.alert(b) else
                  "both_alert" if c.alert(a) else "both_silent")
            alert_tr.append(dict(detector=m, candidate_key=k, stratum=stratum, transition=at,
                                 reference="|".join(y), before="|".join(a), after="|".join(b)))
        # per class
        for lv in c.LEVELS:
            before = metrics([(lv in y, lv in a) for y, a, b in pair])
            after = metrics([(lv in y, lv in b) for y, a, b in pair])
            perclass.append(dict(detector=m, block=block_of(m), label=lv, n=len(keys),
                                 recall_before=before["recall"], recall_after=after["recall"],
                                 precision_before=before["precision"], precision_after=after["precision"],
                                 fp_before=before["fp"], fp_after=after["fp"],
                                 delta_recall=(None if None in (before["recall"], after["recall"]) else round(after["recall"] - before["recall"], 6)),
                                 delta_precision=(None if None in (before["precision"], after["precision"]) else round(after["precision"] - before["precision"], 6))))
    c.write_csv(OUT / "RQ3-condition-metrics.csv", cond)
    c.write_csv(OUT / "RQ3-exact-transitions.csv", exact_tr)
    c.write_csv(OUT / "RQ3-alert-transitions.csv", alert_tr)
    c.write_csv(OUT / "RQ3-per-class-deltas.csv", perclass)
    # summary by block (mean)
    agg = []
    for b in sorted({x["block"] for x in cond}):
        sel = [x for x in cond if x["block"] == b]
        agg.append(dict(block=b, detectors=len(sel),
                        mean_exact_before=round(sum(x["exact_before"] for x in sel) / len(sel), 6),
                        mean_exact_after=round(sum(x["exact_after"] for x in sel) / len(sel), 6),
                        mean_exact_delta=round(sum(x["exact_delta"] for x in sel) / len(sel), 6),
                        mean_alert_recall_before=round(sum(x["alert_recall_before"] for x in sel) / len(sel), 6),
                        mean_alert_recall_after=round(sum(x["alert_recall_after"] for x in sel) / len(sel), 6),
                        mean_fp_before=round(sum(x["alert_fp_before"] for x in sel) / len(sel), 2),
                        mean_fp_after=round(sum(x["alert_fp_after"] for x in sel) / len(sel), 2)))
    c.write_csv(OUT / "RQ3-block-aggregates.csv", agg)
    print(json.dumps({"conditions": len(cond), "agg": agg}, indent=1))


if __name__ == "__main__":
    main()
