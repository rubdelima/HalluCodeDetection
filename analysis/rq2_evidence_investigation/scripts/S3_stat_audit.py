#!/usr/bin/env python3
"""S3 - paired tests, clustering diagnostics and task-clustered bootstrap recheck."""
from __future__ import annotations
import csv, json, math, random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CANON = ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"
OUT = ROOT / "analysis/rq2_evidence_investigation/audit_statistics"
BASE = "google/gemma-4-E4B-it"
VARS = {"ft-best": "trained/gemma-4-e4b-best",
        "ft-weighted-mf1": "trained/gemma-4-e4b-weighted-macro-f1-best",
        "ft-balanced-mf1": "trained/gemma-4-e4b-balanced-macro-f1-best",
        "ft-balanced-acc": "trained/gemma-4-e4b-balanced-accuracy-retrained"}
DRAWS, SEED = 10000, 20261124


def ls(t): return tuple(sorted(x for x in (t or "").split("|") if x))


def majority(v):
    top = Counter(v).most_common()
    return None if len(top) > 1 and top[0][1] == top[1][1] else top[0][0]


def alert(p): return any(x in p for x in ("syntax", "runtime", "functional"))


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


def mcnemar(b, c):
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    logs = [math.log(math.comb(n, i)) - n * math.log(2) for i in range(k + 1)]
    top = max(logs)
    return min(1.0, 2 * math.exp(top) * sum(math.exp(x - top) for x in logs))


def main():
    pred, ref, task = load(); OUT.mkdir(parents=True, exist_ok=True)
    keys = [c for c in ref if pred[BASE].get(c) is not None]
    by_task = defaultdict(list)
    for c in keys: by_task[task[c]].append(c)
    tasks = sorted(by_task)
    # per-task compact vectors: for each condition, list of (exact, yfail, palert)
    vec = {m: {t: [(pred[m][c] == ref[c], alert(ref[c]), alert(pred[m][c])) for c in cs] for t, cs in by_task.items()}
           for m in [BASE, *VARS.values()]}
    def rates(m, sample):
        ex = tp = fp = fn = 0; n = 0
        for t in sample:
            for e, y, p in vec[m][t]:
                n += 1; ex += e
                if y and p: tp += 1
                elif p: fp += 1
                elif y: fn += 1
        return ex / n, tp / (tp + fp) if tp + fp else None, tp / (tp + fn) if tp + fn else None, fn / (tp + fn) if tp + fn else None
    point, draws = {}, defaultdict(lambda: defaultdict(list))
    base_rates = rates(BASE, tasks)
    for name, m in VARS.items():
        r = rates(m, tasks)
        point[name] = {"exact_delta": r[0] - base_rates[0],
                       "precision_delta": (r[1] - base_rates[1]) if None not in (r[1], base_rates[1]) else None,
                       "recall_delta": (r[2] - base_rates[2]) if None not in (r[2], base_rates[2]) else None,
                       "missed_rate_delta": (r[3] - base_rates[3]) if None not in (r[3], base_rates[3]) else None}
    rng = random.Random(SEED)
    for _ in range(DRAWS):
        sample = [tasks[rng.randrange(len(tasks))] for _ in tasks]
        b = rates(BASE, sample)
        for name, m in VARS.items():
            r = rates(m, sample)
            draws[name]["exact_delta"].append(r[0] - b[0])
            if r[1] is not None and b[1] is not None: draws[name]["precision_delta"].append(r[1] - b[1])
            if r[2] is not None and b[2] is not None: draws[name]["recall_delta"].append(r[2] - b[2])
            if r[3] is not None and b[3] is not None: draws[name]["missed_rate_delta"].append(r[3] - b[3])
    ci = {}
    for name, d in draws.items():
        ci[name] = {}
        for k, arr in d.items():
            arr.sort(); n = len(arr)
            ci[name][k] = [round(arr[int(0.025 * n)], 4), round(arr[int(0.975 * n) - 1], 4)]
    # McNemar on exact transitions
    mc = {}
    for name, m in VARS.items():
        cor = sum(1 for c in keys if pred[BASE][c] != ref[c] and pred[m][c] == ref[c])
        reg = sum(1 for c in keys if pred[BASE][c] == ref[c] and pred[m][c] != ref[c])
        mc[name] = {"corrected": cor, "regressed": reg, "p_two_sided": mcnemar(reg, cor)}
    # clustering diagnostics
    sizes = [len(by_task[t]) for t in tasks]
    # one-way ICC for base exact correctness across tasks
    groups = [[1 if pred[BASE][c] == ref[c] else 0 for c in by_task[t]] for t in tasks]
    grand = sum(sum(g) for g in groups) / sum(len(g) for g in groups)
    k = len(groups); n_i = [len(g) for g in groups]; N = sum(n_i)
    msb = sum(n_i[i] * (sum(groups[i]) / n_i[i] - grand) ** 2 for i in range(k)) / (k - 1)
    ssw = sum(sum((x - sum(groups[i]) / n_i[i]) ** 2 for x in groups[i]) for i in range(k))
    msw = ssw / (N - k)
    icc = (msb - msw) / (msb + (sum(n_i) - sum(n * n for n in n_i) / sum(n_i)) * msw / (k - 1))
    deff = 1 + (sum(n * n for n in n_i) / sum(n_i) - 1) * icc
    rows = []
    for name in VARS:
        rows.append(dict(variant=name, **{k: round(v, 6) if v is not None else "" for k, v in point[name].items()},
                         exact_ci_low=ci[name]["exact_delta"][0], exact_ci_high=ci[name]["exact_delta"][1],
                         precision_ci_low=ci[name]["precision_delta"][0], precision_ci_high=ci[name]["precision_delta"][1],
                         recall_ci_low=ci[name]["recall_delta"][0], recall_ci_high=ci[name]["recall_delta"][1],
                         missed_ci_low=ci[name]["missed_rate_delta"][0], missed_ci_high=ci[name]["missed_rate_delta"][1],
                         mcnemar_p=f"{mc[name]['p_two_sided']:.3e}", corrected=mc[name]["corrected"], regressed=mc[name]["regressed"]))
    with (OUT / "RQ2-bootstrap-recheck.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with (OUT / "RQ2-clustering-diagnostics.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.writer(h); w.writerow(["metric", "value"])
        for k2, v in (("tasks", len(tasks)), ("candidates", N), ("candidates_per_task_min", min(sizes)),
                      ("candidates_per_task_max", max(sizes)), ("candidates_per_task_mean", round(N / len(tasks), 4)),
                      ("icc_base_exact_correctness", round(icc, 6)), ("design_effect", round(deff, 6)),
                      ("effective_n_at_equal_clusters", round(N / deff, 2))):
            w.writerow([k2, v])
    with (OUT / "RQ2-mcnemar.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=["variant", "corrected", "regressed", "p_two_sided", "status"])
        w.writeheader()
        for name, v in mc.items():
            w.writerow({"variant": name, **v, "status": "descriptive only; pairs clustered in 113 tasks"})
    print(json.dumps({"draws": DRAWS, "seed": SEED, "clusters": len(tasks), "icc": round(icc, 4),
                      "design_effect": round(deff, 3), "point": point, "ci": ci, "mcnemar": mc}, indent=1))


if __name__ == "__main__":
    main()
