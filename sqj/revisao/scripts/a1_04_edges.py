"""A1.4 - edge cases of build_candidate_code over the whole corpus.

Quantifies the branches of `_build_candidate_code` (entry-point found, completion
splice, signature splice), markdown handling, multiple code blocks, encoding
hazards, and whether the splice can *mask* a real syntax error.

    uv run python sqj/revisao/scripts/a1_04_edges.py
"""

from __future__ import annotations

import collections
import re

from a1_common import (
    compile_status,
    extract_fenced_blocks,
    fence_layout,
    has_label,
    load_examples,
    load_rows,
    prose_lines,
    reconstruct,
    write_json,
)

ENTRY_RE = re.compile(r"^\s*def\s+{name}\s*\(")


def branch(example, code: str) -> str:
    """Which branch of _build_candidate_code is taken."""
    from src.evaluations.classify import _has_entry_point_definition, _remove_fences

    cleaned = _remove_fences(code).strip()
    if _has_entry_point_definition(cleaned, example.entry_point):
        return "entry_point_verbatim"
    if example.is_completion:
        return "completion_splice"
    if example.function_signature:
        return "signature_splice"
    return "raw_fallback"


def main() -> None:
    rows = load_rows()
    examples = load_examples()

    counts = collections.Counter()
    branch_fail = collections.Counter()
    branch_total = collections.Counter()
    multiple_blocks = collections.Counter()
    raw_error_types_for_recovered = collections.Counter()
    masked = []
    null_bytes = []
    empty_rows = []
    stripped_equivalence = 0
    literal_escaped = []

    for row in rows:
        example = examples[(row["benchmark"], row["benchmark_id"])]
        code = row["code"]
        rec = reconstruct(example, code)
        rec_ok = compile_status(rec)["ok"]
        br = branch(example, code)
        branch_total[br] += 1
        if not rec_ok:
            branch_fail[br] += 1

        if "\x00" in code:
            null_bytes.append((row["task_id"], row["model"]))

        de_fenced, preamble = extract_fenced_blocks(code)
        n_blocks = max(1, code.count("```") // 2) if "```" in code else 0
        if n_blocks >= 2:
            multiple_blocks[("syntax" if has_label(row, "syntax") else "other", n_blocks)] += 1

        if "\\n" in code:
            literal_escaped.append((row["task_id"], row["model"], row["benchmark"]))

        raw_status = compile_status(de_fenced)
        if not raw_status["ok"] and rec_ok:
            raw_error_types_for_recovered[raw_status["type"] + ": " + str(raw_status["msg"]).split("(")[0].strip()] += 1
            # Could the splice hide a non-indentation grammar error? Only errors
            # that disappear by adding a function header are legitimate.
            benign = (
                raw_status["type"] == "IndentationError"
                or "outside function" in str(raw_status["msg"])
                or "return" in str(raw_status["msg"])
            )
            if not benign:
                masked.append({
                    "task_id": row["task_id"],
                    "model": row["model"],
                    "raw_error": f"{raw_status['type']}: {raw_status['msg']}",
                    "label": sorted(has_label(row, "syntax") and {"syntax"} or {lv["level_name"] for lv in row["levels"]}),
                })

        if not code.strip():
            empty_rows.append({
                "task_id": row["task_id"],
                "model": row["model"],
                "benchmark": row["benchmark"],
                "labels": [lv["level_name"] for lv in row["levels"]],
                "reconstructed_compiles": rec_ok,
                "branch": br,
            })

        counts["prose_hits"] += bool(prose_lines(code))
        counts["fence"] += "```" in code
        counts["fence_prose_before"] += fence_layout(code) == "prose_before_fence"

        if code.strip() == rec.strip():
            stripped_equivalence += 1

    # rows where the entry-point branch was taken but the result does not compile
    entry_branch_failures = []
    for row in rows:
        example = examples[(row["benchmark"], row["benchmark_id"])]
        if branch(example, row["code"]) != "entry_point_verbatim":
            continue
        rec = reconstruct(example, row["code"])
        st = compile_status(rec)
        if not st["ok"]:
            entry_branch_failures.append({
                "task_id": row["task_id"],
                "model": row["model"],
                "benchmark": row["benchmark"],
                "label_syntax": has_label(row, "syntax"),
                "error": f"{st['type']}: {st['msg']}",
                "n_entry_defs": len(re.findall(rf"^\s*def\s+{re.escape(example.entry_point)}\s*\(", row["code"], re.MULTILINE)),
            })

    summary = {
        "branch_total": dict(branch_total),
        "branch_fail": dict(branch_fail),
        "fences": counts["fence"],
        "fence_prose_before": counts["fence_prose_before"],
        "prose_hits": counts["prose_hits"],
        "multiple_blocks": {f"{k[0]}_blocks_{k[1]}": v for k, v in multiple_blocks.items()},
        "recovered_raw_error_types": dict(raw_error_types_for_recovered),
        "masked_errors": masked[:20],
        "n_masked": len(masked),
        "null_bytes": null_bytes,
        "literal_backslash_n": {"n": len(literal_escaped), "members": literal_escaped},
        "empty_rows": {"n": len(empty_rows), "members": empty_rows},
        "reconstruction_equals_raw": stripped_equivalence,
        "entry_branch_failures": entry_branch_failures,
    }
    write_json("a1_edges.json", summary)

    print("== which branch of _build_candidate_code is taken (6,193 rows) ==")
    for br, total in branch_total.most_common():
        print(f"  {br:22s} total={total:5d}  fails_compile={branch_fail[br]:3d}")
    print(f"\nfences present: {counts['fence']} | prose before fence: {counts['fence_prose_before']} | prose-like lines: {counts['prose_hits']}")
    print(f"reconstruction identical to raw (stripped): {stripped_equivalence}")
    print(f"\nmultiple fenced blocks: {dict(multiple_blocks)}")
    print(f"\nliteral backslash-n in output: {len(literal_escaped)} -> {literal_escaped}")
    print(f"null bytes: {null_bytes}")
    print(f"\nempty generations: {len(empty_rows)}")
    for e in empty_rows:
        print(f"  {e['task_id']:14s} {e['model']:24s} {e['benchmark']:10s} labels={e['labels']} rec_compiles={e['reconstructed_compiles']} branch={e['branch']}")

    print("\n== rows where de-fenced raw fails but the reconstruction compiles ==")
    for err, n in raw_error_types_for_recovered.most_common():
        print(f"  {n:5d}  {err}")
    print(f"  potentially masked non-indentation errors: {len(masked)}")
    for m in masked[:10]:
        print(f"    {m}")

    print("\n== entry-point branch taken but result does not compile ==")
    for e in entry_branch_failures:
        print(f"  {e['task_id']:14s} {e['model']:24s} label_syntax={e['label_syntax']} n_entry_defs={e['n_entry_defs']} {e['error']}")


if __name__ == "__main__":
    main()
