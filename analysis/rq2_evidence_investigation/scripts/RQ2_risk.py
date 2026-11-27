#!/usr/bin/env python3
"""RQ2 risk profile and task-clustered uncertainty for the fine-tuning contrast."""
from __future__ import annotations
import csv, json, random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CANON = ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"
OUT = ROOT / "analysis/rq2_evidence_investigation"
LEVELS = ("syntax", "runtime", "functional", "correct")
BASE = "google/gemma-4-E4B-it"
FTS = {
    "ft-best": "trained/gemma-4-e4b-best",
    "ft-weighted-mf1": "trained/gemma-4-e4b-weighted-macro-f1-best",
    "ft-balanced-mf1": "trained/gemma-4-e4b-balanced-macro-f1-best",
    "ft-balanced-acc": "trained/gemma-4-e4b-balanced-accuracy-retrained",
}
SHORT = {BASE: "base-e4b", **{v: k for k, v in FTS.items()}}


def ls(text: str) -> tuple[str, ...]:
    return tuple(sorted(x for x in (text or "").split("|") if x))


def majority(vals):
    top = Counter(vals).most_common()
    if len(top) > 1 and top[0][1] == top[1][1]:
        return "TIE"
    return top[0][0]


def load():
    per = defaultdict(lambda: defaultdict(list)); ref = {}; task = {}
    with CANON.open(encoding="utf-8") as h:
        for r in csv.DictReader(h):
            m = r["detector_model"]
            if m != BASE and m not in FTS.values():
                continue
            per[m][r["candidate_key"]].append(ls(r["predicted_labels"]))
            ref[r["candidate_key"]] = ls(r["expected_labels"])
            task[r["candidate_key"]] = r["task_id"]
    return {m: {c: majority(v) for c, v in d.items()} for m, d in per.items()}, ref, task


def alert(p): return any(x in p for x in ("syntax", "runtime", "functional"))


def exact(p, y): return p == y


def false_alarm_mix(pred, ref):
    mix = Counter(); n = 0
    for c, y in ref.items():
        if y == ("correct",) and alert(pred[c]):
            n += 1
            types = tuple(x for x in pred[c] if x != "correct")
            mix["|".join(types) if types else "contradiction_only"] += 1
    return n, dict(mix.most_common())


def missed_mix(pred, ref):
    mix = Counter(); n = 0
    for c, y in ref.items():
        if alert(y) and not alert(pred[c]):
            n += 1
            mix["|".join(y)] += 1
    return n, dict(mix.most_common())


def main():
    pred, ref, task = load()
    conds = [BASE, *FTS.values()]
    risk = []
    for m in conds:
        fa, famix = false_alarm_mix(pred[m], ref)
        mi, mimix = missed_mix(pred[m], ref)
        # predicted-type distribution over all candidates
        types = Counter("|".join(p) for p in pred[m].values())
        risk.append({"condition": SHORT[m], "false_alarms_correct": fa, "false_alarm_rate": round(fa / 900, 4),
                     "false_alarm_mix": json.dumps(famix), "missed_failures": mi,
                     "missed_rate": round(mi / 343, 4), "missed_mix": json.dumps(mimix),
                     "top_predicted_sets": json.dumps(types.most_common(5))})
    OUT.joinpath("risk").mkdir(parents=True, exist_ok=True)
    with (OUT / "risk" / "RQ2-alert-risk.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(risk[0])); w.writeheader(); w.writerows(risk)

    # task-clustered paired bootstrap for selected contrasts
    by_task = defaultdict(list)
    for c in ref: by_task[task[c]].append(c)
    tasks = sorted(by_task)
    rng = random.Random(20261124)

    def deltas(sample_tasks):
        cands = [c for t in sample_tasks for c in by_task[t]]
        out = {}
        for name, m in FTS.items():
            ex = sum(exact(pred[m][c], ref[c]) - exact(pred[BASE][c], ref[c]) for c in cands) / len(cands)
            # alert precision/recall on the sample
            def pr(p):
                tp = sum(1 for c in cands if alert(ref[c]) and alert(p[c]))
                fp = sum(1 for c in cands if not alert(ref[c]) and alert(p[c]))
                fn = sum(1 for c in cands if alert(ref[c]) and not alert(p[c]))
                prec = tp / (tp + fp) if tp + fp else None
                rec = tp / (tp + fn) if tp + fn else None
                return prec, rec
            pb, rb = pr(pred[BASE]); pf, rf = pr(pred[m])
            miss = sum(1 for c in cands if alert(ref[c]) and not alert(pred[m][c])) / max(1, sum(1 for c in cands if alert(ref[c])))
            missb = sum(1 for c in cands if alert(ref[c]) and not alert(pred[BASE][c])) / max(1, sum(1 for c in cands if alert(ref[c])))
            out[name] = {"exact_delta": ex, "prec_delta": (pf - pb) if (pf is not None and pb is not None) else None,
                         "rec_delta": (rf - rb) if (rf is not None and rb is not None) else None,
                         "miss_delta": miss - missb}
        return out

    point = deltas(tasks)
    draws = defaultdict(lambda: defaultdict(list))
    for _ in range(2000):
        sample = [tasks[rng.randrange(len(tasks))] for _ in tasks]
        d = deltas(sample)
        for name, vals in d.items():
            for k, v in vals.items():
                if v is not None:
                    draws[name][k].append(v)
    ci = {}
    for name, vals in draws.items():
        ci[name] = {}
        for k, arr in vals.items():
            arr.sort(); n = len(arr)
            ci[name][k] = [round(arr[int(0.025 * n)], 4), round(arr[int(0.975 * n) - 1], 4)]
    with (OUT / "risk" / "RQ2-paired-uncertainty.json").open("w", encoding="utf-8") as h:
        json.dump({"method": "task-clustered paired bootstrap, 113 task clusters, 2000 draws, seed 20261124, percentile",
                   "point": point, "ci95": ci}, h, indent=2)
    print(json.dumps({"point": point, "ci95": ci}, indent=2))


if __name__ == "__main__":
    main()
