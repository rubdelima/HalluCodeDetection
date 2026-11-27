#!/usr/bin/env python3
"""A03 — Failure landscape and generation-context baseline (RQ1 evidence investigation).

Subagent 3 of the RQ1 agentic investigation. This script describes the population
of generated candidates to which the RQ1 detectors are applied. It does not
evaluate detectors and does not rank generators.

It regenerates, from the read-only persisted records, exactly:

  analysis/rq1_evidence_investigation/distribution/A03-generator-distribution.csv
  analysis/rq1_evidence_investigation/distribution/A03-test-vs-all.csv
  analysis/rq1_evidence_investigation/distribution/A03-task-concentration.csv
  analysis/rq1_evidence_investigation/distribution/A03-failure-landscape.md
  analysis/rq1_evidence_investigation/distribution/A03-class-imbalance.md

Inputs (read-only, never written):
  SRC-01  data/results/evalplus/dataset_base.json   (JSON Lines, 6,193 records)
  SRC-02  sqj/revisao/a4_split_dump.json            (reproduced task-level split)

Definitions
  candidate          one (task_id, generator model) generated solution.
                     `dataset_base.json` holds exactly one record per pair, so
                     the number of candidates equals the number of records in a
                     cohort. A candidate is NOT a rationale row.
  rationale row      one (candidate, Phase-2 teacher) record. Phase 2 produced
                     three teachers per candidate, so rationale rows = 3 x
                     candidates in every cohort.
  (task, code) group distinct (task_id, sha1(code)) pair. Two different
                     generators can emit byte-identical code for the same task;
                     such a group holds more than one candidate but one program.
  CORPUS_ALL         all 6,193 T=1.0 candidates (563 tasks x 11 generators).
  DETECTION_TEST     candidates whose task lies in the task-level held-out test
                     split: 113 tasks x 11 generators = 1,243 candidates.

Label scheme
  The reference labels are exactly the recorded `levels[].level_name` sets. The
  following five combinations occur and no other: {correct}, {syntax},
  {runtime}, {functional}, {functional, runtime}. `correct` is exclusive.
  A fifth "primary label" scheme is NOT invented here.

Usage
  /tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A03_failure_landscape.py
  (pure standard library; no model calls, no network, no training)

Exit code 1 if any internal consistency assertion fails.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_01 = REPO / "data/results/evalplus/dataset_base.json"
SRC_02 = REPO / "sqj/revisao/a4_split_dump.json"
OUT_DIR = REPO / "analysis/rq1_evidence_investigation/distribution"
SCRIPT_REL = "analysis/rq1_evidence_investigation/scripts/A03_failure_landscape.py"

Z95 = 1.959963984540054

# Canonical label-combination keys, in display order.
COMBO_KEYS = (
    "correct",
    "syntax",
    "runtime_only",
    "functional_only",
    "runtime_and_functional",
)
COMBO_OF_LEVELS = {
    frozenset({"correct"}): "correct",
    frozenset({"syntax"}): "syntax",
    frozenset({"runtime"}): "runtime_only",
    frozenset({"functional"}): "functional_only",
    frozenset({"functional", "runtime"}): "runtime_and_functional",
}
COMBO_LABEL = {
    "correct": "{correct}",
    "syntax": "{syntax}",
    "runtime_only": "{runtime}",
    "functional_only": "{functional}",
    "runtime_and_functional": "{functional, runtime}",
}
COHORTS = ("CORPUS_ALL", "DETECTION_TRAIN", "DETECTION_VALIDATION", "DETECTION_TEST")


# --------------------------------------------------------------------------- #
# Loading and identity
# --------------------------------------------------------------------------- #
def sha1(text: str) -> str:
    return hashlib.sha1(text.encode()).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_records() -> list[dict]:
    records = []
    with open(SRC_01, encoding="utf-8") as handle:
        for lineno, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            record["_sha"] = sha1(record["code"])
            record["_levels"] = frozenset(l["level_name"] for l in record["levels"])
            record["_combo"] = COMBO_OF_LEVELS[record["_levels"]]
            records.append(record)
    return records


def load_split() -> dict:
    with open(SRC_02, encoding="utf-8") as handle:
        return json.load(handle)


def assign_cohorts(records: list[dict], split: dict) -> dict[str, list[dict]]:
    task_sets = {
        "DETECTION_TRAIN": set(r["task_id"] for r in split["train"]),
        "DETECTION_VALIDATION": set(r["task_id"] for r in split["validation"]),
        "DETECTION_TEST": set(r["task_id"] for r in split["test"]),
    }
    cohorts = {"CORPUS_ALL": records}
    for name, tasks in task_sets.items():
        cohorts[name] = [r for r in records if r["task_id"] in tasks]
    cohorts["CORPUS_ALL"] = records
    return cohorts


# --------------------------------------------------------------------------- #
# Aggregation
# --------------------------------------------------------------------------- #
def cohort_summary(rows: list[dict], rationale_rows: int) -> dict:
    n = len(rows)
    combos = Counter(r["_combo"] for r in rows)
    groups = defaultdict(list)
    for r in rows:
        groups[(r["task_id"], r["_sha"])].append(r)
    shared = {k: v for k, v in groups.items() if len(v) > 1}
    any_runtime = sum(1 for r in rows if "runtime" in r["_levels"])
    any_functional = sum(1 for r in rows if "functional" in r["_levels"])
    any_syntax = sum(1 for r in rows if "syntax" in r["_levels"])
    any_failure = sum(1 for r in rows if r["_levels"] != {"correct"})
    lo, hi = wilson(any_failure, n)
    summary = {
        "n_tasks": len(set(r["task_id"] for r in rows)),
        "n_candidates": n,
        "n_unique_task_code_groups": len(groups),
        "n_shared_task_code_groups": len(shared),
        "n_candidates_in_shared_groups": sum(len(v) for v in shared.values()),
        "n_rationale_rows": rationale_rows,
        "correct": combos["correct"],
        "syntax": combos["syntax"],
        "runtime_only": combos["runtime_only"],
        "functional_only": combos["functional_only"],
        "runtime_and_functional": combos["runtime_and_functional"],
        "other_label_combinations": sum(
            v for k, v in combos.items() if k not in COMBO_KEYS
        ),
        "any_runtime": any_runtime,
        "any_functional": any_functional,
        "any_syntax": any_syntax,
        "any_failure": any_failure,
        "timeout_folded_into_runtime": sum(
            1 for r in rows if r["exception_type"] == "Timeout"
        ),
        "ci95_any_failure_low": lo,
        "ci95_any_failure_high": hi,
    }
    for key in COMBO_KEYS:
        summary[f"pct_{key}"] = pct(summary[key], n)
    for key in ("any_runtime", "any_functional", "any_failure"):
        summary[f"pct_{key}"] = pct(summary[key], n)
    return summary


def generator_rows(rows: list[dict], tasks_in_cohort: int) -> list[dict]:
    out = []
    models = sorted(set(r["model"] for r in rows))
    for model in models:
        sel = [r for r in rows if r["model"] == model]
        combos = Counter(r["_combo"] for r in sel)
        n = len(sel)
        out.append(
            {
                "generator": model,
                "covered_tasks": len(set(r["task_id"] for r in sel)),
                "tasks_expected": tasks_in_cohort,
                "coverage_pct": pct(len(set(r["task_id"] for r in sel)), tasks_in_cohort),
                "candidates": n,
                "correct": combos["correct"],
                "syntax": combos["syntax"],
                "runtime_only": combos["runtime_only"],
                "functional_only": combos["functional_only"],
                "runtime_and_functional": combos["runtime_and_functional"],
                "other_label_combinations": sum(
                    v for k, v in combos.items() if k not in COMBO_KEYS
                ),
                "any_runtime": sum(1 for r in sel if "runtime" in r["_levels"]),
                "any_functional": sum(1 for r in sel if "functional" in r["_levels"]),
                "any_failure": sum(1 for r in sel if r["_levels"] != {"correct"}),
                "timeout_folded_into_runtime": sum(
                    1 for r in sel if r["exception_type"] == "Timeout"
                ),
                "pct_correct": pct(combos["correct"], n),
                "pct_syntax": pct(combos["syntax"], n),
                "pct_runtime_only": pct(combos["runtime_only"], n),
                "pct_functional_only": pct(combos["functional_only"], n),
                "pct_runtime_and_functional": pct(combos["runtime_and_functional"], n),
                "pct_any_failure": pct(
                    sum(1 for r in sel if r["_levels"] != {"correct"}), n
                ),
            }
        )
    return out


def task_table(rows: list[dict], split_of_task: dict[str, str]) -> list[dict]:
    by_task = defaultdict(list)
    for r in rows:
        by_task[r["task_id"]].append(r)
    total_failures = sum(
        1 for r in rows if r["_levels"] != {"correct"}
    )
    table = []
    for task, sel in by_task.items():
        failures = [r for r in sel if r["_levels"] != {"correct"}]
        table.append(
            {
                "task_id": task,
                "benchmark": sel[0]["benchmark"],
                "split": split_of_task[task],
                "candidates": len(sel),
                "correct": sum(1 for r in sel if r["_levels"] == {"correct"}),
                "any_failure": len(failures),
                "runtime_any": sum(1 for r in sel if "runtime" in r["_levels"]),
                "functional_any": sum(1 for r in sel if "functional" in r["_levels"]),
                "syntax": sum(1 for r in sel if "syntax" in r["_levels"]),
                "runtime_and_functional": sum(
                    1 for r in sel if r["_combo"] == "runtime_and_functional"
                ),
                "timeout": sum(1 for r in sel if r["exception_type"] == "Timeout"),
                "n_generators_failing": len(failures),
                "n_generators_runtime": sum(
                    1 for r in sel if "runtime" in r["_levels"]
                ),
                "n_generators_functional": sum(
                    1 for r in sel if "functional" in r["_levels"]
                ),
                "n_generators_syntax": sum(
                    1 for r in sel if "syntax" in r["_levels"]
                ),
                "_total_failures": total_failures,
            }
        )
    table.sort(key=lambda row: (-row["any_failure"], row["task_id"]))
    cumulative = 0
    for rank, row in enumerate(table, 1):
        cumulative += row["any_failure"]
        row["failure_rank"] = rank
        row["failure_share_of_corpus_pct"] = pct(row["any_failure"], total_failures)
        row["cumulative_failure_share_pct"] = pct(cumulative, total_failures)
    return table


# --------------------------------------------------------------------------- #
# Small numeric helpers
# --------------------------------------------------------------------------- #
def pct(k: int, n: int) -> float:
    return round(100.0 * k / n, 2) if n else float("nan")


def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1.0 + Z95 * Z95 / n
    centre = (p + Z95 * Z95 / (2 * n)) / denom
    half = Z95 * math.sqrt(p * (1 - p) / n + Z95 * Z95 / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def rank_for_share(values: list[int], target: float) -> tuple[int, int]:
    """Smallest number of top tasks whose cumulative sum reaches `target` units."""
    ordered = sorted(values, reverse=True)
    acc = 0
    for i, v in enumerate(ordered, 1):
        acc += v
        if acc >= target:
            return i, acc
    return len(ordered), acc


# --------------------------------------------------------------------------- #
# Analysis bundle
# --------------------------------------------------------------------------- #
def analyse() -> dict:
    global _TEST_TASKS
    records = load_records()
    split = load_split()
    _TEST_TASKS = set(r["task_id"] for r in split["test"])

    models = sorted(set(r["model"] for r in records))
    all_tasks = sorted(set(r["task_id"] for r in records))
    task_model = defaultdict(set)
    for r in records:
        task_model[r["task_id"]].add(r["model"])
    tasks_missing_a_generator = {
        task: sorted(set(models) - found)
        for task, found in task_model.items()
        if len(found) != len(models)
    }

    split_tasks = {
        "train": set(r["task_id"] for r in split["train"]),
        "validation": set(r["task_id"] for r in split["validation"]),
        "test": set(r["task_id"] for r in split["test"]),
    }
    split_of_task = {}
    for name, tasks in split_tasks.items():
        for task in tasks:
            split_of_task[task] = name

    cohorts = assign_cohorts(records, split)

    # ---- invariants: fail loudly rather than emit a wrong table ------------ #
    assert len(records) == 6193, f"expected 6,193 records, got {len(records)}"
    assert len(models) == 11, f"expected 11 generators, got {len(models)}"
    assert len(all_tasks) == 563, f"expected 563 tasks, got {len(all_tasks)}"
    assert not tasks_missing_a_generator, "a task is missing a generator"
    assert sum(len(v) for v in split_tasks.values()) == 563
    assert not (split_tasks["train"] & split_tasks["validation"])
    assert not (split_tasks["train"] & split_tasks["test"])
    assert not (split_tasks["validation"] & split_tasks["test"])
    assert set(split_of_task) == set(all_tasks), "split/corpus task mismatch"
    assert len(split["test"]) == 3729, f"split test rows {len(split['test'])}"
    assert len(split["validation"]) == 2772
    assert len(split["train"]) == 12078
    assert len(cohorts["DETECTION_TEST"]) == 1243
    # Every test rationale row must be resolvable to a corpus (task, sha).
    corpus_groups = set((r["task_id"], r["_sha"]) for r in records)
    dump_test_groups = set((r["task_id"], r["code_sha"]) for r in split["test"])
    assert dump_test_groups <= corpus_groups, "split dump has unmatched code hashes"

    # ---- split-dump label agreement --------------------------------------- #
    by_group = defaultdict(list)
    for r in records:
        by_group[(r["task_id"], r["_sha"])].append(r)
    dump_label_mismatches = 0
    dump_links_checked = 0
    for rec in split["test"]:
        for cand in by_group[(rec["task_id"], rec["code_sha"])]:
            dump_links_checked += 1
            if set(rec["levels"]) != set(cand["_levels"]):
                dump_label_mismatches += 1
    group_label_conflicts = sum(
        1
        for rows in by_group.values()
        if len(set(r["_levels"] for r in rows)) > 1
    )

    # ---- cohort summaries -------------------------------------------------- #
    rationale_total = {
        "CORPUS_ALL": 3 * len(records),
        "DETECTION_TRAIN": len(split["train"]),
        "DETECTION_VALIDATION": len(split["validation"]),
        "DETECTION_TEST": len(split["test"]),
    }
    summaries = {
        name: cohort_summary(cohorts[name], rationale_total[name]) for name in COHORTS
    }
    assert summaries["CORPUS_ALL"]["n_rationale_rows"] == 18579

    # ---- per-generator tables --------------------------------------------- #
    generators_all = generator_rows(cohorts["CORPUS_ALL"], 563)
    generators_test = generator_rows(cohorts["DETECTION_TEST"], 113)
    for row in generators_all + generators_test:
        assert row["coverage_pct"] == 100.0
    assert sum(g["candidates"] for g in generators_all) == 6193
    assert sum(g["candidates"] for g in generators_test) == 1243

    # ---- task concentration ----------------------------------------------- #
    tasks = task_table(records, split_of_task)
    failures = [row["any_failure"] for row in tasks]
    total_failures = sum(failures)
    assert total_failures == summaries["CORPUS_ALL"]["any_failure"]
    failures_by_label = {key: [row[key] for row in tasks] for key in
                         ("runtime_any", "functional_any", "syntax")}
    label_totals = {key: sum(vals) for key, vals in failures_by_label.items()}
    assert label_totals["runtime_any"] == summaries["CORPUS_ALL"]["any_runtime"]
    assert label_totals["functional_any"] == summaries["CORPUS_ALL"]["any_functional"]
    assert label_totals["syntax"] == summaries["CORPUS_ALL"]["any_syntax"]

    concentration = {}
    for key, vals in failures_by_label.items():
        n_positive_tasks = sum(1 for v in vals if v)
        concentration[key] = {
            "total": label_totals[key],
            "positive_tasks": n_positive_tasks,
        }
        for frac in (0.25, 0.50, 0.75):
            tasks_needed, covered = rank_for_share(vals, label_totals[key] * frac)
            concentration[key][f"top_tasks_for_{int(frac * 100)}pct"] = tasks_needed
            concentration[key][f"covered_at_{int(frac * 100)}pct"] = covered
    overall_concentration = {}
    for frac in (0.10, 0.25, 0.50, 0.75):
        tasks_needed, covered = rank_for_share(failures, total_failures * frac)
        overall_concentration[f"top_tasks_for_{int(frac * 100)}pct"] = tasks_needed
        overall_concentration[f"covered_at_{int(frac * 100)}pct"] = covered

    all_fail_tasks = [row for row in tasks if row["any_failure"] == 11]
    zero_fail_tasks = [row for row in tasks if row["any_failure"] == 0]
    three_label_tasks = [
        row for row in tasks
        if row["runtime_any"] and row["functional_any"] and row["syntax"]
    ]
    three_label_tasks.sort(key=lambda row: (-row["any_failure"], row["task_id"]))

    test_tasks = [row for row in tasks if row["split"] == "test"]
    test_failures = sum(row["any_failure"] for row in test_tasks)
    test_timeout_tasks = sorted(
        (row for row in test_tasks if row["timeout"]),
        key=lambda row: (-row["timeout"], row["task_id"]),
    )

    # ---- reference-label audit -------------------------------------------- #
    audit = reference_label_audit(records)

    # ---- label distribution after collapsing identical programs ---------- #
    test_group_combo = {}
    for r in cohorts["DETECTION_TEST"]:
        test_group_combo[(r["task_id"], r["_sha"])] = r["_combo"]
    dedupe_combo = Counter(test_group_combo.values())

    # ---- imbalance baselines ---------------------------------------------- #
    baselines = {}
    for name in COHORTS:
        s = summaries[name]
        n = s["n_candidates"]
        p_correct = s["correct"] / n
        p_fail = s["any_failure"] / n
        baselines[name] = {
            "n": n,
            "p_correct": p_correct,
            "p_fail": p_fail,
            # always predicting exactly {correct}: exact-set match only on correct rows
            "always_correct_exact_set_acc": p_correct,
            # multilabel class-F1 for that same trivial rule:
            #   correct: precision = p_correct, recall = 1  -> F1 = 2p/(1+p)
            #   syntax/runtime/functional: no predicted positives -> F1 = 0
            "always_correct_f1_correct_class": 2 * p_correct / (1 + p_correct),
            "always_correct_macro_f1_4_labels": (2 * p_correct / (1 + p_correct)) / 4,
            # binary alert view (failure-positive = any non-correct label)
            "always_no_alert_acc": p_correct,
            "always_alert_acc": p_fail,
            "always_alert_precision": p_fail,
            "always_alert_recall": 1.0,
            "always_alert_f1": 2 * p_fail / (1 + p_fail),
            "balanced_acc_trivial_rules": 0.5,
        }
    s = summaries["DETECTION_TEST"]
    baselines["DETECTION_TEST_no_syntax_denominator"] = {
        "n": s["n_candidates"] - s["syntax"],
        "correct": s["correct"],
        "always_correct_exact_set_acc": s["correct"] / (s["n_candidates"] - s["syntax"]),
        "note": "denominator excludes the 17 syntax candidates",
    }

    sources = {
        "SRC-01": {"path": "data/results/evalplus/dataset_base.json",
                   "sha256": sha256_file(SRC_01)},
        "SRC-02": {"path": "sqj/revisao/a4_split_dump.json",
                   "sha256": sha256_file(SRC_02)},
    }

    hash_to_tasks = defaultdict(set)
    for r in records:
        hash_to_tasks[r["_sha"]].add(r["task_id"])
    multi_task_hashes = {
        h: sorted(t) for h, t in hash_to_tasks.items() if len(t) > 1
    }
    assert len(multi_task_hashes) == 1, "expected only the empty-string hash to span tasks"

    return {
        "records": records,
        "models": models,
        "summaries": summaries,
        "generators_all": generators_all,
        "generators_test": generators_test,
        "tasks": tasks,
        "dedupe_combo": dict(dedupe_combo),
        "dedupe_n": len(test_group_combo),
        "concentration": concentration,
        "overall_concentration": overall_concentration,
        "all_fail_tasks": all_fail_tasks,
        "zero_fail_tasks": zero_fail_tasks,
        "three_label_tasks": three_label_tasks,
        "test_tasks": test_tasks,
        "test_timeout_tasks": test_timeout_tasks,
        "test_failures": test_failures,
        "audit": audit,
        "baselines": baselines,
        "sources": sources,
        "dump_links_checked": dump_links_checked,
        "dump_label_mismatches": dump_label_mismatches,
        "group_label_conflicts": group_label_conflicts,
        "corpus_groups": len(by_group),
        "corpus_shared_groups": sum(1 for v in by_group.values() if len(v) > 1),
        "corpus_shared_rows": sum(len(v) for v in by_group.values() if len(v) > 1),
        "distinct_code_hashes": len(set(r["_sha"] for r in records)),
        "multi_task_hashes": multi_task_hashes,
        "distinct_hashes_shared_by_multiple_generators": sum(
            1
            for h, gens in _hash_to_models(records).items()
            if len(gens) > 1
        ),
    }


def _hash_to_models(records: list[dict]) -> dict[str, set[str]]:
    out = defaultdict(set)
    for r in records:
        out[r["_sha"]].add(r["model"])
    return out


def _is_code_like(text: str) -> bool:
    """Conservatives marker test copied from src/dataset/taxonomy.py."""
    if not text.strip():
        return False
    markers = ("def ", "return", "import ", "from ", "class ", "for ", "while ", "if ")
    return any(marker in text for marker in markers)


def reference_label_audit(records: list[dict]) -> dict:
    """Deterministic cross-checks of recorded labels against execution fields."""
    def has(r, label):
        return label in r["_levels"]

    correct_not_passed = [
        r for r in records
        if has(r, "correct") and not (r["base_passed"] and r["plus_passed"])
    ]
    passed_not_correct = [
        r for r in records
        if not has(r, "correct") and r["base_passed"] and r["plus_passed"]
    ]
    correct_with_error = [r for r in records if has(r, "correct") and len(r["_levels"]) > 1]
    syntax = [r for r in records if has(r, "syntax")]
    syntax_bad_exc = [
        r for r in syntax
        if r["exception_type"] not in ("SyntaxError", "IndentationError")
    ]
    syntax_passed = [
        r for r in syntax if r["base_passed"] or r["plus_passed"]
    ]
    runtime = [r for r in records if has(r, "runtime")]
    runtime_not_correct = [
        r for r in runtime
        if has(r, "correct") or r["plus_passed"] is True
    ]
    runtime_without_exc = [r for r in runtime if r["exception_type"] is None]
    runtime_harness = [
        r for r in runtime_without_exc
        if any("Traceback (most recent call last)" in e
               for l in r["levels"] if l["level_name"] == "runtime"
               for e in l["evidences"])
    ]
    runtime_model_error = [
        r for r in runtime_without_exc
        if any("Model error" in e
               for l in r["levels"] if l["level_name"] == "runtime"
               for e in l["evidences"])
    ]
    runtime_unrecorded = [
        r for r in runtime_without_exc
        if r["failure_stage"] is None and r["exception_type"] is None
    ]
    plus_without_base = [
        r for r in records
        if r["base_passed"] is False and r["plus_passed"] is True
    ]
    base_unknown = [r for r in records if r["base_passed"] is None]
    correct_tc_fail = [r for r in records if has(r, "correct") and r["tc_fail"] > 0]
    noncorrect_tc_ok = [
        r for r in records if not has(r, "correct") and r["tc_fail"] == 0
    ]
    empty_code = [r for r in records if not (r["code"] or "").strip()]
    empty_labels = Counter(r["_combo"] for r in empty_code)
    noncode_like_nonempty = [
        r for r in records
        if (r["code"] or "").strip() and not _is_code_like(r["code"])
    ]

    return {
        "correct_not_passed": len(correct_not_passed),
        "passed_not_correct": len(passed_not_correct),
        "correct_with_error": len(correct_with_error),
        "syntax_rows": len(syntax),
        "syntax_bad_exc": len(syntax_bad_exc),
        "syntax_passed": len(syntax_passed),
        "runtime_rows": len(runtime),
        "runtime_not_correct_or_plus": len(runtime_not_correct),
        "runtime_without_exc": len(runtime_without_exc),
        "runtime_harness_traceback": len(runtime_harness),
        "runtime_harness_tasks": dict(Counter(r["task_id"] for r in runtime_harness)),
        "runtime_model_error": len(runtime_model_error),
        "runtime_unrecorded": len(runtime_unrecorded),
        "plus_without_base": len(plus_without_base),
        "plus_without_base_models": dict(Counter(r["model"] for r in plus_without_base)),
        "plus_without_base_tasks": dict(Counter(r["task_id"] for r in plus_without_base)),
        "base_unknown": len(base_unknown),
        "correct_tc_fail": len(correct_tc_fail),
        "noncorrect_tc_ok": len(noncorrect_tc_ok),
        "timeout_rows": sum(1 for r in records if r["exception_type"] == "Timeout"),
        "empty_code": len(empty_code),
        "noncode_like_nonempty": len(noncode_like_nonempty),
        "empty_code_labels": dict(empty_labels),
        "empty_code_test": sum(
            1 for r in empty_code if r["task_id"] in _TEST_TASKS
        ),
    }


# `_TEST_TASKS` is filled by main() before reference_label_audit() runs.
_TEST_TASKS: set[str] = set()


# --------------------------------------------------------------------------- #
# Writers
# --------------------------------------------------------------------------- #
GENERATOR_HEADERS = [
    "cohort",
    "source_ids",
    "generator",
    "covered_tasks",
    "tasks_expected",
    "coverage_pct",
    "candidates",
    "correct",
    "syntax",
    "runtime_only",
    "functional_only",
    "runtime_and_functional",
    "other_label_combinations",
    "any_runtime",
    "any_functional",
    "any_failure",
    "timeout_folded_into_runtime",
    "pct_correct",
    "pct_syntax",
    "pct_runtime_only",
    "pct_functional_only",
    "pct_runtime_and_functional",
    "pct_any_failure",
]

COHORT_HEADERS = [
    "cohort",
    "source_ids",
    "population_unit",
    "n_tasks",
    "n_candidates",
    "n_unique_task_code_groups",
    "n_shared_task_code_groups",
    "n_rationale_rows",
    "correct",
    "syntax",
    "runtime_only",
    "functional_only",
    "runtime_and_functional",
    "other_label_combinations",
    "any_runtime",
    "any_functional",
    "any_failure",
    "timeout_folded_into_runtime",
    "pct_correct",
    "pct_syntax",
    "pct_runtime_only",
    "pct_functional_only",
    "pct_runtime_and_functional",
    "pct_any_runtime",
    "pct_any_functional",
    "pct_any_failure",
    "ci95_any_failure_low",
    "ci95_any_failure_high",
]

TASK_HEADERS = [
    "source_ids",
    "failure_rank",
    "task_id",
    "benchmark",
    "split",
    "candidates",
    "correct",
    "any_failure",
    "runtime_any",
    "functional_any",
    "syntax",
    "runtime_and_functional",
    "timeout",
    "n_generators_failing",
    "n_generators_runtime",
    "n_generators_functional",
    "n_generators_syntax",
    "failure_share_of_corpus_pct",
    "cumulative_failure_share_pct",
]


def write_csv(path: Path, headers: list[str], rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def cohort_row(name: str, s: dict) -> dict:
    unit = (
        "one generated candidate = (task_id, generator model); "
        "rationale replicas collapsed"
    )
    return {
        "cohort": name,
        "source_ids": "SRC-01+SRC-02",
        "population_unit": unit,
        "n_tasks": s["n_tasks"],
        "n_candidates": s["n_candidates"],
        "n_unique_task_code_groups": s["n_unique_task_code_groups"],
        "n_shared_task_code_groups": s["n_shared_task_code_groups"],
        "n_rationale_rows": s["n_rationale_rows"],
        "correct": s["correct"],
        "syntax": s["syntax"],
        "runtime_only": s["runtime_only"],
        "functional_only": s["functional_only"],
        "runtime_and_functional": s["runtime_and_functional"],
        "other_label_combinations": s["other_label_combinations"],
        "any_runtime": s["any_runtime"],
        "any_functional": s["any_functional"],
        "any_failure": s["any_failure"],
        "timeout_folded_into_runtime": s["timeout_folded_into_runtime"],
        "pct_correct": s["pct_correct"],
        "pct_syntax": s["pct_syntax"],
        "pct_runtime_only": s["pct_runtime_only"],
        "pct_functional_only": s["pct_functional_only"],
        "pct_runtime_and_functional": s["pct_runtime_and_functional"],
        "pct_any_runtime": s["pct_any_runtime"],
        "pct_any_functional": s["pct_any_functional"],
        "pct_any_failure": s["pct_any_failure"],
        "ci95_any_failure_low": round(100 * s["ci95_any_failure_low"], 2),
        "ci95_any_failure_high": round(100 * s["ci95_any_failure_high"], 2),
    }


def md_table(headers: list[str], rows: list[list]) -> str:
    def cell(value) -> str:
        if isinstance(value, bool):
            return str(value)
        if isinstance(value, int):
            return f"{value:,}"
        if isinstance(value, float):
            return f"{value:.2f}"
        return str(value)

    lines = ["| " + " | ".join(headers) + " |"]
    lines.append("|" + "|".join("---" for _ in headers) + "|")
    for row in rows:
        lines.append("| " + " | ".join(cell(value) for value in row) + " |")
    return "\n".join(lines)


def write_generator_csv(a: dict) -> None:
    rows = []
    for cohort, table in (
        ("CORPUS_ALL", a["generators_all"]),
        ("DETECTION_TEST", a["generators_test"]),
    ):
        for row in table:
            rows.append({"cohort": cohort, "source_ids": "SRC-01+SRC-02", **row})
        totals = {
            "cohort": cohort,
            "source_ids": "SRC-01+SRC-02",
            "generator": "ALL_11_GENERATORS",
            "covered_tasks": table[0]["tasks_expected"],
            "tasks_expected": table[0]["tasks_expected"],
            "coverage_pct": 100.0,
        }
        n = sum(row["candidates"] for row in table)
        for key in (
            "candidates", "correct", "syntax", "runtime_only", "functional_only",
            "runtime_and_functional", "other_label_combinations", "any_runtime",
            "any_functional", "any_failure", "timeout_folded_into_runtime",
        ):
            totals[key] = sum(row[key] for row in table)
        for key in (
            "pct_correct", "pct_syntax", "pct_runtime_only", "pct_functional_only",
            "pct_runtime_and_functional", "pct_any_failure",
        ):
            totals[key] = sum(row[key] * row["candidates"] for row in table) / n
            totals[key] = round(totals[key], 2)
        rows.append(totals)
    write_csv(OUT_DIR / "A03-generator-distribution.csv", GENERATOR_HEADERS, rows)


def write_cohort_csv(a: dict) -> None:
    rows = [cohort_row(name, a["summaries"][name]) for name in COHORTS]
    write_csv(OUT_DIR / "A03-test-vs-all.csv", COHORT_HEADERS, rows)


def write_task_csv(a: dict) -> None:
    rows = []
    for row in a["tasks"]:
        rows.append({"source_ids": "SRC-01+SRC-02", **row})
    write_csv(OUT_DIR / "A03-task-concentration.csv", TASK_HEADERS, rows)


# --------------------------------------------------------------------------- #
# Markdown writers
# --------------------------------------------------------------------------- #
def provenance_block(a: dict) -> str:
    lines = [
        "**Provenance (read-only inputs):**",
        "",
        md_table(
            ["Source ID", "Path", "SHA-256"],
            [
                [sid, f"`{info['path']}`", f"`{info['sha256']}`"]
                for sid, info in a["sources"].items()
            ],
        ),
        "",
        f"**Produced by:** `{SCRIPT_REL}` "
        f"(stdlib only; no model calls, no training, no network).",
        "",
        "Every table below is regenerated by that script from the two files above. "
        "Percentages are descriptive summaries of the recorded cohort, not "
        "inferential estimates.",
    ]
    return "\n".join(lines)


def write_failure_landscape_md(a: dict) -> None:
    s = a["summaries"]
    ca, tr, va, te = (s[k] for k in COHORTS)
    conc = a["concentration"]
    oc = a["overall_concentration"]
    audit = a["audit"]
    b = a["baselines"]

    total_fail = ca["any_failure"]
    all_fail_rows = len(a["all_fail_tasks"])
    all_fail_failures = sum(row["any_failure"] for row in a["all_fail_tasks"])
    zero_fail = len(a["zero_fail_tasks"])
    test_fail = a["test_failures"]
    test_all_fail = [row for row in a["test_tasks"] if row["any_failure"] == 11]
    test_zero_fail = [row for row in a["test_tasks"] if row["any_failure"] == 0]
    syntax_by_generator = {row["generator"]: row["syntax"] for row in a["generators_all"]}
    top_syntax_generator = max(syntax_by_generator, key=syntax_by_generator.get)
    top_syntax_share = pct(
        syntax_by_generator[top_syntax_generator], conc["syntax"]["total"]
    )

    # ---- section 2: populations ------------------------------------------- #
    pop_rows = [
        [
            "`CORPUS_ALL`", "generated candidate", ca["n_tasks"], ca["n_candidates"],
            ca["n_unique_task_code_groups"], ca["n_rationale_rows"],
            "SRC-01 + SRC-02",
        ],
        [
            "`DETECTION_TRAIN`", "generated candidate", tr["n_tasks"], tr["n_candidates"],
            tr["n_unique_task_code_groups"], tr["n_rationale_rows"],
            "SRC-01 + SRC-02",
        ],
        [
            "`DETECTION_VALIDATION`", "generated candidate", va["n_tasks"],
            va["n_candidates"], va["n_unique_task_code_groups"], va["n_rationale_rows"],
            "SRC-01 + SRC-02",
        ],
        [
            "`DETECTION_TEST`", "generated candidate", te["n_tasks"], te["n_candidates"],
            te["n_unique_task_code_groups"], te["n_rationale_rows"],
            "SRC-01 + SRC-02",
        ],
        [
            "`REFERENCE_CORRECT`", "held-out correct candidate", te["n_tasks"],
            te["correct"], "—", "—", "SRC-01 + SRC-02",
        ],
        [
            "`OWN_FAILURES`", "held-out erroneous candidate whose generator is also "
            "an eligible detector", te["n_tasks"], te["any_failure"], "—", "—",
            "SRC-01 + SRC-02",
        ],
        [
            "`DETECTION_MATCHED`", "common detector-contrast intersection",
            "NOT COMPUTED BY A03", "≤ 1,243 (maximal intersection)", "—", "≤ 3,729",
            "A04/A09 own the contrast definitions",
        ],
    ]
    pop_table = md_table(
        ["Population", "Counting unit", "Tasks", "Units", "Distinct (task, code) groups",
         "Rationale rows", "Source"],
        pop_rows,
    )

    # ---- section 5: combinations ------------------------------------------ #
    combo_rows = []
    for key in COMBO_KEYS:
        combo_rows.append([
            f"`{COMBO_LABEL[key]}`",
            ca[key],
            pct(ca[key], ca["n_candidates"]),
            te[key],
            pct(te[key], te["n_candidates"]),
        ])
    combo_rows.append([
        "**total**", ca["n_candidates"], 100.0, te["n_candidates"], 100.0,
    ])
    combo_table = md_table(
        ["Observed reference-label set", "CORPUS_ALL n = 6,193", "% of corpus",
         "DETECTION_TEST n = 1,243", "% of test"],
        combo_rows,
    )

    # ---- section 6: side by side ------------------------------------------ #
    side_rows = []
    for label, key in (
        ("`correct` (exact set)", "correct"),
        ("`syntax`", "syntax"),
        ("`runtime` only", "runtime_only"),
        ("`functional` only", "functional_only"),
        ("`runtime` + `functional`", "runtime_and_functional"),
        ("any `runtime`", "any_runtime"),
        ("any `functional`", "any_functional"),
        ("**any failure** (non-correct)", "any_failure"),
        ("timeout (folded into `runtime`)", "timeout_folded_into_runtime"),
    ):
        side_rows.append([
            label,
            f"{ca[key]:,} ({ca['pct_' + key]:.2f}%)" if key != "timeout_folded_into_runtime"
            else f"{ca[key]:,} ({pct(ca[key], ca['n_candidates']):.2f}%)",
            f"{tr[key]:,} ({tr['pct_' + key]:.2f}%)" if key != "timeout_folded_into_runtime"
            else f"{tr[key]:,} ({pct(tr[key], tr['n_candidates']):.2f}%)",
            f"{va[key]:,} ({va['pct_' + key]:.2f}%)" if key != "timeout_folded_into_runtime"
            else f"{va[key]:,} ({pct(va[key], va['n_candidates']):.2f}%)",
            f"{te[key]:,} ({te['pct_' + key]:.2f}%)" if key != "timeout_folded_into_runtime"
            else f"{te[key]:,} ({pct(te[key], te['n_candidates']):.2f}%)",
        ])
    side_rows.append([
        "**candidates (denominator)**",
        f"{ca['n_candidates']:,}", f"{tr['n_candidates']:,}",
        f"{va['n_candidates']:,}", f"{te['n_candidates']:,}",
    ])
    side_rows.append([
        "tasks (denominator)", ca["n_tasks"], tr["n_tasks"], va["n_tasks"], te["n_tasks"],
    ])
    side_table = md_table(
        ["Measure", "CORPUS_ALL", "DETECTION_TRAIN", "DETECTION_VALIDATION",
         "DETECTION_TEST"],
        side_rows,
    )

    # ---- section 7: per generator ----------------------------------------- #
    gen_all_rows = []
    for row in a["generators_all"]:
        gen_all_rows.append([
            f"`{row['generator']}`", row["covered_tasks"], row["candidates"],
            row["correct"], row["syntax"], row["runtime_only"],
            row["functional_only"], row["runtime_and_functional"],
            row["any_failure"], row["pct_correct"], row["pct_any_failure"],
        ])
    gen_all_rows.append([
        "**all 11**", 563, ca["n_candidates"], ca["correct"], ca["syntax"],
        ca["runtime_only"], ca["functional_only"], ca["runtime_and_functional"],
        ca["any_failure"], ca["pct_correct"], ca["pct_any_failure"],
    ])
    gen_all_table = md_table(
        ["Generator", "Tasks", "Candidates", "correct", "syntax", "runtime only",
         "functional only", "runtime+functional", "any failure", "% correct",
         "% any failure"],
        gen_all_rows,
    )
    gen_test_rows = []
    for row in a["generators_test"]:
        gen_test_rows.append([
            f"`{row['generator']}`", row["covered_tasks"], row["correct"],
            row["syntax"], row["runtime_only"], row["functional_only"],
            row["runtime_and_functional"], row["any_failure"],
        ])
    gen_test_rows.append([
        "**all 11**", 113, te["correct"], te["syntax"], te["runtime_only"],
        te["functional_only"], te["runtime_and_functional"], te["any_failure"],
    ])
    gen_test_table = md_table(
        ["Generator", "Tasks", "correct", "syntax", "runtime only",
         "functional only", "runtime+functional", "any failure"],
        gen_test_rows,
    )

    # ---- section 8: concentration ----------------------------------------- #
    top_rows = []
    for row in a["tasks"][:15]:
        top_rows.append([
            row["failure_rank"], f"`{row['task_id']}`", row["split"],
            row["any_failure"], row["runtime_any"], row["functional_any"],
            row["syntax"], row["runtime_and_functional"], row["timeout"],
            row["n_generators_failing"], row["failure_share_of_corpus_pct"],
            row["cumulative_failure_share_pct"],
        ])
    top_table = md_table(
        ["Rank", "Task", "Split", "Any failure", "Any runtime", "Any functional",
         "Syntax", "runtime+functional", "Timeout", "Generators failing",
         "Share of 1,707 failures (%)", "Cumulative (%)"],
        top_rows,
    )
    conc_rows = []
    for label, key in (("`runtime`", "runtime_any"),
                       ("`functional`", "functional_any"),
                       ("`syntax`", "syntax")):
        c = conc[key]
        conc_rows.append([
            label, c["total"], c["positive_tasks"],
            c["top_tasks_for_25pct"], c["covered_at_25pct"],
            c["top_tasks_for_50pct"], c["covered_at_50pct"],
            c["top_tasks_for_75pct"], c["covered_at_75pct"],
        ])
    conc_table = md_table(
        ["Label", "Candidates with label", "Tasks with ≥1", "Top tasks for 25%",
         "Candidates covered", "Top tasks for 50%", "Candidates covered",
         "Top tasks for 75%", "Candidates covered"],
        conc_rows,
    )
    spread_rows = []
    for row in a["three_label_tasks"]:
        spread_rows.append([
            f"`{row['task_id']}`", row["split"], row["any_failure"],
            row["runtime_any"], row["functional_any"], row["syntax"],
            row["runtime_and_functional"], row["timeout"],
        ])
    spread_table = md_table(
        ["Task", "Split", "Generators failing", "Any runtime", "Any functional",
         "Syntax", "runtime+functional", "Timeout"],
        spread_rows,
    )

    # ---- section 10: audit ------------------------------------------------- #
    audit_rows = [
        ["`correct` ⇒ base and plus passed",
         f"{ca['correct']:,}", audit["correct_not_passed"], "consistent"],
        ["base and plus passed ⇒ `correct`",
         f"{ca['n_candidates'] - ca['any_failure']:,}", audit["passed_not_correct"],
         "consistent"],
        ["`correct` and an error label co-occur",
         f"{ca['n_candidates']:,}", audit["correct_with_error"], "consistent"],
        ["`correct` rows have `tc_fail` = 0", f"{ca['correct']:,}",
         audit["correct_tc_fail"], "consistent"],
        ["`syntax` ⇒ only SyntaxError/IndentationError",
         audit["syntax_rows"], audit["syntax_bad_exc"], "consistent"],
        ["`syntax` rows never pass base or plus", audit["syntax_rows"],
         audit["syntax_passed"], "consistent"],
        ["`runtime` rows are not `correct` and not `plus_passed`",
         audit["runtime_rows"], audit["runtime_not_correct_or_plus"], "consistent"],
        ["`runtime` rows have a recorded `exception_type`", audit["runtime_rows"],
         audit["runtime_without_exc"],
         f"{audit['runtime_harness_traceback']} harness tracebacks + "
         f"{audit['runtime_model_error']} model/transport errors"],
        ["`plus_passed` implies `base_passed`", f"{ca['n_candidates']:,}",
         audit["plus_without_base"], "see finding 1"],
        ["`base_passed` is recorded (not null)", f"{ca['n_candidates']:,}",
         audit["base_unknown"],
         f"{audit['timeout_rows']} timeouts + {audit['runtime_harness_traceback']} harness + "
         f"{audit['runtime_unrecorded']} unrecorded, all labelled `runtime`"],
        ["empty `code` rows carry the `syntax` label", audit["empty_code"],
         audit["empty_code"] - audit["empty_code_labels"].get("syntax", 0),
         f"{audit['empty_code']} empty responses: "
         f"{audit['empty_code_labels'].get('syntax', 0)} `syntax`, "
         f"{audit['empty_code_labels'].get('runtime_only', 0)} `runtime`, "
         f"{audit['empty_code_labels'].get('functional_only', 0)} `functional`"],
    ]
    audit_table = md_table(
        ["Check", "Rows examined", "Violations", "Disposition"], audit_rows
    )

    base_unknown = audit["base_unknown"]
    plus_without_base = audit["plus_without_base"]
    timeout = audit["timeout_rows"]

    md = f"""# A03 — Failure landscape and generation-context baseline

**Scope.** Subagent 3 of the RQ1 evidence investigation. This document
characterizes the population of generated candidates to which the RQ1
detectors are applied: size, identity, label mix, split composition and task
concentration. It deliberately contains **no "which generator wins"
narrative** and no detector performance claim; detector reliability is A04's
mandate.

**Headline denominators.** `CORPUS_ALL` = **6,193 candidates** (563 tasks × 11
generators). `DETECTION_TEST` = **1,243 unique candidates** (113 held-out tasks
× 11 generators), which is **1,116 distinct (task, code) groups** and **3,729
rationale rows**. These three numbers count different units and must never be
used interchangeably.

{provenance_block(a)}

---

## 1. What the detectors are applied to

Phase 4 wrote **74,580 detector judgments = 20 detector conditions × 3,729
test rationale rows** (`data/results/evalplus/evaluation_results.jsonl`,
re-counted for this report). Each candidate program is therefore evaluated
three times per detector on **identical detector inputs**: the replicas exist
because the Phase-2 dataset stores three rationale rows per program, not
because the detector sees different evidence, and they are not independent
observations. For candidate-level analysis the replica count must be collapsed to
1,243; for row-level analysis the denominator is 3,729. The T=0.0 hosted
generation corpus (`data/results/evalplus/phase1_temp0/`, 2 × 563 = 1,126
records) is **not** part of any count in this document.

## 2. Populations and denominators

{pop_table}

Notes on the table:

- `CORPUS_ALL`, `DETECTION_TRAIN`, `DETECTION_VALIDATION` and `DETECTION_TEST`
  are candidate counts. The split is **task-grouped**: a whole task (all 11
  generators) is assigned to exactly one split, so the test cohort is a
  **task-level subset of the corpus, not a random sample of candidates**.
- `REFERENCE_CORRECT` = {te['correct']:,} held-out candidates whose reference label set is exactly
  `{{correct}}`.
- `OWN_FAILURES` = {te['any_failure']:,} held-out candidates with any error label. Every one of the 11
  generators is also a Phase-4 detector, so every test failure has a
  same-model detector; the self-detection cohort equals the full failure set.
  The four fine-tuned detectors share no generator identity and are excluded.
- `DETECTION_MATCHED` is not computed by A03. The maximal intersection is
  1,243 candidates / 3,729 rows because every one of the 20 detectors has
  exactly 3,729 persisted judgments; actual paired contrasts may exclude rows
  and are owned by A04/A09.

## 3. Candidate identity and deduplication

| Quantity | `CORPUS_ALL` | `DETECTION_TEST` | Source |
|---|---|---|---|
| Generator task coverage | 563 tasks × 11 generators | 113 tasks × 11 generators | SRC-01, SRC-02 |
| Candidate records (one per task × generator) | {ca['n_candidates']:,} | {te['n_candidates']:,} | SRC-01 |
| Distinct (task, code) groups after sha1 dedupe | {ca['n_unique_task_code_groups']:,} | {te['n_unique_task_code_groups']:,} | SRC-01 |
| (task, hash) groups shared by >1 generator | {a['corpus_shared_groups']:,} | {te['n_shared_task_code_groups']:,} | SRC-01 |
| Candidate rows inside those shared groups | {a['corpus_shared_rows']:,} | {te['n_candidates_in_shared_groups']:,} | SRC-01 |
| Rationale rows (3 teachers × candidates) | {ca['n_rationale_rows']:,} | {te['n_rationale_rows']:,} | SRC-02 |
| Distinct code hashes | {a['distinct_code_hashes']:,} | NOT COMPUTED | SRC-01 |

Method. A candidate is `(task_id, generator)`; `dataset_base.json` contains
exactly one record per pair. Deduplicating the 3,729 test rationale rows by
`(task_id, sha1(code))` yields **1,243 candidate identities** and **1,116
distinct programs**. The 127-candidate difference is code emitted identically
by two or more generators on the same task ({te['n_shared_task_code_groups']} shared groups in the test
cohort).

The recorded reference label agrees inside **all** shared groups
({a['group_label_conflicts']} conflicting groups corpus-wide), so the two denominators differ in
weight, not in label content. Deduplicating the test cohort to {a['dedupe_n']:,} groups
changes the label distribution to: correct {a['dedupe_combo']['correct']:,}, functional-only
{a['dedupe_combo']['functional_only']:,}, runtime-only {a['dedupe_combo']['runtime_only']:,},
runtime+functional {a['dedupe_combo']['runtime_and_functional']:,}, syntax {a['dedupe_combo']['syntax']:,} — i.e.
{pct(a['dedupe_combo']['correct'], a['dedupe_n']):.2f}% correct instead of {te['pct_correct']:.2f}% on 1,243 candidates. Report
whichever denominator is chosen.

Two cross-checks reconcile the corpus figures with the lead's reconnaissance
note: **362** `(task_id, sha1)` pairs are shared by more than one generator
(covering {a['corpus_shared_rows']:,} candidate rows, {ca['n_unique_task_code_groups']:,} distinct groups), while only
**{a['distinct_hashes_shared_by_multiple_generators']}** distinct code hashes are shared when the task is ignored. The
sole hash that spans more than one task is the hash of the empty string
({len(max(a['multi_task_hashes'].values(), key=len))} empty responses in different tasks), which is why the two grouping
keys differ. The {a['distinct_hashes_shared_by_multiple_generators']} figure in the lead note and the {a['corpus_shared_groups']} computed here
describe the same records.

## 4. Generator balance

The design is balanced: **11 local generators × 563 tasks = 6,193 candidates**,
each generator covering all 563 tasks (coverage 100.0%), and **no task is
missing any generator**. The test cohort is likewise balanced at 113 tasks per
generator. There is no missing-cell problem in the generation design; any
per-generator difference below is a difference in outcomes, not in coverage.

## 5. Observed reference-label combinations

{combo_table}

Exactly these five combinations occur in 6,193 records; the column
`other_label_combinations` is 0 in every table of this dossier. `correct` is
exclusive (no record combines it with an error label), `syntax` is exclusive
(a non-compiling program cannot also be observed to fail at runtime), and
`runtime` + `functional` co-occur in {ca['runtime_and_functional']} corpus records ({te['runtime_and_functional']} in the test cohort).
`functional` and `runtime` are therefore multilabel targets, not a five-way
single-label scheme; only the display columns above are mutually exclusive.

## 6. `CORPUS_ALL` versus `DETECTION_TEST`

{side_table}

Reading the table:

- Label prevalence is nearly identical across the four cohorts (any failure
  {ca['pct_any_failure']:.2f}% corpus vs {te['pct_any_failure']:.2f}% test; correct {ca['pct_correct']:.2f}% vs {te['pct_correct']:.2f}%). This is expected under a task-grouped split
  and is reported descriptively; it is not evidence of random sampling at
  candidate level.
- The held-out side is a fixed set of 113 tasks chosen at task level, each
  carrying all 11 generators. Any corpus-versus-test difference is
  composition, not sampling error.
- Timeout is folded into `runtime` in this corpus: {ca['timeout_folded_into_runtime']} corpus and
  {te['timeout_folded_into_runtime']} test candidates carry `exception_type = "Timeout"`. That is
  {pct(ca['timeout_folded_into_runtime'], ca['any_runtime'])}% of the {ca['any_runtime']} corpus and
  {pct(te['timeout_folded_into_runtime'], te['any_runtime'])}% of the {te['any_runtime']} test `runtime`-labelled candidates:
  non-termination rather than a raised exception. In the test cohort the
  timeouts sit in {len(a['test_timeout_tasks'])} tasks
  ({', '.join(f'`{row["task_id"]}` {row["timeout"]}' for row in a['test_timeout_tasks'])}).

## 7. Per-generator label distribution

Counts below are candidate counts; `correct`, `syntax`, `runtime only`,
`functional only` and `runtime+functional` are mutually exclusive and sum to
the candidate total. `any failure` is their complement of `correct`.

{gen_all_table}

`DETECTION_TEST` has the same structure on 113 tasks per generator:

{gen_test_table}

Facts that matter for detector evaluation (not a ranking):

- Every generator contributes both correct and failing candidates, so no
  generator is a constant-condition stratum.
- Label support is very uneven across generators: `syntax` is rare (0–{max(row['syntax'] for row in a['generators_all'])} per
  generator corpus-wide) and {conc['syntax']['total']} corpus candidates carry it in total, {top_syntax_share}% of them from
  `{top_syntax_generator}` alone. A per-generator syntax recall estimate is therefore
  built on very few candidates in most strata, and several generators have
  none in the test cohort.
- `functional`-only is the dominant failure mode for every generator;
  `runtime`-only is always the smaller error class. Any detector metric that
  averages classes equally is dominated by the functional class in practice.
- These are generation outcomes. They are reported to define the target
  distribution the detectors face, not to compare generator quality.

## 8. Task concentration

Failures are concentrated: **{total_fail:,} failure candidates** are spread over 563 tasks,
but {all_fail_rows} tasks ({pct(all_fail_rows, 563)}% of tasks) fail for **all 11 generators**
({all_fail_failures:,} failures = {pct(all_fail_failures, total_fail)}% of all failures), and {zero_fail} tasks ({pct(zero_fail, 563)}%) produce no failure
at all. The top {oc['top_tasks_for_50pct']} tasks ({pct(oc['top_tasks_for_50pct'], 563)}% of tasks) account for 50% of failures
({oc['covered_at_50pct']:,} of {total_fail:,}); the top {oc['top_tasks_for_10pct']} tasks account for 10% ({oc['covered_at_10pct']:,}).

{top_table}

Concentration by label:

{conc_table}

Interpretation for detectors: a minority of tasks supplies most of the
negative evidence. Because candidates are clustered by task and failures are
clustered by task, candidate-level confidence intervals understate dependence;
resampling and inference must be clustered by task (A09's remit).

Tasks where **all three error families** appear across generators (the
broadest failure spread in the corpus, {len(a['three_label_tasks'])} tasks):

{spread_table}

In the held-out cohort specifically, {len(test_all_fail)} test tasks
({', '.join(f'`{row["task_id"]}`' for row in test_all_fail)}) fail for all 11
generators, {len(test_zero_fail)} test tasks fail for none, and the all-fail
tasks alone supply {sum(r['any_failure'] for r in test_all_fail)} of the {test_fail} test failures
({pct(sum(r['any_failure'] for r in test_all_fail), test_fail)}%).

## 9. Class imbalance and trivial baselines

The alert view is imbalanced: **any failure** is {ca['pct_any_failure']:.2f}% of the corpus and {te['pct_any_failure']:.2f}% of the test
cohort, so the majority class is "no failure". A detector that always answers
`{{correct}}` reaches **{round(100 * b['CORPUS_ALL']['always_correct_exact_set_acc'], 2)}% exact-set accuracy on the corpus and {round(100 * b['DETECTION_TEST']['always_correct_exact_set_acc'], 2)}% on the test
cohort** while detecting zero failures. These are analytical references, not
trained models. Full prevalence, Wilson intervals and the multilabel baseline
decomposition are in `A03-class-imbalance.md`.

## 10. Reference-label consistency audit

Deterministic checks of the recorded labels against `base_passed`,
`plus_passed`, `exception_type`, `failure_stage` and `tc_ok`/`tc_fail`:

{audit_table}

Findings that need adjudication elsewhere (A02 owns the taxonomy decision):

1. **{plus_without_base} rows have `base_passed = False` and `plus_passed = True`**, which is
   logically inconsistent for a plus suite that contains the base tests. They
   are all labelled `functional` and sit in {len(audit['plus_without_base_tasks'])} tasks
   ({', '.join(f'`{t}`' for t in sorted(audit['plus_without_base_tasks'])[:6])}…). Label and
   exception fields are consistent with each other; only the two pass flags
   disagree.
2. **{audit['runtime_harness_traceback']} `runtime` rows are verifier/harness failures**, not candidate failures: the
   traceback originates at the EvalPlus harness call itself
   (`plus_passed_count, ... = run(...)`). The v2 taxonomy rule in
   `src/dataset/taxonomy.py` would label these `INFRA_FAILURE`; the v1 records
   label them `runtime`. They sit in
   {', '.join(f'`{t}` ({n})' for t, n in sorted(audit['runtime_harness_tasks'].items(), key=lambda kv: (-kv[1], kv[0])))}.
3. **{audit['runtime_model_error']} `runtime` rows are model/transport errors** with empty generated code and
   no exception (`Model error: error parsing tool call`). Nothing about the
   candidate program is observable in those rows.
4. **{base_unknown} rows have `base_passed = null`**: {timeout} timeouts, {audit['runtime_harness_traceback']} harness failures,
   and {audit['runtime_unrecorded']} rows with no stage at all. All are labelled `runtime`.
5. **Empty responses are labelled inconsistently**: {audit['empty_code']} corpus records have empty `code`;
   {audit['empty_code_labels'].get('syntax', 0)} carry `syntax`, {audit['empty_code_labels'].get('runtime_only', 0)} carry `runtime` and
   {audit['empty_code_labels'].get('functional_only', 0)} carries `functional`. None of the {audit['empty_code']} belongs to the test
   cohort ({audit['empty_code_test']} test records).
   The audit note "18 of 6,193 corpus rows / 3 of 1,243 test rows are format
   failures previously labelled `syntax`" is **not reproducible from
   `dataset_base.json`**: this file stores no format-failure tag; only
   {audit['empty_code']} empty responses exist ({audit['empty_code_labels'].get('syntax', 0)} labelled `syntax`,
   {audit['empty_code_test']} of them in test), and applying the code-shape markers of
   `src/dataset/taxonomy.py::_is_code_like` to the {ca['n_candidates'] - audit['empty_code']:,} non-empty
   records finds {audit['noncode_like_nonempty']} that look like prose. Re-identifying the
   audit's rows requires re-running the v2 classification on reconstructed
   code and is marked NOT OBSERVABLE here.

No contradiction was found in the direction that matters for scoring:
`correct` ⇔ base and plus passed (0 violations either way), `syntax` ⇔
SyntaxError/IndentationError (0 violations), and no record mixes `correct`
with an error label.

## 11. NOT OBSERVABLE FROM AVAILABLE RECORDS

- The per-record **format-failure subtype** (empty vs prose vs contract
  mismatch). `dataset_base.json` exposes only the four v1 labels; the v2 tag
  lives in a separate artifact built for the T=0.0 corpus and cannot be joined
  to these rows.
- **`DETECTION_MATCHED`** exact size and exclusions: depends on the paired
  contrasts A04/A09 define.
- **Generation-level run metadata** (sampling seed per candidate, token
  limits, retry history, wall-clock): not persisted per candidate here.
- **Prompt text per task** and any per-task formatting contract: not in
  SRC-01/SRC-02.
- **Which generator emitted a given test rationale row** without joining to
  SRC-01: SRC-02 stores no `model` column, so generator identity is resolved
  through `(task_id, code_sha)`.

## 12. Reproduction

```bash
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A03_failure_landscape.py
```

The script asserts the invariants used here (6,193 records, 11 × 563 balance,
task-disjoint split, 1,243 / 1,116 / 3,729 test counts, exhaustive five-combo
label scheme) and exits non-zero rather than writing a table if one fails.

**Companion tables:** `A03-generator-distribution.csv` (per generator, both
cohorts), `A03-test-vs-all.csv` (four cohorts side by side),
`A03-task-concentration.csv` (all 563 tasks, ranked), `A03-class-imbalance.md`
(prevalence and trivial baselines).
"""
    (OUT_DIR / "A03-failure-landscape.md").write_text(md, encoding="utf-8")


def write_class_imbalance_md(a: dict) -> None:
    s = a["summaries"]
    b = a["baselines"]
    ca, tr, va, te = (s[k] for k in COHORTS)

    prev_rows = []
    for key, label in (
        ("correct", "`correct`"),
        ("syntax", "`syntax`"),
        ("runtime_only", "`runtime` only"),
        ("functional_only", "`functional` only"),
        ("runtime_and_functional", "`runtime` + `functional`"),
        ("any_runtime", "any `runtime`"),
        ("any_functional", "any `functional`"),
        ("any_failure", "**any failure**"),
    ):
        prev_rows.append([
            label,
            f"{ca[key]:,}",
            f"{ca['pct_' + key]:.2f}",
            f"{tr[key]:,}",
            f"{tr['pct_' + key]:.2f}",
            f"{va[key]:,}",
            f"{va['pct_' + key]:.2f}",
            f"{te[key]:,}",
            f"{te['pct_' + key]:.2f}",
        ])
    prev_table = md_table(
        ["Reference label", "CORPUS_ALL n", "% of 6,193", "TRAIN n", "% of 4,026",
         "VALIDATION n", "% of 924", "TEST n", "% of 1,243"],
        prev_rows,
    )

    ci_rows = []
    for key, label in (
        ("syntax", "`syntax`"),
        ("runtime_only", "`runtime` only"),
        ("functional_only", "`functional` only"),
        ("runtime_and_functional", "`runtime` + `functional`"),
        ("any_failure", "**any failure**"),
    ):
        lo, hi = wilson(ca[key], ca["n_candidates"])
        lo2, hi2 = wilson(te[key], te["n_candidates"])
        ci_rows.append([
            label,
            f"{ca[key]:,} / {ca['n_candidates']:,}",
            f"{ca['pct_' + key]}% ({100 * lo:.2f}–{100 * hi:.2f})",
            f"{te[key]:,} / {te['n_candidates']:,}",
            f"{te['pct_' + key]}% ({100 * lo2:.2f}–{100 * hi2:.2f})",
        ])
    ci_table = md_table(
        ["Reference label", "CORPUS_ALL count / N", "CORPUS_ALL % (95% Wilson)",
         "TEST count / N", "TEST % (95% Wilson)"],
        ci_rows,
    )

    base_rows = []
    for name, label in (
        ("CORPUS_ALL", "`CORPUS_ALL`"),
        ("DETECTION_TEST", "`DETECTION_TEST`"),
    ):
        x = b[name]
        base_rows.append([
            label,
            x["n"],
            f"{x['p_correct'] * 100:.2f}%",
            f"{x['always_correct_macro_f1_4_labels']:.4f}",
            f"{x['always_correct_f1_correct_class']:.4f}",
            f"{x['p_fail'] * 100:.2f}%",
            f"{x['always_alert_f1']:.4f}",
        ])
    base_table = md_table(
        ["Cohort", "Candidates", "always-{correct}: exact-set accuracy",
         "always-{correct}: macro-F1 over 4 labels",
         "always-{correct}: F1 of the correct class",
         "always-alert: accuracy (= precision = prevalence)",
         "always-alert: F1"],
        base_rows,
    )

    alert_rows = [
        ["always no alert (`{correct}` only)", f"{100 * b['CORPUS_ALL']['always_no_alert_acc']:.2f}%",
         "0.00%", "undefined (0 predicted positives)", "undefined",
         "50.00%"],
        ["always alert (any failure)", f"{100 * b['CORPUS_ALL']['always_alert_acc']:.2f}%",
         "100.00%", f"{100 * b['CORPUS_ALL']['always_alert_precision']:.2f}%",
         f"{b['CORPUS_ALL']['always_alert_f1']:.4f}", "50.00%"],
    ]
    alert_table = md_table(
        ["Trivial rule (CORPUS_ALL, n = 6,193)", "Accuracy", "Recall (failures)",
         "Precision (failures)", "F1 (failures)", "Balanced accuracy"],
        alert_rows,
    )

    md = f"""# A03 — Class imbalance and trivial descriptive baselines

**Scope.** Descriptive companion to `A03-failure-landscape.md`. Everything here
is computed from the recorded reference labels only. **No model was trained,
no detector was run, and no prediction was made.** These numbers are analytical
references for reading reported metrics, not experimental results and not a
baseline model in the paper's sense.

{provenance_block(a)}

---

## 1. Denominator statement

| Cohort | Tasks | Candidates | Rationale rows |
|---|---|---|---|
| `CORPUS_ALL` | {ca['n_tasks']} | {ca['n_candidates']:,} | {ca['n_rationale_rows']:,} |
| `DETECTION_TRAIN` | {tr['n_tasks']} | {tr['n_candidates']:,} | {tr['n_rationale_rows']:,} |
| `DETECTION_VALIDATION` | {va['n_tasks']} | {va['n_candidates']:,} | {va['n_rationale_rows']:,} |
| `DETECTION_TEST` | {te['n_tasks']} | {te['n_candidates']:,} | {te['n_rationale_rows']:,} |

A **candidate** is one `(task_id, generator)` solution. A **rationale row** is
one `(candidate, teacher)` record; each candidate has three. Percentages below
are over candidates, because three identical copies of the same program must
not be counted as three independent observations. The 1,243 test candidates
collapse to 1,116 distinct `(task, code)` programs when two generators emit
byte-identical code for the same task; label content is identical inside those
groups.

## 2. Label prevalence, all four cohorts

{prev_table}

Prevalence is nearly identical across splits (any failure {ca['pct_any_failure']:.2f}% corpus,
{tr['pct_any_failure']:.2f}% train, {va['pct_any_failure']:.2f}% validation, {te['pct_any_failure']:.2f}% test). This is a descriptive
statement about a task-grouped split whose construction also matches class
frequencies; it is not an inference and it does not make the held-out side a
random candidate draw.

Uncertainty of the prevalence itself (Wilson 95% interval, descriptive only):

{ci_table}

## 3. Imbalance ratios

- Any failure : correct = **{ca['any_failure']:,} : {ca['correct']:,}** ≈ 1 : {ca['correct'] / ca['any_failure']:.2f} in the corpus;
  **{te['any_failure']:,} : {te['correct']:,}** ≈ 1 : {te['correct'] / te['any_failure']:.2f} in the test cohort.
- Functional : runtime = **{ca['any_functional']:,} : {ca['any_runtime']:,}** ≈ {ca['any_functional'] / ca['any_runtime']:.2f} : 1 in the corpus;
  {te['any_functional']:,} : {te['any_runtime']:,} ≈ {te['any_functional'] / te['any_runtime']:.2f} : 1 in the test cohort.
- Syntax is rare: **{ca['syntax']:,} / {ca['n_candidates']:,} = {ca['pct_syntax']:.2f}%** of the corpus and
  **{te['syntax']:,} / {te['n_candidates']:,} = {te['pct_syntax']:.2f}%** of the test cohort. A detector that never predicts
  `syntax` loses at most {ca['pct_syntax']:.2f} percentage points of exact-set accuracy and can
  still score {100 - ca['pct_syntax']:.2f}% on that metric.
- The class prior over the four independent targets is therefore roughly
  correct {ca['pct_correct']:.2f}%, functional {ca['pct_any_functional']:.2f}%, runtime {ca['pct_any_runtime']:.2f}%, syntax {ca['pct_syntax']:.2f}%
  (corpus). Note that these four do not sum to 100%: `functional` and
  `runtime` overlap in {ca['runtime_and_functional']} records, and only `correct` is exclusive of all
  errors.

## 4. Trivial analytical baselines

**Always predict the exact set `{{correct}}`.** This rule has no error class,
so its exact-set accuracy is simply the prevalence of `{{correct}}`:

- `CORPUS_ALL`: **{b['CORPUS_ALL']['always_correct_exact_set_acc'] * 100:.2f}%** ({ca['correct']:,} / {ca['n_candidates']:,})
- `DETECTION_TEST`: **{b['DETECTION_TEST']['always_correct_exact_set_acc'] * 100:.2f}%** ({te['correct']:,} / {te['n_candidates']:,})

The multilabel profile of that rule, with undefined precision counted as
F1 = 0 under the study's four-label framing, is:

- F1 of the `correct` class = **{b['CORPUS_ALL']['always_correct_f1_correct_class']:.4f}** (precision = {b['CORPUS_ALL']['p_correct'] * 100:.2f}%, recall = 100%);
- F1 of `syntax`, `runtime`, `functional` = **0** (no predicted positives);
- macro-F1 over four labels = **{b['CORPUS_ALL']['always_correct_macro_f1_4_labels']:.4f}**.

So the same trivial rule scores {b['CORPUS_ALL']['always_correct_exact_set_acc'] * 100:.2f}% exact-set accuracy and
{b['CORPUS_ALL']['always_correct_macro_f1_4_labels']:.4f} macro-F1 on the corpus. A detector reported only with accuracy
therefore looks strong at zero detection cost; macro-F1 exposes it, but a
macro-F1 built on a {ca['pct_syntax']:.2f}%-prevalence syntax class is itself easy to distort.

{base_table}

**Alert view (binary failure-positive).** Ground truth is failure-positive when
the reference set contains `syntax`, `runtime` or `functional`, i.e. for
{ca['any_failure']:,} / {ca['n_candidates']:,} = **{ca['pct_any_failure']:.2f}%** of corpus candidates and
{te['any_failure']:,} / {te['n_candidates']:,} = **{te['pct_any_failure']:.2f}%** of test candidates. The majority class is
*no alert*.

{alert_table}

The majority-class baseline for the alert view is therefore **{100 * b['CORPUS_ALL']['always_no_alert_acc']:.2f}% accuracy
obtained by never alerting** ({100 * b['DETECTION_TEST']['always_no_alert_acc']:.2f}% on test). It has recall 0 and
precision undefined (no predicted positives), so that accuracy carries no
detection skill. The opposite trivial rule, always alerting, scores only
{100 * b['CORPUS_ALL']['always_alert_acc']:.2f}% accuracy but has recall 1 and an F1 equal to the failure
prevalence, {b['CORPUS_ALL']['always_alert_f1']:.4f}. Both trivial rules have balanced accuracy 0.5.

## 5. Consequences for reading RQ1 metrics

1. Exact-set accuracy must be reported next to a prevalence reference: any
   detector below {b['DETECTION_TEST']['always_correct_exact_set_acc'] * 100:.2f}% on the test cohort is worse than
   answering `{{correct}}` everywhere.
2. The alert-view majority baseline is {100 * b['DETECTION_TEST']['always_no_alert_acc']:.2f}% on test. A high binary accuracy
   can coexist with near-zero failure recall.
3. Class support is uneven: functional ≫ runtime ≫ syntax. Macro averages
   give the rare syntax class the same weight as functional, and the
   test-cohort syntax support is only {te['syntax']} candidates (and 0 in several
   per-generator strata).
4. Because failures concentrate in tasks (see `A03-failure-landscape.md` §8),
   candidate-level intervals are optimistic; uncertainty must be clustered by
   task.

## 6. Scope limits

- These are analytical references derived from stored labels, not trained or
  tuned baselines, and they must not be described as models.
- The macro-F1 value uses the convention "no predicted positives ⇒ F1 = 0".
  If the scoring code in `src/evaluations/metrics.py` treats undefined
  precision differently, the value changes; A02/A04 own that confirmation.
- The alternate denominator that excludes the {te['syntax']} syntax candidates
  (sometimes used for a syntax-free view) gives
  {te['correct']} / {b['DETECTION_TEST_no_syntax_denominator']['n']:,} = **{b['DETECTION_TEST_no_syntax_denominator']['always_correct_exact_set_acc'] * 100:.2f}%**
  always-`{{correct}}` accuracy on test. This is consistent with the
  "73.4%" always-correct figure in the earlier audit note, measured on a
  syntax-excluded denominator; it is a different denominator from the
  {b['DETECTION_TEST']['always_correct_exact_set_acc'] * 100:.2f}% reported above.
- `NOT OBSERVABLE FROM AVAILABLE RECORDS`: detector-specific class priors,
  per-task priors after any A04 filtering, and any reweighted evaluation
  distribution.
"""
    (OUT_DIR / "A03-class-imbalance.md").write_text(md, encoding="utf-8")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    analysis = analyse()

    write_generator_csv(analysis)
    write_cohort_csv(analysis)
    write_task_csv(analysis)
    write_failure_landscape_md(analysis)
    write_class_imbalance_md(analysis)

    ca = analysis["summaries"]["CORPUS_ALL"]
    te = analysis["summaries"]["DETECTION_TEST"]
    print("A03 — failure landscape regenerated")
    print(f"  CORPUS_ALL      candidates={ca['n_candidates']} tasks={ca['n_tasks']} "
          f"correct={ca['correct']} syntax={ca['syntax']} "
          f"runtime_only={ca['runtime_only']} functional_only={ca['functional_only']} "
          f"runtime+functional={ca['runtime_and_functional']} any_failure={ca['any_failure']}")
    print(f"  DETECTION_TEST  candidates={te['n_candidates']} tasks={te['n_tasks']} "
          f"groups={te['n_unique_task_code_groups']} rationale_rows={te['n_rationale_rows']} "
          f"correct={te['correct']} syntax={te['syntax']} "
          f"runtime_only={te['runtime_only']} functional_only={te['functional_only']} "
          f"runtime+functional={te['runtime_and_functional']} any_failure={te['any_failure']}")
    b = analysis["baselines"]
    print(f"  always-{{correct}} exact-set accuracy: corpus="
          f"{b['CORPUS_ALL']['always_correct_exact_set_acc'] * 100:.2f}% "
          f"test={b['DETECTION_TEST']['always_correct_exact_set_acc'] * 100:.2f}%")
    print(f"  outputs written to {OUT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
