#!/usr/bin/env python3
"""v00 - rebuild the Phase-4 test split order from raw files (stdlib only).

Purpose: independent mapping from `sample_index` (the only key stored in
evaluation_results.jsonl) to the candidate identity (task, code sha1, generator).

It re-implements, from source, the three functions that determine the order:
`select_records`, `apply_sampling`, `grouped_split` (src/dataset/judge_dataset.py)
with config load_size=1.0, correct_size=1.0, seed=42, validation=0.15, test=0.2.

Validation gate: the reproduced test list must equal sqj/revisao/a4_split_dump.json
row by row on (task_id, sha1(code), sorted(levels)) and on the row counts.

Writes: verification/artifacts/split_map.csv  (sample_index,task_id,candidate_sha,generator)
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "artifacts"
OUT.mkdir(parents=True, exist_ok=True)

BASE = ROOT / "data/results/evalplus/dataset_base.json"
JUDGE = ROOT / "data/results/evalplus/judge/dataset_judge.jsonl"
DUMP = ROOT / "sqj/revisao/a4_split_dump.json"

SEED = 42
VALIDATION_SIZE = 0.15
TEST_SIZE = 0.20
LOAD_SIZE = 1.0
CORRECT_SIZE = 1.0
SPLIT_NAMES = ("train", "validation", "test")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def load_jsonl(path: Path):
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                yield json.loads(line)


def select_records(base_rows, judge_rows):
    base_by_key = {(r["benchmark"], r["benchmark_id"], r["model"]): r for r in base_rows}
    records = []
    for judge in judge_rows:
        base = base_by_key.get((judge["benchmark"], judge["benchmark_id"], judge["response_model"]))
        if base is None:
            continue
        records.append(
            {
                "benchmark": base["benchmark"],
                "benchmark_id": base["benchmark_id"],
                "task_id": base.get("task_id") or f"{base['benchmark']}/{base['benchmark_id']}",
                "generator": base["model"],
                "code": base["code"],
                "sha": sha1(base["code"]),
                "level": base["levels"][0]["level_name"] if base["levels"] else "correct",
                "levels": [lv["level_name"] for lv in base["levels"]],
                "judge_model": judge["judge_model"],
                "n_explanations": len(judge["explanations"]),
            }
        )
    return records


def apply_sampling(records, dataset_load, correct_size, seed):
    rng = random.Random(seed)
    correct = [r for r in records if r["level"] == "correct"]
    other = [r for r in records if r["level"] != "correct"]
    rng.shuffle(correct)
    keep_correct = int(len(correct) * correct_size)  # floor, correct_size=1.0 -> all
    selected = other + correct[:keep_correct]
    rng.shuffle(selected)
    count = max(1, int(-(-len(selected) * dataset_load // 1)))  # ceil
    return selected[:count]


def grouped_split(records, validation_size, test_size, seed):
    by_task = defaultdict(list)
    for index, record in enumerate(records):
        by_task[record["task_id"]].append(index)

    unique_tasks = list(by_task)
    total_tasks = len(unique_tasks)
    n_test = max(1, int(round(total_tasks * test_size)))
    n_val = max(1, int(round(total_tasks * validation_size)))
    if n_test + n_val >= total_tasks:
        n_test = 1
        n_val = 1 if total_tasks > 2 else 0

    fractions = {"train": 1 - validation_size - test_size, "validation": validation_size, "test": test_size}
    task_targets = {"train": total_tasks - n_val - n_test, "validation": n_val, "test": n_test}
    labels = sorted({r["level"] for r in records})
    total_labels = Counter(r["level"] for r in records)
    target_labels = {
        split: {label: total_labels[label] * fractions[split] for label in labels}
        for split in SPLIT_NAMES
    }
    target_records = {split: len(records) * fractions[split] for split in SPLIT_NAMES}
    split_labels = {split: Counter() for split in SPLIT_NAMES}
    split_records = Counter()
    split_tasks = Counter()

    rng = random.Random(seed)
    rng.shuffle(unique_tasks)
    unique_tasks.sort(key=lambda task: len(by_task[task]), reverse=True)

    split_of = {}
    for task in unique_tasks:
        group_labels = Counter(records[index]["level"] for index in by_task[task])
        candidates = [s for s in SPLIT_NAMES if split_tasks[s] < task_targets[s]]

        def score(split, group_labels=group_labels, task=task):
            class_score = 0.0
            for name in SPLIT_NAMES:
                for label in labels:
                    observed = split_labels[name][label] + (group_labels[label] if name == split else 0)
                    target = max(target_labels[name][label], 1.0)
                    class_score += ((observed - target) ** 2) / target
            size_score = 0.0
            for name in SPLIT_NAMES:
                observed = split_records[name] + (len(by_task[task]) if name == split else 0)
                target = max(target_records[name], 1.0)
                size_score += ((observed - target) ** 2) / target
            return class_score + size_score

        selected = min(candidates, key=score)
        split_of[task] = selected
        split_labels[selected].update(group_labels)
        split_records[selected] += len(by_task[task])
        split_tasks[selected] += 1

    return split_of


def main() -> None:
    base_rows = list(load_jsonl(BASE))
    judge_rows = list(load_jsonl(JUDGE))
    print(f"dataset_base rows          : {len(base_rows)}")
    print(f"dataset_judge rows         : {len(judge_rows)}")

    records = select_records(base_rows, judge_rows)
    print(f"records after select       : {len(records)}")

    sampled = apply_sampling(records, LOAD_SIZE, CORRECT_SIZE, SEED)
    print(f"records after sampling     : {len(sampled)}")

    split_of = grouped_split(sampled, VALIDATION_SIZE, TEST_SIZE, SEED)
    partitions = {name: [r for r in sampled if split_of[r["task_id"]] == name] for name in SPLIT_NAMES}
    for name in SPLIT_NAMES:
        print(f"{name:11s} rows={len(partitions[name]):6d} tasks={len({r['task_id'] for r in partitions[name]})}")

    # ---- validation against the frozen dump ---------------------------------
    dump = json.loads(DUMP.read_text(encoding="utf-8"))
    ok = True
    for name in SPLIT_NAMES:
        got = partitions[name]
        exp = dump[name]
        if len(got) != len(exp):
            print(f"FAIL {name}: rows {len(got)} != dump {len(exp)}")
            ok = False
            continue
        mismatches = 0
        for i, (g, e) in enumerate(zip(got, exp)):
            if (g["task_id"], g["sha"], sorted(g["levels"])) != (
                e["task_id"],
                e["code_sha"],
                sorted(e["levels"]),
            ):
                mismatches += 1
                if mismatches <= 3:
                    print(f"  {name}[{i}] got={(g['task_id'], g['sha'][:8], sorted(g['levels']))} dump={(e['task_id'], e['code_sha'][:8], sorted(e['levels']))}")
        print(f"{name:11s} row-by-row identical to dump: {mismatches == 0} ({mismatches} mismatches)")
        ok = ok and mismatches == 0

    test = partitions["test"]
    label_counts = Counter(tuple(sorted(r["levels"])) for r in test)
    print(f"test row-level label sets  : {dict(label_counts)}")
    print(f"test distinct (task,sha)   : {len({(r['task_id'], r['sha']) for r in test})}")
    print(f"test distinct candidate key: {len({(r['task_id'], r['sha'], r['generator']) for r in test})}")

    if not ok:
        raise SystemExit("SPLIT REPRODUCTION FAILED - join is provisional")

    with (OUT / "split_map.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["sample_index", "task_id", "candidate_sha", "generator", "expected_levels", "judge_model"])
        for index, r in enumerate(test):
            writer.writerow(
                [index, r["task_id"], r["sha"], r["generator"], "|".join(sorted(r["levels"])), r["judge_model"]]
            )
    print(f"wrote {OUT / 'split_map.csv'}")


if __name__ == "__main__":
    main()
