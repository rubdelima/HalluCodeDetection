"""A1.1 - census of the `syntax` label and compile contingency matrices.

Answers audit questions 1, 2, 5 and 6 and writes the per-row evidence table
used by the subcategory analysis.

    uv run python sqj/revisao/scripts/a1_01_census.py
"""

from __future__ import annotations

import collections
import csv
import json

from a1_common import (
    DATASET,
    OUT,
    compile_status,
    count_defs,
    count_entry_point_defs,
    fence_layout,
    first_indent,
    has_label,
    indent_profile,
    load_examples,
    load_rows,
    prose_lines,
    variants,
    write_json,
)


def matrices(rows, variant_names):
    out = {}
    for v in variant_names:
        out[v] = {"both_ok": 0, "raw_ok_rec_bad": 0, "raw_bad_rec_ok": 0, "both_bad": 0}
    return out


def main() -> None:
    rows = load_rows()
    examples = load_examples()
    print(f"dataset: {DATASET}  ({len(rows)} rows)")

    label_counts = collections.Counter()
    for row in rows:
        for name in sorted({lv["level_name"] for lv in row["levels"]}):
            label_counts[name] += 1
    exclusive = collections.Counter(tuple(sorted({lv["level_name"] for lv in row["levels"]})) for row in rows)

    syntax_rows = [r for r in rows if has_label(r, "syntax")]

    # ------------------------------------------------------------------
    # per-row variants over the whole corpus
    # ------------------------------------------------------------------
    per_row = []
    missing_example = []
    for row in rows:
        example = examples.get((row["benchmark"], row["benchmark_id"]))
        if example is None:
            missing_example.append((row["task_id"], row["model"]))
            continue
        v = variants(example, row)
        per_row.append({"row": row, "example": example, "variants": v})

    print(f"records with a benchmark example: {len(per_row)}; missing: {len(missing_example)}")

    variant_names = ["raw_literal", "raw_defenced", "reconstructed", "reconstructed_defenced", "reconstructed_repaired"]
    mat = {name: {"both_ok": 0, "raw_ok_rec_bad": 0, "raw_bad_rec_ok": 0, "both_bad": 0} for name in variant_names}

    for item in per_row:
        row = item["row"]
        v = item["variants"]
        rec_ok = v["reconstructed"]["ok"]
        for name in variant_names:
            raw_ok = v[name]["ok"]
            if name == "reconstructed":
                continue  # diagonal, handled below
            if raw_ok and rec_ok:
                mat[name]["both_ok"] += 1
            elif raw_ok and not rec_ok:
                mat[name]["raw_ok_rec_bad"] += 1
            elif not raw_ok and rec_ok:
                mat[name]["raw_bad_rec_ok"] += 1
            else:
                mat[name]["both_bad"] += 1
        ok = v["reconstructed"]["ok"]
        key = ("reconstructed_ok" if ok else "reconstructed_fail") + "|" + ("label_syntax" if has_label(row, "syntax") else "label_other")
        mat.setdefault(key, 0)
        mat[key] += 1

    # ------------------------------------------------------------------
    # Q2 primary 2x2: literal raw code x reconstructed code, over 6,193
    # ------------------------------------------------------------------
    q2_literal = {"both_compile": 0, "raw_only_compiles": 0, "reconstructed_only_compiles": 0, "neither_compiles": 0}
    q2_literal_of_syntax = {"both_compile": 0, "raw_only_compiles": 0, "reconstructed_only_compiles": 0, "neither_compiles": 0}
    for item in per_row:
        raw_ok = item["variants"]["raw_literal"]["ok"]
        rec_ok = item["variants"]["reconstructed"]["ok"]
        bucket = (
            "both_compile" if raw_ok and rec_ok
            else "raw_only_compiles" if raw_ok
            else "reconstructed_only_compiles" if rec_ok
            else "neither_compiles"
        )
        q2_literal[bucket] += 1
        if has_label(item["row"], "syntax"):
            q2_literal_of_syntax[bucket] += 1

    # ------------------------------------------------------------------
    # Q6 contradictions
    # ------------------------------------------------------------------
    contradictions = {
        "syntax_and_base_passed_true": [],
        "syntax_and_plus_passed_true": [],
        "no_syntax_but_exception_SyntaxError": [],
        "syntax_but_exception_not_syntax_error": [],
        "syntax_but_failure_stage_not_syntax": [],
        "no_syntax_but_failure_stage_syntax": [],
        "syntax_label_but_reconstructed_compiles": [],
        "no_syntax_label_but_reconstructed_fails": [],
    }
    for item in per_row:
        row = item["row"]
        syn = has_label(row, "syntax")
        rec_ok = item["variants"]["reconstructed"]["ok"]
        if syn and row.get("base_passed") is True:
            contradictions["syntax_and_base_passed_true"].append((row["task_id"], row["model"]))
        if syn and row.get("plus_passed") is True:
            contradictions["syntax_and_plus_passed_true"].append((row["task_id"], row["model"]))
        if not syn and row.get("exception_type") == "SyntaxError":
            contradictions["no_syntax_but_exception_SyntaxError"].append((row["task_id"], row["model"], row.get("failure_stage")))
        if syn and row.get("exception_type") not in {"SyntaxError", "IndentationError"}:
            contradictions["syntax_but_exception_not_syntax_error"].append((row["task_id"], row["model"], row.get("exception_type")))
        if syn and row.get("failure_stage") != "syntax":
            contradictions["syntax_but_failure_stage_not_syntax"].append((row["task_id"], row["model"], row.get("failure_stage")))
        if not syn and row.get("failure_stage") == "syntax":
            contradictions["no_syntax_but_failure_stage_syntax"].append((row["task_id"], row["model"]))
        if syn and rec_ok:
            contradictions["syntax_label_but_reconstructed_compiles"].append((row["task_id"], row["model"]))
        if not syn and not rec_ok:
            contradictions["no_syntax_label_but_reconstructed_fails"].append((row["task_id"], row["model"]))

    # ------------------------------------------------------------------
    # Q5: raw does not compile but reconstruction does
    # ------------------------------------------------------------------
    recoveries = [
        item for item in per_row
        if not item["variants"]["raw_literal"]["ok"] and item["variants"]["reconstructed"]["ok"]
    ]

    summary = {
        "n_rows": len(rows),
        "label_counts": dict(label_counts),
        "level_sets": {"+".join(k): v for k, v in exclusive.items()},
        "n_syntax": len(syntax_rows),
        "syntax_by_model": dict(collections.Counter(r["model"] for r in syntax_rows)),
        "syntax_by_benchmark": dict(collections.Counter(r["benchmark"] for r in syntax_rows)),
        "syntax_exception_types": dict(collections.Counter(r.get("exception_type") for r in syntax_rows)),
        "q2_literal_matrix_all": q2_literal,
        "q2_literal_matrix_syntax_only": q2_literal_of_syntax,
        "variant_matrices": {k: v for k, v in mat.items() if isinstance(v, dict) and "both_ok" in v},
        "reconstructed_ok_vs_label": {
            "reconstructed_ok": sum(1 for i in per_row if i["variants"]["reconstructed"]["ok"]),
            "reconstructed_fail": sum(1 for i in per_row if not i["variants"]["reconstructed"]["ok"]),
        },
        "missing_examples": missing_example,
        "contradictions": {k: {"n": len(v), "examples": v[:10]} for k, v in contradictions.items()},
        "q5_recoveries": {
            "n": len(recoveries),
            "by_benchmark": dict(collections.Counter(i["row"]["benchmark"] for i in recoveries)),
            "by_model": dict(collections.Counter(i["row"]["model"] for i in recoveries)),
        },
        "raw_literal_compiles": sum(1 for i in per_row if i["variants"]["raw_literal"]["ok"]),
        "raw_defenced_compiles": sum(1 for i in per_row if i["variants"]["raw_defenced"]["ok"]),
        "raw_repaired_compiles": sum(1 for i in per_row if i["variants"]["reconstructed_repaired"]["ok"]),
        "reconstructed_defenced_compiles": sum(1 for i in per_row if i["variants"]["reconstructed_defenced"]["ok"]),
    }
    write_json("a1_census.json", summary)

    # ------------------------------------------------------------------
    # per-row evidence table for the 90 syntax-labelled records
    # ------------------------------------------------------------------
    tsv_path = OUT / "a1_syntax_rows.tsv"
    with tsv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, delimiter="\t")
        writer.writerow([
            "task_id", "benchmark", "model", "err_type", "err_msg", "err_lineno",
            "offending_line", "fence_layout", "n_defs", "n_entry_defs",
            "min_indent", "first_indent", "rest_min", "raw_literal_ok",
            "raw_defenced_ok", "rec_ok", "rec_defenced_ok", "repaired_ok",
            "sanitize_ok", "sanitize_empty", "prose_hits", "raw_first_line",
            "rec_error_context",
        ])
        for item in per_row:
            row = item["row"]
            if not has_label(row, "syntax"):
                continue
            v = item["variants"]
            prof = indent_profile(row["code"])
            rec = v["reconstructed"]
            ctx = ""
            if not rec["ok"] and rec["lineno"]:
                lines = rec["source"].splitlines()
                lo = max(0, rec["lineno"] - 3)
                hi = min(len(lines), rec["lineno"] + 1)
                ctx = " || ".join(f"{i + 1}:{lines[i]}" for i in range(lo, hi))
            writer.writerow([
                row["task_id"], row["benchmark"], row["model"],
                rec["type"], rec["msg"], rec["lineno"],
                (rec["line"] or "").strip()[:120],
                fence_layout(row["code"]),
                count_defs(row["code"]), count_entry_point_defs(row["code"], item["example"].entry_point),
                prof["min_indent"], prof["first_indent"], prof["rest_min"],
                v["raw_literal"]["ok"], v["raw_defenced"]["ok"], rec["ok"],
                v["reconstructed_defenced"]["ok"], v["reconstructed_repaired"]["ok"],
                v["evalplus_sanitize"]["ok"], v["evalplus_sanitize"]["empty"],
                len(prose_lines(row["code"])),
                row["code"].splitlines()[0][:100] if row["code"].splitlines() else "<empty>",
                ctx[:400],
            ])
    print(f"wrote {tsv_path}")

    # ------------------------------------------------------------------
    # console summary
    # ------------------------------------------------------------------
    print("\n== Q1 labels ==")
    print(json.dumps(dict(label_counts), indent=2))
    print("level sets:", dict(exclusive))
    print("syntax rows:", len(syntax_rows), "| by model:", dict(collections.Counter(r["model"] for r in syntax_rows)))
    print("syntax by benchmark:", dict(collections.Counter(r["benchmark"] for r in syntax_rows)))
    print("syntax exception types:", dict(collections.Counter(r.get("exception_type") for r in syntax_rows)))

    print("\n== Q2 literal raw x reconstructed (all rows) ==")
    print(q2_literal)
    print("== Q2 literal raw x reconstructed (syntax-labelled only) ==")
    print(q2_literal_of_syntax)
    print("\n== variant contingency (rows where X compiles x reconstructed compiles) ==")
    for name in variant_names[:-1]:
        print(f"  {name:26s} {mat[name]}")
    print("  reconstructed vs label:", {k: v for k, v in mat.items() if k.startswith("reconstructed_") and not isinstance(v, dict)})

    print("\n== Q6 contradictions ==")
    for key, vals in contradictions.items():
        print(f"  {key}: {len(vals)}  {vals[:5]}")

    print("\n== Q5 raw fails but reconstruction compiles ==")
    print("  n =", len(recoveries), "| benchmarks:", dict(collections.Counter(i["row"]["benchmark"] for i in recoveries)))

    print("\nraw literal compiles:", summary["raw_literal_compiles"],
          "| raw de-fenced compiles:", summary["raw_defenced_compiles"],
          "| reconstructed compiles:", summary["reconstructed_ok_vs_label"]["reconstructed_ok"],
          "| reconstructed+de-fenced compiles:", summary["reconstructed_defenced_compiles"],
          "| reconstructed+first-line repaired compiles:", summary["raw_repaired_compiles"])

    print("\n== compile failure types, reconstructed (all rows) ==")
    for key, value in collections.Counter(
        f"{i['variants']['reconstructed']['type']}: {i['variants']['reconstructed']['msg']}"
        for i in per_row if not i["variants"]["reconstructed"]["ok"]
    ).most_common():
        print(f"  {value:4d}  {key}")


if __name__ == "__main__":
    main()
