"""A1.3 - does the Phase-5 `compile` tool reproduce the Phase-1 `syntax` label?

Compares the two persisted Phase-5 artifacts against a fresh compile of the
current reconstruction, over the same 6,193 records.

    uv run python sqj/revisao/scripts/a1_03_phase5_crosscheck.py
"""

from __future__ import annotations

import collections
import json

from a1_common import (
    ROOT,
    compile_status,
    has_label,
    load_examples,
    load_rows,
    reconstruct,
    write_json,
)

ARTIFACTS = {
    "phase5_raw_original": ROOT / "data/results/evalplus/phase5_raw_original/static_analysis_results.jsonl",
    "phase5_current": ROOT / "data/results/evalplus/phase5/static_analysis_results.jsonl",
}


def confusion(rows, key_expected="expected_syntax", key_pred="predicted_syntax"):
    tp = sum(1 for r in rows if r[key_expected] and r[key_pred])
    fp = sum(1 for r in rows if not r[key_expected] and r[key_pred])
    fn = sum(1 for r in rows if r[key_expected] and not r[key_pred])
    tn = sum(1 for r in rows if not r[key_expected] and not r[key_pred])
    total_pos = tp + fn
    return {
        "n": len(rows),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "expected": total_pos,
        "predicted": tp + fp,
        "recall": (tp / total_pos) if total_pos else None,
        "precision": (tp / (tp + fp)) if (tp + fp) else None,
    }


def main() -> None:
    rows = load_rows()
    examples = load_examples()

    corpus = {}
    for row in rows:
        example = examples[(row["benchmark"], row["benchmark_id"])]
        rec = reconstruct(example, row["code"])
        corpus[(row["task_id"], row["model"])] = {
            "label_syntax": has_label(row, "syntax"),
            "raw_compiles": compile_status(row["code"])["ok"],
            "reconstructed_compiles": compile_status(rec)["ok"],
            "is_test": None,
        }

    summary = {"corpus_syntax": sum(1 for v in corpus.values() if v["label_syntax"]), "artifacts": {}}

    for name, path in ARTIFACTS.items():
        results = [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]
        tools = collections.Counter(r["tool"] for r in results)
        compile_rows = [r for r in results if r["tool"] == "compile"]
        conf = confusion(compile_rows)

        # hypothesis: the original artifact compiled the RAW generation, not the
        # reconstructed source. Test it row by row.
        agree_raw = 0
        agree_rec = 0
        disagree = []
        for r in compile_rows:
            key = (r["task_id"], r["sample_id"].split(":", 2)[-1])
            info = corpus.get(key)
            if info is None:
                disagree.append({"sample": r["sample_id"], "why": "not in corpus"})
                continue
            if bool(r["predicted_syntax"]) == (not info["raw_compiles"]):
                agree_raw += 1
            if bool(r["predicted_syntax"]) == (not info["reconstructed_compiles"]):
                agree_rec += 1
            if bool(r["predicted_syntax"]) != (not info["reconstructed_compiles"]):
                disagree.append({
                    "task_id": r["task_id"],
                    "model": key[1],
                    "predicted": bool(r["predicted_syntax"]),
                    "raw_compiles": info["raw_compiles"],
                    "reconstructed_compiles": info["reconstructed_compiles"],
                    "label_syntax": info["label_syntax"],
                    "status": r["status"],
                    "diagnostics": (r.get("diagnostics") or [])[:1],
                })

        summary["artifacts"][name] = {
            "path": str(path.relative_to(ROOT)),
            "n_rows": len(results),
            "tools": dict(tools),
            "compile": conf,
            "agrees_with_raw_compile": agree_raw,
            "agrees_with_reconstructed_compile": agree_rec,
            "n_compile_rows": len(compile_rows),
            "disagreements_with_current_reconstruction": disagree[:20],
            "n_disagreements": len(disagree),
            "compile_scaling": {
                "n_rows": len(rows),
                "n_raw_literal_compiles": sum(1 for v in corpus.values() if v["raw_compiles"]),
                "n_reconstructed_compiles": sum(1 for v in corpus.values() if v["reconstructed_compiles"]),
                "predicted_syntax": conf["predicted"],
                "raw_literal_fails": len(rows) - sum(1 for v in corpus.values() if v["raw_compiles"]),
            },
        }

        print(f"\n== {name} ==")
        print(f"  rows {len(results)} | tools {dict(tools)}")
        print(f"  compile rows {len(compile_rows)} | expected {conf['expected']} predicted {conf['predicted']}")
        print(f"  TP {conf['tp']} FP {conf['fp']} FN {conf['fn']} TN {conf['tn']}")
        print(f"  recall {conf['recall']} precision {conf['precision']}")
        print(f"  agreement with raw-literal compile: {agree_raw}/{len(compile_rows)}")
        print(f"  agreement with current reconstruction: {agree_rec}/{len(compile_rows)}")
        print(f"  predicted syntax vs (6,193 - raw literal compiles): {conf['predicted']} vs {len(rows) - sum(1 for v in corpus.values() if v['raw_compiles'])}")

    # test-split account, reused by the report
    summary["compile_expected_in_phase5"] = {
        name: data["compile"]["expected"] for name, data in summary["artifacts"].items()
    }
    write_json("a1_phase5_crosscheck.json", summary)

    print("\n== disagreements with current reconstruction (first 10 per artifact) ==")
    for name, data in summary["artifacts"].items():
        print(f"  {name}: {data['n_disagreements']}")
        for d in data["disagreements_with_current_reconstruction"][:10]:
            print(f"    {d}")


if __name__ == "__main__":
    main()
