"""Recompute stored detector predictions from the raw model responses.

Why this exists
---------------
Phase 4 and Phase 7 stored every raw judge response, but two defects in the
extraction layer discarded valid answers before scoring:

1. The JSON extractor only inspected the *first* fenced block. Models that
   quote the analysed code in a ```python block and then answer in a ```json
   block lost the answer (208 rows for qwen2.5-coder:32b in Phase 4).
2. Responses containing invalid JSON escapes, such as LaTeX ``$2^n \\pmod{p}$``,
   failed ``json.loads`` although the payload was otherwise well formed
   (264 rows for google/gemma-4-E2B-it in Phase 4).
3. Models that answered ``{"levels": []}`` to mean "no hallucination" were
   scored as "predicted nothing" instead of ``correct`` (2 110 rows for
   gpt-oss:20b in Phase 4), which made it look as though it had answered only
   40% of the test set.

``src/models/base.py`` now fixes all three. This script applies the fixed
parser to the already-persisted responses, so the correction costs no model
calls and the raw artifacts stay untouched.

Outputs go to ``--output-dir`` (default ``artifacts/reprocessed``); nothing is
overwritten in ``data/results``.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from src.models.base import BaseModelHandler, _normalise_empty_levels
from src.schemas.dataset import JudgeExplanation

LEVELS = ("correct", "functional", "runtime", "syntax")

# Condições que não devem entrar em tabela do artigo. mimo-v2.5 foi aposentado
# pelo provedor (responde `ModelDeprecated`); a condição MiMo é reportada com
# mimo-v2.6-flash, que foi executado para a população completa.
EXCLUDED_MODELS = {"mimo-v2.5"}


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _parse_levels(raw: str) -> tuple[list[str], str]:
    """Return (levels, status) using the production extractor."""
    payload = BaseModelHandler._extract_json_payload(raw) if raw else None
    if payload is None:
        return [], "invalid"
    entries: list[JudgeExplanation] = []
    raw_levels = payload.get("levels")
    if isinstance(raw_levels, list):
        for entry in raw_levels:
            if isinstance(entry, dict) and isinstance(entry.get("level"), str):
                entries.append(
                    JudgeExplanation(
                        level=entry["level"].lower(),
                        explanation=entry.get("explanation")
                        if isinstance(entry.get("explanation"), str)
                        else "",
                    )
                )
    normalised = _normalise_empty_levels(entries, payload)
    if normalised:
        return [entry.level for entry in normalised], "recovered"
    return [], "invalid"


def _dedup(
    rows: list[dict[str, Any]], key: str, model_field: str
) -> dict[tuple[str, Any], dict[str, Any]]:
    """Last row wins, mirroring how a resumed run overwrites a sample.

    The key includes the model: a retry duplicates a sample for one model and
    must not delete that same sample from every other model.
    """
    out: dict[tuple[str, Any], dict[str, Any]] = {}
    for row in rows:
        out[(row[model_field], row[key])] = row
    return out


def _is_correct(expected: list[str], predicted: list[str]) -> bool:
    return bool(predicted) and sorted(expected) == sorted(predicted)


def _metric_block(pairs: list[tuple[list[str], list[str]]]) -> dict[str, float]:
    tp: Counter[str] = Counter()
    fp: Counter[str] = Counter()
    fn: Counter[str] = Counter()
    exact = 0
    for expected, predicted in pairs:
        e, p = set(expected), set(predicted)
        if e == p:
            exact += 1
        for level in LEVELS:
            if level in e and level in p:
                tp[level] += 1
            elif level in p:
                fp[level] += 1
            elif level in e:
                fn[level] += 1
    f1: list[float] = []
    for level in LEVELS:
        denom = 2 * tp[level] + fp[level] + fn[level]
        f1.append(2 * tp[level] / denom if denom else 0.0)
    total = len(pairs)
    return {
        "n": total,
        "accuracy": exact / total if total else 0.0,
        "macro_f1": sum(f1) / len(f1),
        **{f"f1_{level}": f1[i] for i, level in enumerate(LEVELS)},
        **{
            f"precision_{level}": tp[level] / (tp[level] + fp[level])
            if (tp[level] + fp[level])
            else 0.0
            for level in LEVELS
        },
        **{
            f"recall_{level}": tp[level] / (tp[level] + fn[level])
            if (tp[level] + fn[level])
            else 0.0
            for level in LEVELS
        },
    }


def reprocess(
    path: Path,
    key: str,
    expected_field: str,
    model_field: str,
    expected_total: int | None = None,
) -> dict[str, Any]:
    raw_rows = _load_jsonl(path)
    deduped = _dedup(raw_rows, key, model_field)

    per_model: dict[str, list[tuple[list[str], list[str], str]]] = defaultdict(list)
    for row in deduped.values():
        judge = row.get("judge_response") or {}
        raw_text = judge.get("raw_response") if isinstance(judge, dict) else None
        if raw_text is None:
            raw_text = row.get("raw_response") or ""
        stored = list(row.get("predicted_levels") or [])
        if stored:
            parsed, status = stored, "stored"
        else:
            parsed, status = _parse_levels(raw_text)
        per_model[row[model_field]].append(
            (list(row.get(expected_field) or []), parsed, status)
        )

    report: dict[str, Any] = {
        "source": str(path),
        "rows_raw": len(raw_rows),
        "rows_deduped": len(deduped),
        "duplicates_removed": len(raw_rows) - len(deduped),
        "models": {},
    }
    for model, triples in sorted(per_model.items()):
        statuses = Counter(status for _, _, status in triples)
        valid = [(e, p) for e, p, status in triples if p]
        invalid = [(e, p, status) for e, p, status in triples if not p]
        denominator = expected_total or len(triples)
        report["models"][model] = {
            "rows_present": len(triples),
            "rows_expected": denominator,
            "presence": len(triples) / denominator if denominator else 0.0,
            "coverage": len(valid) / len(triples) if triples else 0.0,
            "status": dict(statuses),
            "valid_only": _metric_block(valid),
            # Convention: an invalid answer is scored as "predicted nothing",
            # which is what the original pipeline did. Reported separately so
            # the two policies are never confused.
            "invalid_as_empty": _metric_block([(e, p) for e, p, _ in triples]),
            "invalid_breakdown": {
                "|".join(sorted(e)): count
                for e, count in Counter(
                    tuple(sorted(e)) for e, p, status in invalid if not p
                ).items()
            },
        }
    return report


def _print_report(name: str, report: dict[str, Any]) -> None:
    print("=" * 96)
    print(f"{name}: {report['source']}")
    print(
        f"linhas={report['rows_raw']} unicas={report['rows_deduped']} "
        f"duplicatas_removidas={report['duplicates_removed']}"
    )
    print("=" * 96)
    header = (
        f"{'modelo':46s} {'presenca':>9s} {'validas':>8s} "
        f"{'acc(validas)':>13s} {'acc(inv=vazio)':>15s} {'MF1(val)':>9s}"
    )
    print(header)
    for model, data in sorted(
        report["models"].items(), key=lambda kv: -kv[1]["valid_only"]["accuracy"]
    ):
        if model in EXCLUDED_MODELS:
            continue
        print(
            f"{model:46s} {100 * data['presence']:8.1f}% "
            f"{100 * data['coverage']:7.1f}% "
            f"{100 * data['valid_only']['accuracy']:12.1f}% "
            f"{100 * data['invalid_as_empty']['accuracy']:14.1f}% "
            f"{100 * data['valid_only']['macro_f1']:8.1f}%"
        )
    print()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("artifacts/reprocessed"),
        help="Directory for the JSON reports (default: artifacts/reprocessed).",
    )
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    targets = [
        (
            "phase4",
            Path("data/results/evalplus/evaluation_results.jsonl"),
            "sample_index",
            "expected_levels",
            "model_id",
            3729,
        ),
        (
            "phase7_hosted",
            Path("data/results/evalplus/phase7/classification_with_tools.jsonl"),
            "sample_id",
            "expected_levels",
            "model_id",
            1243,
        ),
        (
            "phase7_local",
            Path(
                "/mnt/ssd/HalluCode/results/phase7_local_tools/"
                "classification_with_tools.jsonl"
            ),
            "sample_id",
            "expected_levels",
            "model_id",
            1243,
        ),
    ]

    for name, path, key, expected_field, model_field, expected_total in targets:
        if not path.exists():
            print(f"[skip] {name}: {path} not found")
            continue
        report = reprocess(path, key, expected_field, model_field, expected_total)
        _print_report(name, report)
        out = args.output_dir / f"{name}_reparsed.json"
        out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[ok] wrote {out}\n")


if __name__ == "__main__":
    main()
