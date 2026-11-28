#!/usr/bin/env python
"""Tabela de concordancia entre os tres detectores do grupo B.

Le o relatorio mais recente de cada detector em
`verificadores/.runtime/relatorios/<detector>/` e cruza os flags por chunk.

  python comparar.py [--relatorios <dir>] [--json <saida.json>]
"""
from __future__ import annotations

import argparse
import collections
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent.parent / ".runtime"
DEFAULT_RELATORIOS = RUNTIME / "relatorios"

DETECTORS = ("conpara", "detectorscope", "wavedetect")
SCORE_FIELD = {"conpara": "score", "detectorscope": "p_ai", "wavedetect": "ai_score"}


def latest_reports(relatorios: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for det in DETECTORS:
        folder = relatorios / det
        if not folder.is_dir():
            continue
        files = sorted(folder.glob("*.json"), key=lambda p: p.stat().st_mtime)
        if files:
            out[det] = json.loads(files[-1].read_text(encoding="utf-8"))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--relatorios", default=str(DEFAULT_RELATORIOS))
    parser.add_argument("--json", default=None, help="grava a tabela em JSON")
    args = parser.parse_args()

    reports = latest_reports(Path(args.relatorios))
    if not reports:
        raise SystemExit("nenhum relatorio encontrado")

    chunks: dict[str, dict] = {}
    for det, payload in reports.items():
        for rec in payload["chunks"]:
            entry = chunks.setdefault(rec["id"], {
                "id": rec["id"],
                "section": rec.get("section"),
                "n_chars": rec.get("n_chars"),
                "flags": {},
                "scores": {},
            })
            entry["flags"][det] = bool(rec.get("flag"))
            entry["scores"][det] = float(rec[SCORE_FIELD[det]])

    concordance = collections.Counter(
        sum(1 for det in reports if entry["flags"].get(det)) for entry in chunks.values()
    )

    table = []
    for entry in sorted(chunks.values(), key=lambda e: e["id"]):
        table.append({
            **entry,
            "n_flags": sum(1 for det in reports if entry["flags"].get(det)),
        })

    per_detector = {}
    for det in DETECTORS:
        payload = reports.get(det)
        if not payload:
            continue
        recs = payload["chunks"]
        scores = [float(r[SCORE_FIELD[det]]) for r in recs]
        per_detector[det] = {
            "report": str(Path(args.relatorios) / det),
            "n_chunks": len(recs),
            "n_flags": sum(1 for r in recs if r.get("flag")),
            "flagged_ids": [r["id"] for r in recs if r.get("flag")],
            "score_field": SCORE_FIELD[det],
            "score_mean": round(statistics.fmean(scores), 6),
            "score_median": round(statistics.median(scores), 6),
            "score_max": round(max(scores), 6),
            "score_min": round(min(scores), 6),
            "n_ge_0_5": sum(1 for s in scores if s >= 0.5),
        }

    out = {
        "n_chunks": len(chunks),
        "per_detector": per_detector,
        "concordance": {str(k): v for k, v in sorted(concordance.items())},
        "two_or_more": [row["id"] for row in table if row["n_flags"] >= 2],
        "chunks": table,
    }

    print(json.dumps({k: out[k] for k in (
        "n_chunks", "per_detector", "concordance", "two_or_more")},
        indent=2, ensure_ascii=False))
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"tabela: {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
