"""A4.2 - Reproduce the grouped split and audit independence/duplication.

Confirms: determinism, task-disjointness, rows/tasks per split, the 113 test
tasks, and that Phase-4's 3,729 test rows are 3 judge replicas of 1,243 unique
(benchmark, benchmark_id, model) samples.

Usage: uv run python sqj/revisao/scripts/a4_02_split_repro.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a4_lib import EVALPLUS, OUT, pct, table  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from src.constants import HalluCodeDetectionConfig  # noqa: E402
from src.dataset.judge_dataset import load_hallucination_dataset  # noqa: E402


def sample_id(row: dict) -> str:
    """Identity of one classification request as Phase 4 sees it.

    ``select_records`` drops the generator identity and the judge identity, so
    two rows collapse exactly when task + generated code are equal.
    """
    return f"{row['benchmark']}:{row['benchmark_id']}:{row['code_sha']}"


def build_split(config_name: str = "config_phase3_balanced.yaml"):
    cfg = HalluCodeDetectionConfig(config_name)
    ds = load_hallucination_dataset(cfg, correct_size=1.0)
    out = {}
    for split in ("train", "validation", "test"):
        part = ds[split]
        rows = [
            {
                "benchmark": part[i]["benchmark"],
                "benchmark_id": part[i]["benchmark_id"],
                "code_sha": hashlib.sha1(part[i]["generated_code"].encode("utf-8")).hexdigest()[:12],
                "task_id": part[i]["task_id"],
                "level": part[i]["level"],
                "levels": part[i]["levels"],
            }
            for i in range(len(part))
        ]
        out[split] = rows
    return out


def fingerprint(rows: list[dict]) -> str:
    payload = json.dumps(
        [(r["benchmark"], r["benchmark_id"], r["code_sha"], r["task_id"]) for r in rows],
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def main() -> None:
    first = build_split()
    second = build_split()  # determinism check: same process, fresh rng

    print("== Split sizes (judge-explanation-expanded dataset) ==")
    body = []
    for split in ("train", "validation", "test"):
        rows = first[split]
        tasks = {r["task_id"] for r in rows}
        uniq = {sample_id(r) for r in rows}
        body.append([split, len(rows), len(tasks), len(uniq), round(len(rows) / max(len(uniq), 1), 3),
                     fingerprint(rows)])
    print(table(["split", "rows", "tasks", "unique samples", "rows/sample", "sha16"], body))
    total = sum(len(first[s]) for s in first)
    print(f"\nTOTAL ROWS {total}")

    print("\n== Determinism ==")
    same = all(fingerprint(first[s]) == fingerprint(second[s]) for s in first)
    print(f"  two independent builds byte-identical: {same}")

    print("\n== Task disjointness ==")
    t = {s: {r["task_id"] for r in first[s]} for s in first}
    pairs = [("train", "validation"), ("train", "test"), ("validation", "test")]
    for a, b in pairs:
        print(f"  {a} & {b}: {len(t[a] & t[b])} shared task_ids")
    print(f"  union {len(t['train'] | t['validation'] | t['test'])} tasks "
          f"(expected 563)")
    print(f"  test tasks {len(t['test'])} (expected 113)")

    print("\n== Replica multiplicity ==")
    for split in ("train", "validation", "test"):
        mult = Counter(sample_id(r) for r in first[split])
        print(f"  {split:11s} distinct samples={len(mult):6d}  replica-count histogram={dict(Counter(mult.values()))}")

    print("\n== Label distribution per split (multilabel, judge-replica level) ==")
    body = []
    for split in ("train", "validation", "test"):
        cnt = Counter()
        for r in first[split]:
            cnt.update(r["levels"])
        body.append([split, len(first[split])] + [cnt.get(l, 0) for l in ("correct", "functional", "runtime", "syntax")])
    print(table(["split", "rows", "correct", "functional", "runtime", "syntax"], body))

    print("\n== Unique-sample label distribution per split (dedup replicas) ==")
    body = []
    for split in ("train", "validation", "test"):
        seen = {}
        for r in first[split]:
            seen[sample_id(r)] = r
        cnt = Counter()
        for r in seen.values():
            cnt.update(r["levels"])
        body.append([split, len(seen)] + [cnt.get(l, 0) for l in ("correct", "functional", "runtime", "syntax")])
    print(table(["split", "unique", "correct", "functional", "runtime", "syntax"], body))

    test_unique = {}
    for r in first["test"]:
        test_unique[sample_id(r)] = r
    print(f"\n  test unique (task, code) samples = {len(test_unique)}")
    test_tasks = {r["task_id"] for r in first["test"]}
    print(f"  test tasks = {len(test_tasks)}")
    print(f"  3,729 rows / 3 replicas = {3729 // 3}")

    # Phase-4 persisted rows per model should equal 3,729
    print("\n== Cross-check against persisted Phase-4 / Phase-7 artifacts ==")
    ev = EVALPLUS / "evaluation_results.jsonl"
    per_model = Counter()
    idx = defaultdict(set)
    with ev.open() as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            per_model[row["model_id"]] += 1
            idx[row["model_id"]].add(row["sample_index"])
    print(f"  evaluation_results.jsonl rows={sum(per_model.values())} models={len(per_model)}")
    for m, c in per_model.most_common():
        print(f"    {m:55s} rows={c:5d} distinct sample_index={len(idx[m]):5d}")

    payload = {
        "splits": {s: {"rows": len(first[s]), "tasks": len({r['task_id'] for r in first[s]}),
                       "unique_samples": len({sample_id(r) for r in first[s]})}
                   for s in first},
        "deterministic": same,
        "test_task_count": len(t["test"]),
        "task_overlap": {f"{a}&{b}": len(t[a] & t[b]) for a, b in pairs},
        "persisted_rows_per_model": dict(per_model),
    }
    (OUT / "a4_02_split_repro.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT / 'a4_02_split_repro.json'}")


if __name__ == "__main__":
    main()
