#!/usr/bin/env python
"""A2 - Análises de decomposição: que classe de erro cada ferramenta cobre.

Produz:
  out/breakdown_exception.csv   recall por (exception_type x ferramenta), G e T
  out/unique_tp.csv             TP exclusivos de cada ferramenta (valor marginal)
  out/breakdown.md              tabelas markdown

Motivação: "recall baixo" pode significar (a) a ferramenta não vê a classe de
erro ou (b) a classe é invisível estaticamente. Separar por `exception_type`
responde qual dos dois, e é o argumento que a revisão metodológica precisa.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import a2_metrics as M

OUT = M.OUT


def main() -> int:
    corpus = M.load_corpus()
    predictions: dict[str, dict[str, tuple[bool, bool]]] = {}
    for path in sorted(M.TOOLS_DIR.glob("*.jsonl")):
        tool = path.stem
        if tool not in M.CLASSIFIERS:
            continue
        classifier = M.CLASSIFIERS[tool][0]
        data = M.load_tool(path)
        predictions[tool] = {
            sample_id: classifier(row.get("kinds", []), row.get("codes", []))
            for sample_id, row in data.items()
        }

    # ---------------- recall por tipo de exceção ----------------
    rows: list[dict] = []
    for population, select in (("G (todas)", lambda r: True), ("T (teste)", lambda r: r["is_test"])):
        by_exc: dict[str, list[str]] = defaultdict(list)
        for sample_id, rec in corpus.items():
            if not select(rec) or not rec["expected_runtime"]:
                continue
            by_exc[rec["exception_type"] or "desconhecido"].append(sample_id)
        for exc, ids in sorted(by_exc.items(), key=lambda kv: -len(kv[1])):
            row = {"population": population, "exception_type": exc, "n": len(ids)}
            for tool, preds in predictions.items():
                row[tool] = sum(1 for sid in ids if preds.get(sid, (False, False))[0])
            for tool, by_sample in M.load_baseline().items():
                row[f"phase5:{tool}"] = sum(
                    1 for sid in ids if bool(by_sample.get(sid, {}).get("predicted_runtime"))
                )
            rows.append(row)

    tools = [t for t in M.CLASSIFIERS if t in predictions]
    baseline = list(M.load_baseline())
    columns = ["population", "exception_type", "n"] + tools + [f"phase5:{t}" for t in baseline]
    with (OUT / "breakdown_exception.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    # ---------------- valor marginal: TP exclusivo ----------------
    positive_ids = [sid for sid, rec in corpus.items() if rec["expected_runtime"]]
    unique_rows: list[dict] = []
    for tool, preds in predictions.items():
        tp_ids = [sid for sid in positive_ids if preds.get(sid, (False, False))[0]]
        unique = [
            sid for sid in tp_ids
            if not any(
                other != tool and predictions[other].get(sid, (False, False))[0]
                for other in predictions
            )
        ]
        unique_rows.append({
            "tool": tool,
            "tp": len(tp_ids),
            "unique_tp": len(unique),
            "unique_examples": ";".join(unique[:5]),
        })
    unique_rows.sort(key=lambda r: -r["unique_tp"])
    with (OUT / "unique_tp.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["tool", "tp", "unique_tp", "unique_examples"])
        writer.writeheader()
        writer.writerows(unique_rows)

    # ---------------- markdown ----------------
    lines: list[str] = []
    for population in ("G (todas)", "T (teste)"):
        subset = [r for r in rows if r["population"] == population]
        header = "| Tipo de exceção | n | " + " | ".join(
            t.replace("_", " ") for t in ["compile", "pyright_error", "pylint_all_errors", "mypy", "ast_all"]
        ) + " |"
        lines.append(f"### {population}: casos detectados por tipo de exceção (recall, contagem)\n")
        lines.append(header)
        lines.append("|---" * (3 + 5) + "|")
        for row in subset:
            cells = []
            for tool in ["compile", "pyright_error", "pylint_all_errors", "mypy", "ast_all"]:
                n, hits = row["n"], row.get(tool, 0)
                cells.append(f"{hits}/{n}")
            lines.append(f"| {row['exception_type']} | {row['n']} | " + " | ".join(cells) + " |")
        lines.append("")
    (OUT / "breakdown.md").write_text("\n".join(lines), encoding="utf-8")

    print(f"[breakdown] {len(rows)} linhas; exceções: {Counter(r['exception_type'] for r in rows if r['population'].startswith('G'))}")
    print("[breakdown] valor marginal:", [(r['tool'], r['tp'], r['unique_tp']) for r in unique_rows[:6]])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
