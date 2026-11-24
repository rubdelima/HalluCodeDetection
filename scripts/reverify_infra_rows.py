"""Re-verifica no corpus as linhas que falharam por defeito do harness.

As seis linhas afetadas têm ``exception_type=None`` e ``failure_stage="runtime"``
porque o subprocesso de verificação morreu — não porque o código do modelo
lançou exceção. Duas causas, ambas corrigidas em ``src/evaluations/classify.py``:

* ``_allclose`` fazia ``float()`` de um inteiro gigante (``OverflowError``) em
  tarefas como ``Mbpp/300``;
* a mensagem de evidência formatava o inteiro com ``{!r}`` e estourava o limite
  de 4300 dígitos do Python 3.11+ (``ValueError``).

Este script reexecuta apenas essas linhas com o harness atual e regrava o
resultado. Sem ele, o corpus continua com rótulos de uma falha nossa.

Uso:
    PYTHONPATH=. uv run python scripts/reverify_infra_rows.py            # dry run
    PYTHONPATH=. uv run python scripts/reverify_infra_rows.py --apply
"""

from __future__ import annotations

import argparse
import json
import shutil
import time
from pathlib import Path

from src.constants import HalluCodeDetectionConfig
from src.dataset.load import load_all_examples
from src.evaluations.classify import run_evalplus_tests

CORPUS = Path("data/results/evalplus/phase1_temp0/ollama/dataset_base.json")
CONFIG = "config_phase1_temp0_ollama.yaml"


def is_harness_failure(row: dict) -> bool:
    """Assinatura gravada quando o verificador falha sem exceção do candidato."""
    return (
        row.get("exception_type") is None
        and row.get("failure_stage") == "runtime"
        and "runtime" in {level["level_name"] for level in row.get("levels", [])}
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--corpus", type=Path, default=CORPUS)
    parser.add_argument("--config", default=CONFIG)
    args = parser.parse_args()

    config = HalluCodeDetectionConfig(args.config)
    examples = load_all_examples(config.dataset_building_config.datasets_base)
    timeout = config.dataset_building_config.tests_timeout

    rows = [json.loads(line) for line in args.corpus.open(encoding="utf-8") if line.strip()]
    targets = [index for index, row in enumerate(rows) if is_harness_failure(row)]
    print(f"linhas com falha de harness: {len(targets)}")
    if not targets:
        return

    fixed = 0
    for index in targets:
        row = rows[index]
        example = examples.get((row["benchmark"], row["benchmark_id"]))
        if example is None:
            print(f"  [skip] exemplo ausente: {row['benchmark']}/{row['benchmark_id']}")
            continue
        result = run_evalplus_tests(row.get("code", ""), example, timeout)
        levels = [level.level_name for level in result.levels]
        print(
            f"  {row.get('task_id'):16s} {row['model']:24s} "
            f"antes=runtime(None)  depois={levels} exc={result.exception_type}"
        )
        rows[index] = {
            **row,
            "levels": [
                {"level_name": level.level_name, "evidences": list(level.evidences)}
                for level in result.levels
            ],
            "tc_ok": result.tc_ok,
            "tc_fail": result.tc_fail,
            "base_passed": result.base_passed,
            "plus_passed": result.plus_passed,
            "exception_type": result.exception_type,
            "failure_stage": result.failure_stage,
        }
        fixed += 1

    print(f"corrigidas: {fixed}/{len(targets)}")
    if not args.apply:
        print("(dry run; use --apply)")
        return

    stamp = time.strftime("%Y%m%d-%H%M%S")
    backup = args.corpus.with_suffix(args.corpus.suffix + f".bak-infra-{stamp}")
    shutil.copyfile(args.corpus, backup)
    tmp = args.corpus.with_suffix(args.corpus.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True) + "\n")
    tmp.replace(args.corpus)
    print(f"backup: {backup}")
    print("corpus regravado")


if __name__ == "__main__":
    main()
