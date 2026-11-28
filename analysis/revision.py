"""Revision: initial versus archived final code, per protocol.

No oracle is invoked.  Initial labels and their recorded outcomes come from the
frozen ``revision/initial_outcomes.csv`` (already paired); final labels come
from the archived ``revision/*.jsonl`` records, and the join is verified before
any metric is computed.  The denominator is the paired population, never the
6,193 raw rows: 542 tasks are evaluable, with 5,962 direct and 5,957 agentic
pairs (the remaining rows are unresolved tasks or empty final code).
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter

from hallucode.domain.candidates import CORRECT

from analysis import bootstrap, cohorts, export, inputs

DRAWS = 2_000
SEED = 20261124
RAW_ROWS = 6_193
REQUIRED = ("direct", "agentic")


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Revision initial-vs-final paired outcomes (no EvalPlus calls)")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--draws", type=int, default=DRAWS)
    parser.add_argument("--seed", type=int, default=SEED)
    return parser.parse_args(argv)


def is_correct(labels: frozenset[str]) -> bool:
    return labels == frozenset({CORRECT})


def transition(initial: bool, final: bool) -> str:
    if initial and final:
        return "both_correct"
    if initial and not final:
        return "correct_to_failing"
    return "failing_to_correct" if final else "both_failing"


def protocol_row(protocol: str, pairs: tuple[cohorts.RevisionPair, ...], draws: int, seed: int) -> dict:
    initial = [is_correct(pair.initial) for pair in pairs]
    final = [is_correct(pair.final) for pair in pairs]
    tasks = [pair.task_id for pair in pairs]
    index = bootstrap.TaskIndex.of(tasks)
    delta = bootstrap.paired_delta(final, initial, index, draws=draws, seed=seed)
    low, high = bootstrap.percentile_ci(delta)
    cells = Counter(transition(before, after) for before, after in zip(initial, final))
    return {
        "protocol": protocol, "records": len(pairs), "tasks": index.n_tasks,
        "initial_correct": sum(initial), "final_correct": sum(final),
        "initial_accuracy": sum(initial) / len(pairs), "final_accuracy": sum(final) / len(pairs),
        "gain": cells["failing_to_correct"], "loss": cells["correct_to_failing"], "net_delta": (sum(final) - sum(initial)) / len(pairs),
        "net_delta_ci_low": low, "net_delta_ci_high": high,
        "both_correct": cells["both_correct"], "correct_to_failing": cells["correct_to_failing"],
        "failing_to_correct": cells["failing_to_correct"], "both_failing": cells["both_failing"],
    }


def model_rows(pairs: tuple[cohorts.RevisionPair, ...]) -> list[dict]:
    rows = []
    for protocol, model in sorted({(pair.protocol, pair.model) for pair in pairs}):
        members = tuple(pair for pair in pairs if pair.protocol == protocol and pair.model == model)
        cells = Counter(transition(is_correct(pair.initial), is_correct(pair.final)) for pair in members)
        rows.append({"protocol": protocol, "model": model, "records": len(members),
                     "initial_accuracy": (cells["both_correct"] + cells["correct_to_failing"]) / len(members),
                     "final_accuracy": (cells["both_correct"] + cells["failing_to_correct"]) / len(members),
                     "net_delta": (cells["failing_to_correct"] - cells["correct_to_failing"]) / len(members),
                     "correct_to_failing": cells["correct_to_failing"], "failing_to_correct": cells["failing_to_correct"]})
    return rows


def run(args: argparse.Namespace) -> None:
    bundle = inputs.load_processed(args.input, parts=("revision",))
    single, dual, outcomes = bundle.revision
    pairs = tuple(cohorts.RevisionPair(outcome.protocol, outcome.model, outcome.task_id, outcome.initial_labels, outcome.final_labels)
                  for outcome in outcomes)
    joined, mismatched = cohorts.revision_pairs(bundle.revision)
    duplicated = {protocol: sum(1 for pair in pairs if pair.protocol == protocol) for protocol in sorted({p.protocol for p in pairs})}
    output = export.ensure_dir(args.output)

    table = [protocol_row(protocol, tuple(pair for pair in pairs if pair.protocol == protocol), args.draws, args.seed)
             for protocol in ("direct", "agentic", "hosted")]
    report = {
        "raw_records_per_protocol": RAW_ROWS, "single_jsonl_records": len(single), "dual_jsonl_records": len(dual),
        "evaluable_records": duplicated, "evaluable_tasks": len({pair.task_id for pair in pairs}),
        "unevaluable": {protocol: RAW_ROWS - duplicated.get(protocol, 0) for protocol in REQUIRED},
        "verified_join_rows": len(joined), "final_label_mismatches": mismatched,
        "draws": args.draws, "seed": args.seed,
        "note": "denominator is the paired population; initial labels were recomputed by the frozen run, never by this script",
    }
    export.write_csv(output / "revision_protocols.csv", list(table[0]), table)
    models = model_rows(pairs)
    export.write_csv(output / "revision_models.csv", list(models[0]), models)
    export.write_csv(output / "revision_transitions.csv", ["protocol", "cell", "count"],
                     [{"protocol": row["protocol"], "cell": cell, "count": row[cell]}
                      for row in table for cell in ("both_correct", "correct_to_failing", "failing_to_correct", "both_failing")])
    export.write_json(output / "revision_validation.json", report)

    print(f"pairs={len(pairs)} tasks={report['evaluable_tasks']} join_rows={len(joined)} mismatches={mismatched}")
    print(f"single_jsonl={len(single)} dual_jsonl={len(dual)} evaluable={duplicated} unevaluable={report['unevaluable']}")
    print("protocol  records  tasks  initial  final   gain  loss   net_delta  ci_low   ci_high")
    for row in table:
        print(f"{row['protocol']:9s} {row['records']:6d} {row['tasks']:5d}  {row['initial_accuracy']:.4f}  {row['final_accuracy']:.4f}  "
              f"{row['gain']:4d}  {row['loss']:4d}  {row['net_delta']:+.4f}  {row['net_delta_ci_low']:+.4f}  {row['net_delta_ci_high']:+.4f}")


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
