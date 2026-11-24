"""A1.2 - subcategory classification of the 90 `syntax`-labelled records.

Each record is pushed through a ladder of deterministic packaging repairs
(L0 = current pipeline, L1..L5 = one packaging fix each). The first level that
compiles is the *minimal repair* needed for that record, which is what the
subcategory is derived from.

    uv run python sqj/revisao/scripts/a1_02_subcategories.py
"""

from __future__ import annotations

import collections
import csv
import json

from a1_common import (
    OUT,
    REPAIR_LEVELS,
    has_label,
    load_examples,
    load_rows,
    load_test_task_ids,
    repair_ladder,
    write_json,
)

CATEGORY_BY_LEVEL = {
    "L1_defenced": "P1_MARKDOWN_OR_PROSE",
    "L2_first_line_indent": "P2_FIRST_LINE_INDENT",
    "L3_uniform_dedent": "P3_UNIFORM_INDENT_BLOCK",
    "L4_escaped_newlines": "P4_ESCAPED_NEWLINES",
    "L5_last_entry_block": "P5_STRAY_FRAGMENT_BEFORE_ANSWER",
}

# categories whose defect is *packaging* (the raw text never was a Python
# program), as opposed to indentation inside an otherwise emitted program
PACKAGING_CATEGORIES = {
    "P0_EMPTY_GENERATION",
    "P1_MARKDOWN_OR_PROSE",
    "P3_UNIFORM_INDENT_BLOCK",
    "P4_ESCAPED_NEWLINES",
    "P5_STRAY_FRAGMENT_BEFORE_ANSWER",
}

TRUNCATION_MSGS = ("unterminated string literal", "was never closed", "unmatched ')'", "unexpected EOF", "EOF while scanning")


def is_truncation(status: dict, source: str) -> bool:
    if status["ok"] or not status["msg"]:
        return False
    if not any(marker in status["msg"] for marker in TRUNCATION_MSGS):
        return False
    lines = [ln for ln in source.splitlines() if ln.strip()]
    if not lines:
        return False
    return (status["lineno"] or 0) >= len(lines) - 1


def classify(item: dict) -> dict:
    row, example, ladder = item["row"], item["example"], item["ladder"]
    raw = row["code"]
    minimal = ladder["minimal_repair"]
    current = ladder["status"]["L0_current"]

    if not raw.strip():
        category = "P0_EMPTY_GENERATION"
    elif minimal == "L0_current":
        category = "X0_LABEL_NOT_REPRODUCED"
    elif minimal in CATEGORY_BY_LEVEL:
        category = CATEGORY_BY_LEVEL[minimal]
    elif is_truncation(current, ladder["sources"]["L0_current"]):
        category = "M1_TRUNCATED_OUTPUT"
    else:
        category = "M2_PYTHON_GRAMMAR_ERROR"

    return {
        "task_id": row["task_id"],
        "benchmark": row["benchmark"],
        "model": row["model"],
        "category": category,
        "minimal_repair": minimal,
        "err_type": current["type"],
        "err_msg": current["msg"],
        "err_lineno": current["lineno"],
        "offending_line": (current["line"] or "").strip()[:160],
        "fence_layout": ladder["fence_layout"],
        "raw_first_line": (raw.splitlines()[0] if raw.splitlines() else "<empty>")[:120],
        "raw_n_lines": len(raw.splitlines()),
        "is_test": row["task_id"] in item["test_tasks"],
    }


def main() -> None:
    rows = load_rows()
    examples = load_examples()
    test_tasks = load_test_task_ids()

    items = []
    for row in rows:
        if not has_label(row, "syntax"):
            continue
        example = examples[(row["benchmark"], row["benchmark_id"])]
        items.append({
            "row": row,
            "example": example,
            "ladder": repair_ladder(example, row["code"]),
            "test_tasks": test_tasks,
        })

    classified = [classify(item) for item in items]
    counts = collections.Counter(c["category"] for c in classified)
    counts_test = collections.Counter(c["category"] for c in classified if c["is_test"])

    packaging = [c for c in classified if c["category"] in PACKAGING_CATEGORIES]
    packaging_test = [c for c in packaging if c["is_test"]]

    summary = {
        "n_syntax": len(classified),
        "categories": dict(counts),
        "categories_test": dict(counts_test),
        "packaging_total": len(packaging),
        "packaging_test": len(packaging_test),
        "packaging_members": [
            {k: c[k] for k in ("task_id", "model", "category", "is_test")} for c in packaging
        ],
        "by_model": {
            model: dict(collections.Counter(c["category"] for c in classified if c["model"] == model))
            for model in sorted({c["model"] for c in classified})
        },
        "by_benchmark": {
            bench: dict(collections.Counter(c["category"] for c in classified if c["benchmark"] == bench))
            for bench in sorted({c["benchmark"] for c in classified})
        },
        "minimal_repair_counts": dict(collections.Counter(c["minimal_repair"] for c in classified)),
        "ladder_compiles": {
            level: sum(1 for item in items if item["ladder"]["status"][level]["ok"])
            for level in REPAIR_LEVELS
        },
    }
    write_json("a1_subcategories.json", summary)

    tsv = OUT / "a1_syntax_subcategories.tsv"
    with tsv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, delimiter="\t", fieldnames=list(classified[0].keys()))
        writer.writeheader()
        writer.writerows(classified)

    print("== repair ladder: how many of the 90 compile at each level ==")
    for level in REPAIR_LEVELS:
        print(f"  {level:24s} {summary['ladder_compiles'][level]:3d}")

    print("\n== subcategories (all 90 / held-out test 17) ==")
    for category, count in counts.most_common():
        print(f"  {category:32s} {count:3d}   test={counts_test.get(category, 0)}")

    print(f"\npackaging-failure total: {len(packaging)}  (test: {len(packaging_test)})")
    print("\n== the packaging-failure members (candidate '18') ==")
    for member in summary["packaging_members"]:
        print(f"  {'TEST' if member['is_test'] else '    '} {member['task_id']:14s} {member['model']:24s} {member['category']}")

    print("\n== by model ==")
    for model, cats in summary["by_model"].items():
        print(f"  {model:26s} {dict(cats)}")
    print("\n== by benchmark ==")
    for bench, cats in summary["by_benchmark"].items():
        print(f"  {bench:12s} {dict(cats)}")

    print("\n== unrepairable records ==")
    for c in classified:
        if c["category"].startswith("M"):
            print(f"  {c['task_id']:14s} {c['model']:24s} {c['category']:24s} {c['err_type']}: {c['err_msg']} (L{c['err_lineno']})")


if __name__ == "__main__":
    main()
