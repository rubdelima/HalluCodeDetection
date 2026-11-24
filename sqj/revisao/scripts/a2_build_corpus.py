#!/usr/bin/env python
"""A2 - Reconstrói o corpus do Phase 5 para medir ferramentas estáticas.

Este script NÃO modifica `src/`. Ele apenas importa o código do repositório
(`build_candidate_code`, `load_all_examples`, `load_hallucination_dataset`) e
materializa, em `sqj/revisao/out/`:

  - `code/<idx>.py`  : o código completo que o harness do EvalPlus executou,
                       reconstruído exatamente como `src/static_analysis/run.py`.
  - `corpus.jsonl`   : metadados por amostra (sample_id, task_id, labels de
                       execução, is_test, sha256, nº de linhas, etc.).

Uso (venv do repositório, porque importa `src`):
    uv run python sqj/revisao/scripts/a2_build_corpus.py

Determinismo: a ordem de saída segue a ordem de `dataset_base.json`, filtrada
pelo dicionário de amostras únicas (mesma semântica de `_load_samples`).
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from src.constants import HalluCodeDetectionConfig  # noqa: E402
from src.dataset.judge_dataset import load_hallucination_dataset  # noqa: E402
from src.dataset.load import load_all_examples  # noqa: E402
from src.dataset.utils import load_jsonl  # noqa: E402
from src.evaluations.classify import build_candidate_code  # noqa: E402
from src.schemas.dataset import BaseResultRow  # noqa: E402

CONFIG = "config_phase3_balanced.yaml"
OUT_DIR = REPO_ROOT / "sqj" / "revisao" / "out"
CODE_DIR = OUT_DIR / "code"


def main() -> int:
    config = HalluCodeDetectionConfig(str(REPO_ROOT / CONFIG))
    base_path = Path(config.dataset_building_config.results_dir) / "dataset_base.json"
    if not base_path.is_file():
        raise SystemExit(f"dataset_base.json ausente: {base_path}")
    base_rows = load_jsonl(base_path, BaseResultRow)
    print(f"[corpus] {len(base_rows)} linhas de {base_path}")

    # Mesma atribuição train/val/test do experimento Phase-4 balanceado.
    split = load_hallucination_dataset(config, correct_size=1.0)
    test_task_ids = {str(row["task_id"]) for row in split["test"]}
    print(f"[corpus] {len(test_task_ids)} task_ids no lado de teste")

    examples = load_all_examples(config.dataset_building_config.datasets_base)
    print(f"[corpus] {len(examples)} exemplos EvalPlus carregados")

    CODE_DIR.mkdir(parents=True, exist_ok=True)
    for stale in CODE_DIR.glob("*.py"):
        stale.unlink()

    seen: dict[str, dict[str, object]] = {}
    sources: dict[str, str] = {}
    for row in base_rows:
        sample_id = f"{row.benchmark}:{row.benchmark_id}:{row.model}"
        if sample_id in seen:
            continue
        task_id = row.task_id or f"{row.benchmark}/{row.benchmark_id}"
        example = examples.get((row.benchmark, row.benchmark_id))
        source = build_candidate_code(example, row.code) if example is not None else row.code
        levels = frozenset(level.level_name for level in row.levels)
        sources[sample_id] = source
        seen[sample_id] = {
            "sample_id": sample_id,
            "task_id": task_id,
            "benchmark": row.benchmark,
            "benchmark_id": row.benchmark_id,
            "model": row.model,
            "levels": sorted(levels),
            "expected_runtime": "runtime" in levels,
            "expected_syntax": "syntax" in levels,
            "expected_correct": "correct" in levels,
            "expected_functional": "functional" in levels,
            "exception_type": row.exception_type,
            "failure_stage": row.failure_stage,
            "is_test": task_id in test_task_ids,
            "entry_point": getattr(example, "entry_point", None),
            "n_lines": source.count("\n") + 1,
            "code_chars": len(source),
            "code_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
        }

    corpus_path = OUT_DIR / "corpus.jsonl"
    with corpus_path.open("w", encoding="utf-8") as handle:
        for idx, record in enumerate(seen.values()):
            record["idx"] = idx
            record["path"] = f"code/{idx}.py"
            (CODE_DIR / f"{idx}.py").write_text(sources[record["sample_id"]], encoding="utf-8")
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"[corpus] escreveu {len(seen)} amostras em {corpus_path}")
    print(f"[corpus] código em {CODE_DIR}")
    test = sum(1 for r in seen.values() if r["is_test"])
    runtime = sum(1 for r in seen.values() if r["expected_runtime"])
    syntax = sum(1 for r in seen.values() if r["expected_syntax"])
    test_runtime = sum(1 for r in seen.values() if r["is_test"] and r["expected_runtime"])
    test_syntax = sum(1 for r in seen.values() if r["is_test"] and r["expected_syntax"])
    print(
        f"[corpus] runtime={runtime} syntax={syntax} test={test} "
        f"runtime(test)={test_runtime} syntax(test)={test_syntax}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
