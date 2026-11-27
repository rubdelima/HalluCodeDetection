#!/usr/bin/env python3
"""RQ2 core: paired base-vs-fine-tuned decisions on the held-out cohort.

Reads only the frozen canonical table produced by the RQ1 investigation and
writes only under analysis/rq2_evidence_investigation/.
"""
from __future__ import annotations
import csv, json, math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CANON = ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"
OUT = ROOT / "analysis/rq2_evidence_investigation"
LEVELS = ("syntax", "runtime", "functional", "correct")
BASE = "google/gemma-4-E4B-it"
FTS = [
    "trained/gemma-4-e4b-best",
    "trained/gemma-4-e4b-weighted-macro-f1-best",
    "trained/gemma-4-e4b-balanced-macro-f1-best",
    "trained/gemma-4-e4b-balanced-accuracy-retrained",
]
SHORT = {
    BASE: "base-e4b",
    FTS[0]: "ft-best",
    FTS[1]: "ft-weighted-mf1",
    FTS[2]: "ft-balanced-mf1",
    FTS[3]: "ft-balanced-acc",
}
LABELS = [0.0] * 4


def label_set(text: str) -> tuple[str, ...]:
    return tuple(sorted(x for x in (text or "").split("|") if x))


def majority(values: list[tuple[str, ...]]) -> tuple[str, ...] | str:
    counts = Counter(values)
    top = counts.most_common()
    if len(top) > 1 and top[0][1] == top[1][1]:
        return "TIE"
    return top[0][0]


def load() -> tuple[dict[str, dict[str, tuple]], dict[str, tuple], dict[str, str]]:
    per: dict[str, dict[str, list]] = {m: {} for m in [BASE, *FTS]}
    reference: dict[str, tuple] = {}
    task_of: dict[str, str] = {}
    with CANON.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            model = row["detector_model"]
            if model not in per:
                continue
            cand = row["candidate_key"]
            per[model].setdefault(cand, []).append(label_set(row["predicted_labels"]))
            reference[cand] = label_set(row["expected_labels"])
            task_of[cand] = row["task_id"]
    majority_sets = {m: {c: majority(v) for c, v in per[m].items()} for m in per}
    return majority_sets, reference, task_of


def exact(pred: tuple, ref: tuple) -> bool:
    return pred == ref


def is_alert(pred: tuple) -> bool:
    return any(level in pred for level in ("syntax", "runtime", "functional"))


def is_failure(ref: tuple) -> bool:
    return is_alert(ref)


def metric_block(pred: dict, ref: dict) -> dict:
    cands = [c for c in ref if pred.get(c) not in (None, "TIE")]
    n = len(cands)
    exact_n = sum(1 for c in cands if exact(pred[c], ref[c]))
    per_class = {}
    f1s = []
    for level in LEVELS:
        tp = sum(1 for c in cands if level in pred[c] and level in ref[c])
        fp = sum(1 for c in cands if level in pred[c] and level not in ref[c])
        fn = sum(1 for c in cands if level not in pred[c] and level in ref[c])
        tn = n - tp - fp - fn
        f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0
        f1s.append(f1)
        per_class[level] = {
            "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": round(tp / (tp + fp), 4) if tp + fp else None,
            "recall": round(tp / (tp + fn), 4) if tp + fn else None,
            "f1": round(f1, 4),
            "fpr": round(fp / (fp + tn), 4) if fp + tn else None,
        }
    alert = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    for c in cands:
        yf, pf = is_failure(ref[c]), is_alert(pred[c])
        if yf and pf:
            alert["tp"] += 1
        elif pf:
            alert["fp"] += 1
        elif yf:
            alert["fn"] += 1
        else:
            alert["tn"] += 1
    return {
        "n": n,
        "ties": len(ref) - n,
        "exact_n": exact_n,
        "exact": round(exact_n / n, 4),
        "macro_f1": round(sum(f1s) / 4, 4),
        "per_class": per_class,
        "alert": alert,
        "alert_precision": round(alert["tp"] / (alert["tp"] + alert["fp"]), 4) if alert["tp"] + alert["fp"] else None,
        "alert_recall": round(alert["tp"] / (alert["tp"] + alert["fn"]), 4) if alert["tp"] + alert["fn"] else None,
        "false_alarm_on_correct": alert["fp"],
        "missed_failures": alert["fn"],
    }


def transitions(pred: dict, ref: dict, base: dict) -> dict:
    cands = [c for c in ref if pred.get(c) not in (None, "TIE") and base.get(c) not in (None, "TIE")]
    corrected = [c for c in cands if not exact(base[c], ref[c]) and exact(pred[c], ref[c])]
    regressed = [c for c in cands if exact(base[c], ref[c]) and not exact(pred[c], ref[c])]
    both_right = [c for c in cands if exact(base[c], ref[c]) and exact(pred[c], ref[c])]
    both_wrong = [c for c in cands if not exact(base[c], ref[c]) and not exact(pred[c], ref[c])]

    def kind(c: str) -> str:
        y, b, p = ref[c], base[c], pred[c]
        if is_failure(y) and not is_alert(b) and is_alert(p):
            return "newly_detects_failure"
        if not is_failure(y) and is_alert(b) and not is_alert(p):
            return "newly_clears_correct"
        if is_failure(y) and is_alert(b) and not is_alert(p):
            return "lost_detection"
        if is_failure(y) and is_alert(b) and is_alert(p) and b != p:
            return "retypes_failure"
        if not is_failure(y) and is_alert(b) and is_alert(p):
            return "changes_false_alarm_type"
        if is_failure(y) and not is_alert(b) and not is_alert(p):
            return "still_misses"
        return "other_label_change"

    return {
        "n": len(cands),
        "both_right": len(both_right),
        "both_wrong": len(both_wrong),
        "corrected": len(corrected),
        "regressed": len(regressed),
        "net": len(corrected) - len(regressed),
        "corrected_by_kind": dict(Counter(kind(c) for c in corrected)),
        "regressed_by_kind": dict(Counter(kind(c) for c in regressed)),
        "corrected_ids": corrected,
        "regressed_ids": regressed,
    }


def mcnemar_exact(b: int, c: int) -> float:
    """Exact two-sided McNemar p-value, computed in log space."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    logs = [math.log(math.comb(n, i)) - n * math.log(2) for i in range(k + 1)]
    top = max(logs)
    p = 2 * math.exp(top) * sum(math.exp(x - top) for x in logs)
    return min(1.0, p)


def main() -> None:
    major, ref, task_of = load()
    OUT.joinpath("reliability").mkdir(parents=True, exist_ok=True)
    blocks = {m: metric_block(major[m], ref) for m in [BASE, *FTS]}
    trans = {m: transitions(major[m], ref, major[BASE]) for m in FTS}
    rows = []
    for m in [BASE, *FTS]:
        b = blocks[m]
        t = trans.get(m)
        rows.append({
            "condition": SHORT[m], "model_id": m, "n_candidates": b["n"], "exact_n": b["exact_n"],
            "exact": b["exact"], "macro_f1": b["macro_f1"],
            "alert_precision": b["alert_precision"], "alert_recall": b["alert_recall"],
            "false_alarm_on_correct": b["false_alarm_on_correct"], "missed_failures": b["missed_failures"],
            "corrected": t["corrected"] if t else "", "regressed": t["regressed"] if t else "",
            "net": t["net"] if t else "",
            "mcnemar_p": f"{mcnemar_exact(t['regressed'], t['corrected']):.3e}" if t else "",
        })
    with (OUT / "reliability" / "RQ2-conditions.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with (OUT / "reliability" / "RQ2-per-class.csv").open("w", newline="", encoding="utf-8") as h:
        fields = ["condition", "level", "support", "tp", "fp", "fn", "tn", "precision", "recall", "f1", "fpr"]
        w = csv.DictWriter(h, fieldnames=fields); w.writeheader()
        for m in [BASE, *FTS]:
            for level in LEVELS:
                pc = blocks[m]["per_class"][level]
                w.writerow({"condition": SHORT[m], "level": level, "support": pc["tp"] + pc["fn"], **pc})
    with (OUT / "reliability" / "RQ2-transitions.json").open("w", encoding="utf-8") as h:
        json.dump({SHORT[m]: {k: v for k, v in t.items() if not k.endswith("_ids")} for m, t in trans.items()}, h, indent=2)
    with (OUT / "provenance" / "RQ2-candidate-ids.json").open("w", encoding="utf-8") as h:
        json.dump({"corrected": {SHORT[m]: t["corrected_ids"] for m, t in trans.items()},
                   "regressed": {SHORT[m]: t["regressed_ids"] for m, t in trans.items()}}, h, indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
