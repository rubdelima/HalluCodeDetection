"""Re-verify a Phase-1 corpus with the current extraction and EvalPlus runner.

The extraction of generated code changed (see ``src/evaluations/extraction.py``):
the old routine only stripped a fence that sat on the first and last line, so a
short preamble or a trailing remark leaked into the program and produced
``syntax`` and ``runtime`` labels that belong to the harness, not to the model.

Because the same extractor feeds Phase 4, Phase 5, Phase 6 and Phase 7, the
whole corpus has to be re-judged under one condition. This script replays every
stored generation through the current ``build_candidate_code`` and
``run_evalplus_tests`` and writes a per-row comparison. The source corpus is
never modified.

Output columns per row: task, model, old labels, new labels, whether the
candidate source changed, and the size of that change.

Usage
-----
    PYTHONPATH=. uv run python scripts/reverify_phase1_corpus.py \
        --input data/results/evalplus/phase1_temp0/ollama/dataset_base.json \
        --output artifacts/reverified/phase1_temp0_ollama.jsonl \
        --workers 8
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from src.constants import HalluCodeDetectionConfig
from src.dataset.load import load_all_examples
from src.evaluations.classify import build_candidate_code, run_evalplus_tests

_EXAMPLES: dict[tuple[str, int], Any] = {}
_TIMEOUT = 30


def _init_worker(config_path: str) -> None:
    global _EXAMPLES, _TIMEOUT
    config = HalluCodeDetectionConfig(config_path)
    building = config.dataset_building_config
    _EXAMPLES = load_all_examples(building.datasets_base)
    _TIMEOUT = building.tests_timeout


def _job(row: dict[str, Any]) -> dict[str, Any]:
    example = _EXAMPLES.get((row["benchmark"], row["benchmark_id"]))
    if example is None:
        return {**row, "new_levels": [], "new_tc_ok": 0, "new_tc_fail": 0, "error": "example_not_found"}
    generated = row.get("code", "")
    candidate = build_candidate_code(example, generated)
    result = run_evalplus_tests(generated, example, _TIMEOUT)
    old_levels = sorted(level["level_name"] for level in row.get("levels", []))
    new_levels = sorted(level.level_name for level in result.levels)
    return {
        "benchmark": row["benchmark"],
        "benchmark_id": row["benchmark_id"],
        "task_id": row.get("task_id"),
        "model": row["model"],
        "old_levels": old_levels,
        "new_levels": new_levels,
        "changed": old_levels != new_levels,
        "candidate_chars": len(candidate),
        "generated_chars": len(generated),
        "new_tc_ok": result.tc_ok,
        "new_tc_fail": result.tc_fail,
        "new_exception_type": result.exception_type,
        "new_failure_stage": result.failure_stage,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config", default="config_phase1_temp0_ollama.yaml")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    rows = [json.loads(line) for line in args.input.open(encoding="utf-8") if line.strip()]
    args.output.parent.mkdir(parents=True, exist_ok=True)

    stats: Counter[str] = Counter()
    transitions: Counter[str] = Counter()
    with args.output.open("w", encoding="utf-8") as handle:
        with ProcessPoolExecutor(
            max_workers=args.workers, initializer=_init_worker, initargs=(args.config,)
        ) as pool:
            futures = [pool.submit(_job, row) for row in rows]
            for index, future in enumerate(as_completed(futures), start=1):
                result = future.result()
                handle.write(json.dumps(result, ensure_ascii=True) + "\n")
                old = "+".join(result["old_levels"]) or "empty"
                new = "+".join(result["new_levels"]) or "empty"
                stats["total"] += 1
                if result["changed"]:
                    stats["changed"] += 1
                    transitions[f"{old} -> {new}"] += 1
                if index % 500 == 0:
                    print(f"  {index}/{len(rows)} processed ({stats['changed']} changed)")

    print("\nresumo")
    print(f"  linhas: {stats['total']}")
    print(f"  rotulo alterado: {stats['changed']}")
    for transition, count in transitions.most_common(20):
        print(f"    {transition}: {count}")
    print(f"  saída: {args.output}")


if __name__ == "__main__":
    main()
