"""RQ1: multilabel detection metrics on the unique held-out candidates.

Population: the 1,243 unique original candidates (11 generators x 113 test
tasks), references from EvalPlus.  Each detector has three stored responses per
candidate; labels are collapsed per label by majority (two votes), never by
whole-set majority.  Intervals come from a task-clustered bootstrap, and the
trivial always-Correct rule is reported as an analytic baseline.
"""

from __future__ import annotations

import argparse
import sys

from hallucode.domain.candidates import ALL_LABELS, CORRECT, ERROR_LABELS
from hallucode.metrics.multilabel import evaluate

from analysis import bootstrap, cohorts, export, inputs

EXPECTED = {"candidates": 1243, "tasks": 113, "correct": 900, "error": 343, "functional": 272, "runtime": 79}
BASE_COLUMNS = ("detector", "n_candidates", "n_tasks", "exact_correct", "exact_accuracy", "exact_accuracy_ci_low",
                "exact_accuracy_ci_high", "macro_f1", "macro_f1_ci_low", "macro_f1_ci_high", "macro_f1_no_syntax")
LABEL_COLUMNS = tuple(f"{metric}:{label}" for label in ALL_LABELS for metric in ("precision", "recall", "f1"))
RECALL_COLUMNS = tuple(f"recall_ci_low:{label}" for label in ALL_LABELS) + tuple(f"recall_ci_high:{label}" for label in ALL_LABELS)


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="RQ1 per-detector multilabel metrics on the frozen corpus")
    parser.add_argument("--input", required=True, help="directory holding original/ and detection/")
    parser.add_argument("--output", required=True, help="directory for the derived CSV/JSON outputs")
    parser.add_argument("--draws", type=int, default=bootstrap.DRAWS, help="task-clustered bootstrap draws")
    parser.add_argument("--seed", type=int, default=bootstrap.SEED, help="bootstrap seed")
    return parser.parse_args(argv)


def validation_counts(candidates) -> dict[str, int]:
    labels = [row.labels for row in candidates]
    return {
        "candidates": len(candidates),
        "tasks": len({row.candidate.task_id for row in candidates}),
        "correct": sum(1 for value in labels if value == frozenset({CORRECT})),
        "error": sum(1 for value in labels if value & frozenset(ERROR_LABELS)),
        "functional": sum(1 for value in labels if "functional" in value),
        "runtime": sum(1 for value in labels if "runtime" in value),
        "syntax": sum(1 for value in labels if "syntax" in value),
    }


def _score_row(report, extra: dict) -> dict:
    row = dict(extra)
    row.update(exact_correct=report.exact_set_correct, exact_accuracy=report.exact_set_accuracy,
               macro_f1=report.macro_f1(), macro_f1_no_syntax=report.macro_f1(
                   labels=[label for label in ALL_LABELS if label != "syntax"]))
    for label in ALL_LABELS:
        score = report.score(label)
        row[f"precision:{label}"] = score.precision
        row[f"recall:{label}"] = score.recall
        row[f"f1:{label}"] = score.f1
    return row


def detector_row(detector: str, votes: cohorts.DetectorVotes, candidates: dict, draws: int, seed: int) -> tuple[dict, int]:
    keys = cohorts.paired_keys(votes, votes, candidates)
    references = [candidates[key].labels for key in keys]
    predictions = [votes.per_label_majority()[key] for key in keys]
    report = evaluate(references, predictions)
    index = bootstrap.TaskIndex.of([candidates[key].candidate.task_id for key in keys])
    intervals = bootstrap.multilabel_draws(references, predictions, index, draws=draws, seed=seed)
    row = _score_row(report, {"detector": detector, "n_candidates": len(keys), "n_tasks": index.n_tasks})
    row["exact_accuracy_ci_low"], row["exact_accuracy_ci_high"] = bootstrap.percentile_ci(intervals["exact_set_accuracy"])
    row["macro_f1_ci_low"], row["macro_f1_ci_high"] = bootstrap.percentile_ci(intervals["macro_f1"])
    for label in ALL_LABELS:
        row[f"recall_ci_low:{label}"], row[f"recall_ci_high:{label}"] = bootstrap.percentile_ci(intervals[f"recall:{label}"])
    return row, votes.off_vocabulary()


def run(args: argparse.Namespace) -> None:
    bundle = inputs.load_processed(args.input, parts=("original", "detection"))
    candidates = cohorts.unique_test_candidates(bundle.original)
    by_key = {row.key: row for row in candidates}
    votes = cohorts.detector_votes(bundle.detection)
    output = export.ensure_dir(args.output)

    rows, off_vocabulary = [], {}
    for detector in sorted(votes):
        row, unusual = detector_row(detector, votes[detector], by_key, args.draws, args.seed)
        rows.append(row)
        if unusual:
            off_vocabulary[detector] = unusual

    baseline_report = evaluate([row.labels for row in candidates], [frozenset({CORRECT})] * len(candidates))
    baseline_index = bootstrap.TaskIndex.of([row.candidate.task_id for row in candidates])
    baseline_draws = bootstrap.multilabel_draws([row.labels for row in candidates], [frozenset({CORRECT})] * len(candidates),
                                                baseline_index, draws=args.draws, seed=args.seed)
    baseline = _score_row(baseline_report, {"detector": "always-correct", "n_candidates": len(candidates),
                                            "n_tasks": baseline_index.n_tasks})
    baseline["exact_accuracy_ci_low"], baseline["exact_accuracy_ci_high"] = bootstrap.percentile_ci(baseline_draws["exact_set_accuracy"])
    baseline["macro_f1_ci_low"], baseline["macro_f1_ci_high"] = bootstrap.percentile_ci(baseline_draws["macro_f1"])

    counts = validation_counts(candidates)
    report = {
        "population": counts,
        "expected": EXPECTED,
        "delta": {key: counts[key] - EXPECTED[key] for key in EXPECTED},
        "detectors": len(rows),
        "draws": args.draws,
        "seed": args.seed,
        "off_vocabulary": off_vocabulary,
        "baseline_detector": "always-correct",
    }
    export.write_csv(output / "rq1_metrics.csv", BASE_COLUMNS + LABEL_COLUMNS + RECALL_COLUMNS, rows)
    export.write_csv(output / "rq1_baseline.csv", BASE_COLUMNS, [baseline])
    export.write_json(output / "rq1_validation.json", report)

    print(f"population candidates={counts['candidates']} tasks={counts['tasks']} correct={counts['correct']} error={counts['error']}")
    print(f"deltas vs expected {report['delta']}")
    print("detector                    acc    mf1   mf1(NS)")
    for row in sorted(rows, key=lambda item: item["exact_accuracy"], reverse=True):
        print(f"{row['detector'][:26]:26s} {row['exact_accuracy']:.4f} {row['macro_f1']:.4f} {row['macro_f1_no_syntax']:.4f}")
    print(f"always-correct              {baseline['exact_accuracy']:.4f} {baseline['macro_f1']:.4f} {baseline['macro_f1_no_syntax']:.4f}")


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
