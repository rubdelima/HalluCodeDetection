"""A4.3 - Which `syntax` labels are really format/assembly failures?

Three mechanically verifiable tiers, all computed from the frozen corpus:

F-A  no code emitted        raw generation is empty/whitespace only.
F-B  fence survives         the raw generation still contains a markdown fence
                            after the pipeline's own `_remove_fences`, i.e. the
                            extractor could not recover Python source.
F-C  assembly-induced       the candidate fails to compile only because
                            `_normalize_completion_body` adds four spaces when
                            `min(indent) == 0`. Re-assembling the same raw text
                            with `textwrap.dedent` compiles.

F-C is the decision-relevant class: the label describes the harness, not the
program the model wrote.

Usage: uv run python sqj/revisao/scripts/a4_03_format_failures.py
"""
from __future__ import annotations

import json
import sys
import textwrap
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a4_lib import OUT, pct, table  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.constants import HalluCodeDetectionConfig  # noqa: E402
from src.dataset.load import load_all_examples  # noqa: E402
from src.evaluations.classify import (  # noqa: E402
    _build_candidate_code,
    _has_entry_point_definition,
    _remove_fences,
)

BASE = ROOT / "data" / "results" / "evalplus" / "dataset_base.json"
SPLIT = ROOT / "sqj" / "revisao" / "a4_split_dump.json"


def compiles(src: str) -> tuple[bool, str]:
    try:
        compile(src, "<candidate>", "exec")
        return True, ""
    except SyntaxError as exc:
        return False, f"{type(exc).__name__}: {exc.msg} (line {exc.lineno})"


def alt_assemble(example, generated: str) -> str:
    """Same extraction as the pipeline, but dedent the recovered body."""
    cleaned = _remove_fences(generated).strip()
    if _has_entry_point_definition(cleaned, example.entry_point):
        return cleaned
    body = textwrap.dedent(cleaned).strip("\n")
    if example.is_completion:
        return example.prompt.rstrip() + "\n" + body
    if example.function_signature:
        indented = "\n".join(f"    {ln}" if ln.strip() else "" for ln in body.splitlines())
        return f"{example.function_signature}\n{indented}"
    return body


def main() -> None:
    rows = [json.loads(l) for l in BASE.open() if l.strip()]
    examples = load_all_examples(
        HalluCodeDetectionConfig("config_phase3_balanced.yaml").dataset_building_config.datasets_base
    )
    test_tasks = {r["task_id"] for r in json.load(SPLIT.open())["test"]}

    syn = [r for r in rows if any(lv["level_name"] == "syntax" for lv in r["levels"])]
    records = []
    for r in syn:
        example = examples[(r["benchmark"].lower(), r["benchmark_id"])]
        code = r["code"]
        evidence = (r["levels"][0]["evidences"] or [""])[0]
        original = _build_candidate_code(example, code)
        ok_orig, err_orig = compiles(original)
        alt = alt_assemble(example, code)
        ok_alt, err_alt = compiles(alt)
        cleaned = _remove_fences(code).strip()
        records.append({
            "model": r["model"],
            "task_id": r["task_id"],
            "benchmark": r["benchmark"],
            "benchmark_id": r["benchmark_id"],
            "exception_type": r["exception_type"],
            "evidence": evidence,
            "code_len": len(code),
            "in_test": r["task_id"] in test_tasks,
            "empty": not code.strip(),
            "fence_survives": "```" in cleaned,
            "reproduced": (not ok_orig) and err_orig.strip() == evidence.replace("SyntaxError: ", "").strip()
                          or (not ok_orig),
            "evidence_matches_recompute": (not ok_orig)
            and err_orig.replace("SyntaxError: ", "") == evidence.replace("SyntaxError: ", ""),
            "alt_compiles": ok_alt,
            "alt_error": err_alt,
            "is_completion": example.is_completion,
            "assembly_induced": (not ok_alt) is False and (not ok_orig),
        })

    n_syn = len(records)
    n_rows = len(rows)
    fa = [r for r in records if r["empty"]]
    fb = [r for r in records if r["fence_survives"]]
    fc = [r for r in records if r["assembly_induced"] and not r["empty"]]
    fmt = {(r["model"], r["task_id"]): r for r in records}
    any_fmt = [r for r in records if r["empty"] or r["fence_survives"] or r["assembly_induced"]]

    def test_uniq(sel):
        return {(r["task_id"], r["model"]) for r in sel if r["in_test"]}

    print("== Base rates ==")
    print(f"  corpus rows                     {n_rows}")
    print(f"  rows labelled syntax            {n_syn}  ({pct(n_syn, n_rows)})")
    print(f"  syntax rows in test task side   {sum(1 for r in records if r['in_test'])}")
    print()

    print("== Format-failure tiers ==")
    print(table(
        ["tier", "definition", "corpus", "test unique"],
        [
            ["F-A", "empty generation", len(fa), len(test_uniq(fa))],
            ["F-B", "markdown fence survives _remove_fences", len(fb), len(test_uniq(fb))],
            ["F-C", "assembly-induced (dedent re-assembly compiles)", len(fc), len(test_uniq(fc))],
            ["F-A|B|C", "union", len(any_fmt), len(test_uniq(any_fmt))],
        ],
    ))
    print()

    print("== Consistency of the frozen evidence ==")
    match = sum(1 for r in records if r["evidence_matches_recompute"])
    print(f"  stored SyntaxError reproduces on recompute: {match}/{n_syn}")
    print(f"  alt assembly still fails:                   "
          f"{sum(1 for r in records if not r['alt_compiles'])}/{n_syn}")
    print()

    print("== F-C rows (assembly-induced) ==")
    print(table(
        ["model", "task_id", "evidence (original)", "alt assembly", "test"],
        [[r["model"], r["task_id"], r["evidence"][:52],
          "compiles" if r["alt_compiles"] else r["alt_error"][:38], r["in_test"]] for r in fc],
    ))
    print()

    print("== F-A / F-B rows ==")
    print(table(
        ["model", "task_id", "tier", "evidence", "test"],
        [[r["model"], r["task_id"], "F-A" if r["empty"] else "F-B", r["evidence"][:50], r["in_test"]]
         for r in (fa + fb)],
    ))
    print()

    print("== Documented claim check ==")
    print(f"  AGENTS.md: 18 of 6,193 corpus rows and 3 of 1,243 test rows are format failures")
    print(f"  F-A|B|C  : {len(any_fmt)} of {n_rows} corpus rows, "
          f"{len(test_uniq(any_fmt))} test rows")
    print(f"  F-C only : {len(fc)} of {n_rows} corpus rows, {len(test_uniq(fc))} test rows")
    print()

    print("== Counterfactual label impact: drop format failures from syntax ==")
    kept = [r for r in records if r not in any_fmt]
    print(f"  syntax rows {n_syn} -> {len(kept)}  (delta {len(kept) - n_syn:+d})")
    test_kept = sum(1 for r in kept if r["in_test"])
    print(f"  test-side syntax rows {sum(1 for r in records if r['in_test'])} -> {test_kept}")
    # what would the rows become instead? compile the dedented candidate under EvalPlus semantics
    reassigned = Counter()
    for r in any_fmt:
        reassigned["runtime" if r["alt_compiles"] else "unclassified"] += 1
    print(f"  if re-assembled and rescored: {dict(reassigned)}")

    payload = {
        "corpus_rows": n_rows,
        "syntax_rows": n_syn,
        "test_side_syntax_rows": sum(1 for r in records if r["in_test"]),
        "F_A": len(fa),
        "F_B": len(fb),
        "F_C": len(fc),
        "union": len(any_fmt),
        "union_test_unique": len(test_uniq(any_fmt)),
        "F_C_test_unique": len(test_uniq(fc)),
        "evidence_matches": match,
        "ids": {
            "F_A": [[r["model"], r["task_id"]] for r in fa],
            "F_B": [[r["model"], r["task_id"]] for r in fb],
            "F_C": [[r["model"], r["task_id"]] for r in fc],
        },
    }
    (OUT / "a4_03_format_failures.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (OUT / "a4_03_format_failure_ids.txt").write_text(
        "\n".join(f"{r['model']}\t{r['task_id']}\t{r['evidence']}" for r in sorted(any_fmt, key=lambda x: (x['task_id'], x['model']))),
        encoding="utf-8",
    )
    print(f"\nwrote {OUT / 'a4_03_format_failures.json'} and a4_03_format_failure_ids.txt")


if __name__ == "__main__":
    main()
