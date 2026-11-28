"""Static tools against execution-derived Syntax and Runtime references.

Six tools are scored separately on two required populations: ``T`` (the 1,243
held-out test candidates) and ``G`` (all 6,193 unique generated programs).
The frozen E02 scripts never pooled G, so the ``corpus`` (non-test, 4,950)
stratum is reported too and must not be mistaken for G.  A row whose status is
not ``ok`` is kept as its own ``not_run`` state: it is a non-alert for recall
and is counted separately, never treated as a clean result.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict

from analysis import bootstrap, cohorts, export, inputs

TOOLS = {"compile": "syntax", "pyright": "runtime", "ruff": "runtime", "pylint": "runtime",
         "semgrep": "runtime", "crosshair": "runtime"}
PYRIGHT_GROUPS = {
    "reportUndefinedVariable": "name_binding", "reportUnboundVariable": "name_binding",
    "reportPossiblyUnboundVariable": "name_binding", "reportCallIssue": "call_argument",
    "reportArgumentType": "call_argument", "reportAssignmentType": "type_consistency",
    "reportGeneralTypeIssues": "type_consistency", "reportReturnType": "type_consistency",
    "reportOperatorIssue": "type_consistency", "reportInvalidTypeArguments": "type_consistency",
    "reportAttributeAccessIssue": "attribute_index", "reportIndexIssue": "attribute_index",
}
COLUMNS = ("tool", "scope", "target", "rows", "positives", "detected", "not_run", "recall", "recall_ci_low",
           "recall_ci_high", "recall_ok_only", "false_positives", "availability", "status_errors",
           "mean_seconds_ok", "mean_seconds_all")


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Static-tool recall against runtime/syntax references")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--draws", type=int, default=bootstrap.DRAWS, help="task-clustered bootstrap draws for recall intervals")
    parser.add_argument("--seed", type=int, default=bootstrap.SEED)
    return parser.parse_args(argv)


def diagnostic_group(tool: str, message: str) -> str:
    """Tool-specific diagnostic family; unknown shapes fall back to their rule id or ``other``."""
    rule = message.split(":", 1)[0].strip() or "other"
    if tool == "pyright":
        return "optional_value" if rule.startswith("reportOptional") else PYRIGHT_GROUPS.get(rule, "other")
    return rule.split("[", 1)[0].split(" ", 1)[0] or "other"


def _detected(row: inputs.StaticRow, target: str) -> bool | None:
    value = row.predicted_syntax if target == "syntax" else row.predicted_runtime
    return value if row.status == "ok" else None


def _expected(row: inputs.StaticRow, target: str) -> bool:
    return row.expected_syntax if target == "syntax" else row.expected_runtime


def score(rows: tuple[inputs.StaticRow, ...], tool: str, scope_name: str) -> dict:
    target = TOOLS[tool]
    positives = detected = not_run = false_positives = status_errors = 0
    seconds_ok: list[float] = []
    seconds_all: list[float] = []
    for row in rows:
        seconds_all.append(row.elapsed_seconds)
        if row.status == "ok":
            seconds_ok.append(row.elapsed_seconds)
        else:
            status_errors += 1
        hit = _detected(row, target)
        if hit is None:
            not_run += 1
            hit = False
        if _expected(row, target):
            positives += 1
            detected += int(hit)
        else:
            false_positives += int(hit)
    total_ok = len(rows) - not_run
    positives_ok = positives - sum(1 for row in rows if _expected(row, target) and _detected(row, target) is None)
    return {
        "tool": tool, "scope": scope_name, "target": target, "rows": len(rows), "positives": positives,
        "detected": detected, "not_run": not_run,
        "recall": detected / positives if positives else None,
        "recall_ok_only": detected / positives_ok if positives_ok else None,
        "false_positives": false_positives,
        "availability": total_ok / len(rows) if rows else None,
        "status_errors": status_errors,
        "mean_seconds_ok": sum(seconds_ok) / len(seconds_ok) if seconds_ok else None,
        "mean_seconds_all": sum(seconds_all) / len(seconds_all) if seconds_all else None,
    }


def recall_interval(rows: tuple[inputs.StaticRow, ...], tool: str, *, draws: int, seed: int) -> tuple[float, float]:
    """Task-clustered percentile interval for the target recall (rows of one task travel together)."""
    target = TOOLS[tool]
    numerator = [float(_expected(row, target) and bool(_detected(row, target))) for row in rows]
    denominator = [float(_expected(row, target)) for row in rows]
    index = bootstrap.TaskIndex.of([cohorts.task_of_key(row.key) for row in rows])
    values = bootstrap.resample_ratio(numerator, denominator, index, draws=draws, seed=seed)
    return bootstrap.percentile_ci(values)


def diagnostic_rows(rows: tuple[inputs.StaticRow, ...], tool: str, scope_name: str) -> list[dict]:
    target = TOOLS[tool]
    groups: dict[str, list[inputs.StaticRow]] = defaultdict(list)
    for row in rows:
        for group in {diagnostic_group(tool, message) for message in row.diagnostics}:
            groups[group].append(row)
    output = []
    for group in sorted(groups):
        members = tuple(groups[group])
        positives = sum(1 for row in members if _expected(row, target))
        detected = sum(1 for row in members if _expected(row, target) and _detected(row, target))
        seconds = [row.elapsed_seconds for row in members if row.status == "ok"]
        output.append({"tool": tool, "scope": scope_name, "group": group, "rows": len(members),
                       "positives": positives, "detected": detected,
                       "recall": detected / positives if positives else None,
                       "mean_seconds_ok": sum(seconds) / len(seconds) if seconds else None})
    return output


def run(args: argparse.Namespace) -> None:
    bundle = inputs.load_processed(args.input, parts=("static",))
    rows = bundle.static
    tools = Counter(row.tool for row in rows)
    scopes = {"T": tuple(row for row in rows if row.is_test), "G": tuple(rows),
              "corpus": tuple(row for row in rows if not row.is_test)}
    output = export.ensure_dir(args.output)

    scores, diagnostics = [], []
    for tool in TOOLS:
        tool_rows = tuple(row for row in rows if row.tool == tool)
        if not tool_rows:
            continue
        for scope_name, scope_rows in scopes.items():
            selected = tuple(row for row in scope_rows if row.tool == tool)
            row = score(selected, tool, scope_name)
            row["recall_ci_low"], row["recall_ci_high"] = recall_interval(selected, tool, draws=args.draws, seed=args.seed)
            scores.append(row)
            diagnostics.extend(diagnostic_rows(selected, tool, scope_name))

    report = {
        "rows_total": len(rows), "tools": dict(sorted(tools.items())),
        "scope_sizes": {name: len(selected) for name, selected in scopes.items()},
        "expected_rows_per_tool": 6193, "draws": args.draws, "seed": args.seed,
        "status_vocabulary": dict(Counter(row.status for row in rows)),
        "note": "status != ok rows are not_run states, kept as non-alerts and counted separately; G pools T and corpus",
    }
    export.write_csv(output / "static_recall.csv", COLUMNS, scores)
    export.write_csv(output / "static_diagnostics.csv", ["tool", "scope", "group", "rows", "positives", "detected", "recall", "mean_seconds_ok"], diagnostics)
    export.write_json(output / "static_validation.json", report)

    print(f"rows={len(rows)} tools={len(tools)} scopes={report['scope_sizes']}")
    print("tool       scope  target   pos  det  recall   not_run  sec_ok")
    for row in scores:
        if row["scope"] in ("T", "G"):
            print(f"{row['tool']:10s} {row['scope']:5s} {row['target']:8s} {row['positives']:4d} {row['detected']:4d}  "
                  f"{row['recall'] if row['recall'] is not None else float('nan'):.4f}  {row['not_run']:5d}  {row['mean_seconds_ok']:.4f}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        run(args)
    except (inputs.InputError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
