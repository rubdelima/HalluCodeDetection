"""Regenera o `static_analysis_summary.csv` a partir do JSONL do Phase 5.

O arquivo de resumo do corpus T=1.0 ficou com apenas uma linha (CrossHair),
porque uma execução parcial posterior sobrescreveu o CSV. O JSONL permaneceu
íntegro com as seis ferramentas, então o resumo é recomputado com exatamente a
mesma regra de `src/static_analysis/run.py`:

* RR/RS (T) consideram apenas as tarefas do conjunto de teste;
* RR/RS (G) consideram todo o corpus;
* Avg T é a média de `elapsed_seconds` das linhas com `status == "ok"`.

Uso:
    PYTHONPATH=. uv run python scripts/rebuild_phase5_summary.py
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

from src.dataset.utils import load_jsonl
from src.static_analysis.tools import tool_specs

SUMMARY_FIELDS = ["Ferramenta", "RR (T)", "RS (T)", "RR (G)", "RS (G)", "Avg T"]

TARGETS = [
    Path("data/results/evalplus/phase5/static_analysis_results.jsonl"),
    Path("data/results/evalplus/phase1_temp0/ollama/phase5/static_analysis_results.jsonl"),
    Path("data/results/evalplus/phase5_raw_original/static_analysis_results.jsonl"),
]


def _recall(rows: list[dict], label: str, test_only: bool) -> float | None:
    selected = [row for row in rows if not test_only or bool(row.get("is_test"))]
    positives = sum(bool(row.get(f"expected_{label}")) for row in selected)
    if positives == 0:
        return None
    true_positives = sum(
        bool(row.get(f"expected_{label}")) and bool(row.get(f"predicted_{label}"))
        for row in selected
    )
    return 100.0 * true_positives / positives


def rebuild(path: Path) -> None:
    if not path.exists():
        print(f"[skip] {path}")
        return
    rows = load_jsonl(path, dict, quiet=True) if path.stat().st_size else []
    by_tool: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        if row.get("status") == "ok":
            by_tool[str(row.get("tool"))].append(row)

    out = path.with_name("static_analysis_summary.csv")
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        for spec in tool_specs():
            tool_rows = by_tool.get(spec.key, [])
            elapsed = sum(float(r.get("elapsed_seconds") or 0.0) for r in tool_rows)
            writer.writerow(
                {
                    "Ferramenta": spec.label,
                    "RR (T)": _recall(tool_rows, "runtime", True),
                    "RS (T)": _recall(tool_rows, "syntax", True),
                    "RR (G)": _recall(tool_rows, "runtime", False),
                    "RS (G)": _recall(tool_rows, "syntax", False),
                    "Avg T": elapsed / len(tool_rows) if tool_rows else None,
                }
            )
    print(f"regravado: {out} ({len(rows)} linhas, {len(by_tool)} ferramentas)")


if __name__ == "__main__":
    for target in TARGETS:
        rebuild(target)
