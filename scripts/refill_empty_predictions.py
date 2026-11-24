"""Preenche linhas da Phase 4 que ficaram com predição vazia.

Sintoma: 27 linhas gravadas com ``judge_response.raw_response == ""``,
``thoughts`` vazio e sem ``error``. O mesmo modelo, chamado diretamente nos
mesmos índices de amostra, responde normalmente — logo a resposta vazia é
artefato do caminho em lote, não do modelo nem do prompt.

Este script refaz a classificação dessas linhas usando o handler configurado e
grava o resultado no lugar. Faz backup antes de tocar no arquivo.

Uso:
    PYTHONPATH=. uv run python scripts/refill_empty_predictions.py            # dry run
    PYTHONPATH=. uv run python scripts/refill_empty_predictions.py --apply
"""

from __future__ import annotations

import argparse
import json
import shutil
import time
from collections import Counter
from pathlib import Path

from src.constants import HalluCodeDetectionConfig
from src.dataset.judge_dataset import load_hallucination_dataset
from src.dataset.load import load_all_examples
from src.evaluations.classify import build_candidate_code
from src.models import get_model_handler

EVAL_FILE = Path("data/results/evalplus/evaluation_results.jsonl")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="config_phase3_balanced.yaml")
    parser.add_argument("--base-config", default="config.yaml")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    # O split de avaliação vem do juiz; o registro de modelos, de config.yaml
    # (a config balanceada só declara os fine-tunados).
    split_config = HalluCodeDetectionConfig(args.config)
    model_config = HalluCodeDetectionConfig(args.base_config)
    samples = load_hallucination_dataset(split_config, correct_size=1.0)["test"]
    examples = load_all_examples(split_config.dataset_building_config.datasets_base)
    registry = {model.id: model for model in model_config.evaluation_config.models}
    registry.update({model.id: model for model in split_config.evaluation_config.models})

    rows = [json.loads(line) for line in EVAL_FILE.open(encoding="utf-8") if line.strip()]
    targets = [index for index, row in enumerate(rows) if not row.get("predicted_levels")]
    print(f"linhas com predição vazia: {len(targets)}")
    print(f"por modelo: {dict(Counter(rows[i]['model_id'] for i in targets))}")
    if not targets:
        return

    handlers: dict[str, object] = {}
    fixed = 0
    for index in targets:
        row = rows[index]
        model_id = row["model_id"]
        if model_id not in registry:
            print(f"  [skip] modelo não registrado: {model_id}")
            continue
        handler = handlers.get(model_id)
        if handler is None:
            handler = get_model_handler(registry[model_id])
            handlers[model_id] = handler

        sample = samples[row["sample_index"]]
        example = examples[(sample["benchmark"], sample["benchmark_id"])]
        candidate = build_candidate_code(example, sample.get("code", "") or "")
        response = handler.generate_judge(example.prompt, candidate, 0.0)
        levels = [level.level for level in response.analysis.levels] if response.analysis else []
        predicted = sorted(set(levels))
        print(
            f"  {row['sample_index']:>4} {model_id:46s} "
            f"raw={len(response.raw_response):>4} -> {predicted or 'AINDA VAZIO'}"
        )
        if not predicted:
            continue
        rows[index] = {
            **row,
            "predicted_levels": predicted,
            "correct": predicted == sorted(set(row.get("expected_levels") or [])),
            "judge_response": (
                {
                    "analysis": {
                        "levels": [
                            {"level": level.level, "explanation": level.explanation}
                            for level in response.analysis.levels
                        ]
                    }
                    if response.analysis
                    else None,
                    "raw_response": response.raw_response,
                    "thoughts": response.thoughts,
                }
            ),
        }
        fixed += 1

    for handler in handlers.values():
        try:
            handler.close()
        except Exception:
            pass

    print(f"preenchidas: {fixed}/{len(targets)}")
    if not args.apply:
        print("(dry run; use --apply)")
        return

    stamp = time.strftime("%Y%m%d-%H%M%S")
    backup = EVAL_FILE.with_suffix(EVAL_FILE.suffix + f".bak-refill-{stamp}")
    shutil.copyfile(EVAL_FILE, backup)
    tmp = EVAL_FILE.with_suffix(EVAL_FILE.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True) + "\n")
    tmp.replace(EVAL_FILE)
    print(f"backup: {backup}")
    print("arquivo atualizado")


if __name__ == "__main__":
    main()
