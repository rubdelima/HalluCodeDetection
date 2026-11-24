"""Remove linhas com geração vazia de um JSONL, para que sejam regeradas.

O servidor Ollama 0.32.14 ignorava `think=False` para o gpt-oss: o modelo
gastava o orçamento de tokens em raciocínio oculto e devolvia conteúdo vazio.
Essas linhas ficaram gravadas como sucesso, então o modo de retomada as
considera concluídas e nunca as refaz.

Este script apaga apenas essas linhas (com backup ao lado do arquivo), para que
a próxima execução da fase as trate como pendentes. Nada mais é alterado.

Uso:
    PYTHONPATH=. uv run python scripts/drop_empty_generations.py \
        --path data/results/evalplus/phase1_temp0/ollama/dataset_base.json \
        --field code --apply
"""

from __future__ import annotations

import argparse
import json
import shutil
import time
from collections import Counter
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", type=Path, required=True)
    parser.add_argument("--field", required=True, help="Campo que contém o código gerado.")
    parser.add_argument("--model-field", default="model")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    rows: list[dict] = []
    dropped: list[dict] = []
    with args.path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if (row.get(args.field) or "").strip():
                rows.append(row)
            else:
                dropped.append(
                    {
                        "task_id": row.get("task_id"),
                        "model": row.get(args.model_field),
                        "benchmark_id": row.get("benchmark_id"),
                    }
                )

    by_model = Counter(item["model"] for item in dropped)
    print(f"arquivo: {args.path}")
    print(f"  linhas antes: {len(rows) + len(dropped)}")
    print(f"  vazias a regerar: {len(dropped)} {dict(by_model)}")
    print(f"  linhas depois: {len(rows)}")

    if not args.apply:
        print("  (dry run; use --apply)")
        for item in dropped[:5]:
            print(f"    {item['task_id']} {item['model']}")
        return

    if not dropped:
        print("  nada a fazer")
        return

    stamp = time.strftime("%Y%m%d-%H%M%S")
    backup = args.path.with_suffix(args.path.suffix + f".bak-empty-{stamp}")
    shutil.copyfile(args.path, backup)
    tmp = args.path.with_suffix(args.path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True) + "\n")
    tmp.replace(args.path)
    print(f"  backup: {backup}")
    print(f"  aplicado: {len(dropped)} linhas removidas para reexecução")


if __name__ == "__main__":
    main()
