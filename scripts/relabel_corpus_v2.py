"""Aplica a taxonomia v2 a um corpus de Phase 1 já persistido.

Lê o ``dataset_base.json`` (JSONL), reconstrói o código com
``build_candidate_code`` para decidir compilação e escreve uma linha por
amostra com ``label_v2``. Não altera o corpus original e não chama modelos.

Uso:
    PYTHONPATH=. uv run python scripts/relabel_corpus_v2.py \
        --input data/results/evalplus/phase1_temp0/ollama/dataset_base.json \
        --config config_phase1_temp0_ollama.yaml \
        --output artifacts/taxonomy/phase1_temp0_v2.jsonl
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from src.constants import HalluCodeDetectionConfig
from src.dataset.load import load_all_examples
from src.dataset.taxonomy import V2_LABELS, classify_outcome
from src.evaluations.classify import build_candidate_code


def _compiles(source: str) -> bool:
    try:
        compile(source, "<candidate>", "exec")
    except SyntaxError:
        return False
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config", default="config_phase1_temp0_ollama.yaml")
    args = parser.parse_args()

    config = HalluCodeDetectionConfig(args.config)
    examples = load_all_examples(config.dataset_building_config.datasets_base)

    rows = [json.loads(line) for line in args.input.open(encoding="utf-8") if line.strip()]
    args.output.parent.mkdir(parents=True, exist_ok=True)

    totals: Counter[str] = Counter()
    by_model: dict[str, Counter[str]] = defaultdict(Counter)
    mixed = 0

    with args.output.open("w", encoding="utf-8") as handle:
        for row in rows:
            example = examples.get((row["benchmark"], row["benchmark_id"]))
            levels = {level["level_name"] for level in row.get("levels", [])}
            compiles = None
            if example is not None and (row.get("code") or "").strip():
                compiles = _compiles(build_candidate_code(example, row["code"]))
            outcome = classify_outcome(
                levels=levels,
                exception_type=row.get("exception_type"),
                failure_stage=row.get("failure_stage"),
                code=row.get("code", ""),
                compiles=compiles,
            )
            totals[outcome.label] += 1
            by_model[row["model"]][outcome.label] += 1
            mixed += int(outcome.mixed_runtime_functional)
            handle.write(
                json.dumps(
                    {
                        "benchmark": row["benchmark"],
                        "benchmark_id": row["benchmark_id"],
                        "task_id": row.get("task_id"),
                        "model": row["model"],
                        "label_v1": sorted(levels),
                        "label_v2": outcome.label,
                        "mixed_runtime_functional": outcome.mixed_runtime_functional,
                        "evidence_v2": outcome.evidence,
                        "exception_type": row.get("exception_type"),
                        "failure_stage": row.get("failure_stage"),
                    },
                    ensure_ascii=True,
                )
                + "\n"
            )

    print(f"linhas: {len(rows)}")
    print("distribuição v2:")
    for label in V2_LABELS:
        count = totals.get(label, 0)
        print(f"  {label:22s} {count:5d}  {100 * count / max(len(rows), 1):5.1f}%")
    print(f"  (coocorrência runtime+functional preservada: {mixed})")
    print("\npor modelo:")
    header = "  " + "modelo".ljust(30) + "".join(label[:9].rjust(11) for label in V2_LABELS)
    print(header)
    for model in sorted(by_model):
        counts = by_model[model]
        total = sum(counts.values())
        line = "  " + model.ljust(30)
        for label in V2_LABELS:
            line += f"{100 * counts.get(label, 0) / total:10.1f}%"
        print(line)
    print(f"\nsaída: {args.output}")


if __name__ == "__main__":
    main()
