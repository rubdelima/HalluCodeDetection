#!/usr/bin/env python3
"""S1 - independent recomputation of RQ2 performance metrics and the trivial baseline."""
from __future__ import annotations
import csv, json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CANON = ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"
OUT = ROOT / "analysis/rq2_evidence_investigation/audit_metrics"
LEVELS = ("syntax", "runtime", "functional", "correct")
CONDS = {
    "base-e4b": "google/gemma-4-E4B-it",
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
    per = {n: {} for n in CONDS}; rows = {n: [] for n in CONDS}; ref = {}
    with CANON.open(encoding="utf-8") as h:
        for r in csv.DictReader(h):
            name = next((n for n, m in CONDS.items() if m == r["detector_model"]), None)
            if name is None:
                continue
            p = ls(r["predicted_labels"]); rows[name].append((r["candidate_key"], p))
            per[name].setdefault(r["candidate_key"], []).append(p)
            ref[r["candidate_key"]] = ls(r["expected_labels"])
    cand = {n: {c: majority(v) for c, v in per[n].items()} for n in CONDS}
    return cand, rows, ref


def alert(p): return any(x in p for x in ("syntax", "runtime", "functional"))


def block(pred, ref, keys):
    pairs = [(pred[c], ref[c]) for c in keys]
    n = len(pairs)
    exact = sum(1 for p, y in pairs if p == y)
    per = {}; f1s = []
    for lv in LEVELS:
        tp = sum(1 for p, y in pairs if lv in p and lv in y)
        fp = sum(1 for p, y in pairs if lv in p and lv not in y)
        fn = sum(1 for p, y in pairs if lv not in p and lv in y)
        tn = n - tp - fp - fn
        f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0
        f1s.append(f1)
        per[lv] = dict(tp=tp, fp=fp, fn=fn, tn=tn, support=tp + fn,
                       precision=(tp / (tp + fp)) if tp + fp else None,
                       recall=(tp / (tp + fn)) if tp + fn else None, f1=f1,
                       fpr=(fp / (fp + tn)) if fp + tn else None)
    a = dict(tp=0, fp=0, fn=0, tn=0)
    for p, y in pairs:
        yf, pf = alert(y), alert(p)
        a["tp" if (yf and pf) else "fp" if pf else "fn" if yf else "tn"] += 1
    return dict(n=n, exact_n=exact, exact=exact / n, macro_f1=sum(f1s) / 4, per=per, alert=a,
                alert_p=(a["tp"] / (a["tp"] + a["fp"])) if a["tp"] + a["fp"] else None,
                alert_r=(a["tp"] / (a["tp"] + a["fn"])) if a["tp"] + a["fn"] else None,
                alert_fpr=(a["fp"] / (a["fp"] + a["tn"])) if a["fp"] + a["tn"] else None,
                fa=a["fp"], miss=a["fn"])


def r(x): return "" if x is None else round(x, 6)


def main():
    cand, rows, ref = load(); keys = list(ref); OUT.mkdir(parents=True, exist_ok=True)
    summary = []
    for name in CONDS:
        b = block(cand[name], ref, keys)
        # row unit: unanimous replicas make row metrics identical by construction
        row_exact = sum(1 for _, p in enumerate(rows[name]) if p[1] == ref[p[0]]) / len(rows[name])
        unanimous = all(len(set(v)) == 1 for v in
                        {c: [p for k, p in rows[name] if k == c] for c in keys}.values())
        summary.append(dict(condition=name, n_candidates=b["n"], exact_n=b["exact_n"],
                            exact=round(b["exact"], 6), macro_f1=round(b["macro_f1"], 6),
                            alert_tp=b["alert"]["tp"], alert_fp=b["alert"]["fp"],
                            alert_fn=b["alert"]["fn"], alert_tn=b["alert"]["tn"],
                            alert_precision=r(b["alert_p"]), alert_recall=r(b["alert_r"]),
                            alert_fpr=r(b["alert_fpr"]), false_alarms=b["fa"], missed=b["miss"],
                            row_unit_exact=round(row_exact, 6),
                            row_minus_candidate=round(row_exact - b["exact"], 6),
                            replicas_unanimous=unanimous))
    with (OUT / "RQ2-metrics-recomputed.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)
    with (OUT / "RQ2-per-class-recomputed.csv").open("w", newline="", encoding="utf-8") as h:
        f = ["condition", "level", "support", "tp", "fp", "fn", "tn", "precision", "recall", "f1", "fpr"]
        w = csv.DictWriter(h, fieldnames=f); w.writeheader()
        for name in CONDS:
            b = block(cand[name], ref, keys)
            for lv in LEVELS:
                pc = b["per"][lv]
                w.writerow({"condition": name, "level": lv, "support": pc["support"], "tp": pc["tp"],
                            "fp": pc["fp"], "fn": pc["fn"], "tn": pc["tn"], "precision": r(pc["precision"]),
                            "recall": r(pc["recall"]), "f1": round(pc["f1"], 6), "fpr": r(pc["fpr"])})
    # always-{correct}
    n = len(ref); corr = sum(1 for y in ref.values() if y == ("correct",))
    base = []; f1s = []
    for lv in LEVELS:
        tp = corr if lv == "correct" else 0
        fp = n - corr if lv == "correct" else 0
        fn = 0 if lv == "correct" else sum(1 for y in ref.values() if lv in y)
        f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0
        f1s.append(f1)
        base.append(dict(rule="always-{correct}", level=lv, tp=tp, fp=fp, fn=fn, support=tp + fn, f1=round(f1, 6)))
    base.append(dict(rule="always-{correct}", level="MACRO", tp="", fp="", fn="", support=n, f1=round(sum(f1s) / 4, 6)))
    base.append(dict(rule="always-{correct}", level="EXACT", tp=corr, fp=n - corr, fn=0, support=n, f1=round(corr / n, 6)))
    with (OUT / "RQ2-baseline-arithmetic.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(base[0])); w.writeheader(); w.writerows(base)
    # stored comparison with 1e-4 tolerance (stored tables are rounded to 4 dp)
    stored = {}
    with (ROOT / "analysis/rq2_evidence_investigation/reliability/RQ2-conditions.csv").open(encoding="utf-8") as h:
        stored = {row["condition"]: row for row in csv.DictReader(h)}
    disc = []
    for s in summary:
        t = stored.get(s["condition"], {})
        for metric in ("exact", "macro_f1", "alert_precision", "alert_recall"):
            their = float(t[metric]) if t.get(metric) not in (None, "", "None") else None
            ours = s[metric] if metric != "alert_precision" else s["alert_precision"]
            ours = s[metric] if metric != "alert_recall" else s["alert_recall"]
            if their is not None:
                delta = ours - their
                disc.append(dict(condition=s["condition"], metric=metric, recomputed=round(ours, 6),
                                 stored=their, delta=round(delta, 6),
                                 classification="rounding (<=1e-4)" if abs(delta) <= 1e-4 else "substantive"))
    with (OUT / "RQ2-metrics-discrepancies.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(disc[0])); w.writeheader(); w.writerows(disc)
    print(json.dumps({"baseline_macro_f1": round(sum(f1s) / 4, 6), "n": n, "conditions": len(summary),
                      "substantive_discrepancies": sum(1 for d in disc if d["classification"] != "rounding (<=1e-4)"),
                      "row_candidate_gaps": {s["condition"]: s["row_minus_candidate"] for s in summary}}, indent=2))


if __name__ == "__main__":
    main()
