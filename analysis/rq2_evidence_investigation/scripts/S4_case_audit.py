#!/usr/bin/env python3
"""S4 - audit the six RQ2 cases, the generation contract and the NOT_NONE oracle artifact."""
from __future__ import annotations
import csv, hashlib, json, re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CANON = ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"
BASE_JSONL = ROOT / "data/results/evalplus/dataset_base.json"
OUT = ROOT / "analysis/rq2_evidence_investigation/audit_cases"
CONDS = {"base": "google/gemma-4-E4B-it", "best": "trained/gemma-4-e4b-best",
         "weighted": "trained/gemma-4-e4b-weighted-macro-f1-best",
         "bmf1": "trained/gemma-4-e4b-balanced-macro-f1-best",
         "bacc": "trained/gemma-4-e4b-balanced-accuracy-retrained"}
NOT_NONE_TASKS = ("check_str", "text_match_three", "text_starta_endb")


def ls(t): return tuple(sorted(x for x in (t or "").split("|") if x))


def majority(v):
    top = Counter(v).most_common()
    return None if len(top) > 1 and top[0][1] == top[1][1] else top[0][0]


def main():
    rows = [json.loads(l) for l in BASE_JSONL.open()]
    by_task = defaultdict(list)
    for r in rows:
        by_task[r["task_id"]].append(r)
    reg = list(csv.DictReader((ROOT / "analysis/rq2_evidence_investigation/cases/RQ2-case-registry.csv").open(encoding="utf-8")))
    per = defaultdict(lambda: defaultdict(list)); expected = {}
    with CANON.open(encoding="utf-8") as h:
        for r in csv.DictReader(h):
            name = next((n for n, m in CONDS.items() if m == r["detector_model"]), None)
            if name is None:
                continue
            per[r["candidate_key"]][name].append(ls(r["predicted_labels"]))
            expected[r["candidate_key"]] = ls(r["expected_labels"])
    OUT.mkdir(parents=True, exist_ok=True)
    audit = []
    for case in reg:
        cand = case["candidate_key"]; task = case["task_id"]
        gen = case["generator_model"]; sha = cand.split(":")[1]
        base_row = next((r for r in by_task.get(task, []) if hashlib.sha1(r["code"].encode()).hexdigest() == sha), None)
        code = base_row["code"] if base_row else ""
        fenced = "```" in code
        preds = {n: majority(per[cand][n]) for n in CONDS if per[cand].get(n)}
        unanimity = {n: len(set(per[cand][n])) == 1 for n in CONDS if per[cand].get(n)}
        audit.append(dict(case_id=case["case_id"], stratum=case["stratum"], task=task, candidate=cand,
                          generator=gen, reference="|".join(expected.get(cand, ())),
                          base_prediction="|".join(preds.get("base", ())),
                          fenced_raw=fenced,
                          code_sha_ok=base_row is not None,
                          replicas_unanimous=all(unanimity.values()),
                          evidence_lines=(base_row["levels"][0]["evidences"][:4] if base_row and base_row["levels"] else []),
                          exception_type=(base_row or {}).get("exception_type"),
                          failure_stage=(base_row or {}).get("failure_stage")))
    with (OUT / "RQ2-case-audit-registry.csv").open("w", newline="", encoding="utf-8") as h:
        fields = ["case_id", "stratum", "task", "candidate", "generator", "reference", "base_prediction",
                  "fenced_raw", "code_sha_ok", "replicas_unanimous", "exception_type", "failure_stage",
                  "evidence_lines"]
        w = csv.DictWriter(h, fieldnames=fields); w.writeheader()
        for a in audit:
            a2 = dict(a); a2["evidence_lines"] = " || ".join(a["evidence_lines"]); w.writerow(a2)
    # C01 alternative: non-fenced, reference correct, base predicts syntax, all four fine-tunes correct
    alt = []
    for c in expected:
        if c.startswith("HumanEval/") or True:
            pass
    rows_by_key = defaultdict(list)
    for r in rows:
        rows_by_key[(r["task_id"], hashlib.sha1(r["code"].encode()).hexdigest())].append(r)
    for cand in expected:
        if expected[cand] != ("correct",):
            continue
        preds = {n: majority(per[cand][n]) for n in CONDS if per[cand].get(n)}
        if preds.get("base") != ("syntax",):
            continue
        if any(preds.get(n) != ("correct",) for n in ("best", "weighted", "bmf1", "bacc") if n in preds):
            continue
        task = cand.split(":")[0]; sha = cand.split(":")[1]
        r = next((x for x in rows_by_key.get((task, sha), []) if not ("```" in x["code"])), None)
        if r is not None:
            alt.append(dict(candidate=cand, task=task, generator=cand.split(":", 2)[2], code_len=len(r["code"])))
    with (OUT / "RQ2-c01-alternatives.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=["candidate", "task", "generator", "code_len"]); w.writeheader(); w.writerows(alt)
    # NOT_NONE artifact scope
    scope = []
    for task, rs in by_task.items():
        for r in rs:
            evid = r["levels"][0]["evidences"] if r["levels"] else []
            if any(t in r["code"] for t in NOT_NONE_TASKS) or any(t in e for e in evid for t in NOT_NONE_TASKS):
                pass
    # count by entry point presence in code
    for ep in NOT_NONE_TASKS:
        task_rows = [r for r in rows if re.search(rf"def\s+{ep}\s*\(", r["code"])]
        functional = [r for r in task_rows if r["levels"] and r["levels"][0]["level_name"] == "functional"]
        empty_art = [r for r in functional for e in r["levels"][0]["evidences"] if "input=['']" in e]
        scope.append(dict(entry_point=ep, corpus_rows=len(task_rows), functional_rows=len(functional),
                          rows_with_empty_input_artifact=len({r["task_id"] + r["model"] for r in empty_art})))
    with (OUT / "RQ2-notnone-artifact-scope.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(scope[0])); w.writeheader(); w.writerows(scope)
    # C06 and C04 label verification
    checks = []
    for cand, label in ((reg[5]["candidate_key"], "C06"), (reg[3]["candidate_key"], "C04")):
        preds = {n: majority(per[cand][n]) for n in CONDS if per[cand].get(n)}
        checks.append(dict(case=label, candidate=cand, reference="|".join(expected[cand]),
                           **{f"pred_{n}": "|".join(p) if p else "EMPTY" for n, p in preds.items()}))
    with (OUT / "RQ2-case-label-checks.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(checks[0])); w.writeheader(); w.writerows(checks)
    print(json.dumps({"cases": len(audit), "fenced": sum(1 for a in audit if a["fenced_raw"]),
                      "unanimous": sum(1 for a in audit if a["replicas_unanimous"]),
                      "c01_nonfenced_alternatives": len(alt), "notnone_scope": scope,
                      "label_checks": checks}, indent=1))


if __name__ == "__main__":
    main()
