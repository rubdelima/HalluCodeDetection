"""RQ2: fine-tuned detectors versus the Gemma 4 E4B base on identical candidates.

Five conditions are fixed.  Per condition the three stored responses are
collapsed to their modal whole label set (ties become an empty prediction and
count as wrong).  Each fine-tuned detector is then paired with the base on the
same 1,243 candidates: exact-set transitions, binary-alert cells split by the
reference stratum, error-subtype deltas and a paired task-clustered bootstrap.
"""

from __future__ import annotations

import argparse
import sys

from hallucode.domain.candidates import ALL_LABELS, ERROR_LABELS
from hallucode.metrics.multilabel import evaluate

from analysis import bootstrap, cohorts, export, inputs

CONDITIONS = {
    "base-e4b": "google/gemma-4-E4B-it",
    "ft-best": "trained/gemma-4-e4b-best",
    "ft-weighted-mf1": "trained/gemma-4-e4b-weighted-macro-f1-best",
    "ft-balanced-mf1": "trained/gemma-4-e4b-balanced-macro-f1-best",
    "ft-balanced-acc": "trained/gemma-4-e4b-balanced-accuracy-retrained",
}
ERRORS = frozenset(ERROR_LABELS)


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="RQ2 specialization and transitions against the base detector")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--draws", type=int, default=bootstrap.DRAWS)
    parser.add_argument("--seed", type=int, default=bootstrap.SEED)
    return parser.parse_args(argv)


def alert(labels: frozenset[str]) -> bool:
    return bool(labels & ERRORS)


def _predictions(votes: cohorts.DetectorVotes, keys: tuple[str, ...]) -> list[frozenset[str]]:
    collapsed = votes.whole_set_majority()
    return [collapsed[key] or frozenset() for key in keys]


def condition_row(condition: str, votes: cohorts.DetectorVotes, candidates: dict) -> dict:
    keys = cohorts.paired_keys(votes, votes, candidates)
    references = [candidates[key].labels for key in keys]
    predictions = _predictions(votes, keys)
    report = evaluate(references, predictions)
    truth = [alert(value) for value in references]
    guess = [alert(value) for value in predictions]
    tp = sum(1 for t, g in zip(truth, guess) if t and g)
    fp = sum(1 for t, g in zip(truth, guess) if not t and g)
    fn = sum(1 for t, g in zip(truth, guess) if t and not g)
    return {
        "condition": condition, "detector": votes.detector, "n_candidates": len(keys),
        "exact_correct": report.exact_set_correct, "exact_accuracy": report.exact_set_accuracy,
        "macro_f1": report.macro_f1(), "macro_f1_no_syntax": report.macro_f1(labels=[l for l in ALL_LABELS if l != "syntax"]),
        "alert_precision": tp / (tp + fp) if tp + fp else None, "alert_recall": tp / (tp + fn) if tp + fn else None,
        "alert_tp": tp, "alert_fp": fp, "alert_fn": fn, "alert_tn": len(keys) - tp - fp - fn,
        "ties": sum(1 for key in keys if votes.whole_set_majority()[key] is None),
    }


def transition_cells(keys, references, base_predictions, variant_predictions) -> list[dict]:
    cells, alerts = [], {"both_right": 0, "corrected": 0, "regressed": 0, "both_wrong": 0,
                         "failing": {"newly_signalled": 0, "cleared": 0, "both_alert": 0, "both_silent": 0},
                         "correct": {"false_alarm_introduced": 0, "false_alarm_removed": 0, "both_alert": 0, "both_silent": 0}}
    for reference, before, after in zip(references, base_predictions, variant_predictions):
        if before == reference and after == reference:
            alerts["both_right"] += 1
        elif before != reference and after == reference:
            alerts["corrected"] += 1
        elif before == reference and after != reference:
            alerts["regressed"] += 1
        else:
            alerts["both_wrong"] += 1
        stratum = "failing" if alert(reference) else "correct"
        if stratum == "failing":
            cell = "both_alert" if alert(before) and alert(after) else "newly_signalled" if alert(after) else "cleared" if alert(before) else "both_silent"
        else:
            cell = "both_alert" if alert(before) and alert(after) else "false_alarm_introduced" if alert(after) else "false_alarm_removed" if alert(before) else "both_silent"
        alerts[stratum][cell] += 1
    for cell in ("both_right", "corrected", "regressed", "both_wrong"):
        cells.append({"stratum": "exact", "cell": cell, "count": alerts[cell]})
    for stratum in ("failing", "correct"):
        for cell, count in alerts[stratum].items():
            cells.append({"stratum": stratum, "cell": cell, "count": count})
    return cells


def subtype_rows(condition: str, keys, references, base_predictions, variant_predictions) -> list[dict]:
    rows = []
    for label in ALL_LABELS:
        if label == "correct":
            continue
        base_hits = [label in prediction for prediction in base_predictions]
        variant_hits = [label in prediction for prediction in variant_predictions]
        truth = [label in reference for reference in references]
        rows.append({
            "condition": condition, "label": label,
            "tp_base": sum(1 for t, p in zip(truth, base_hits) if t and p),
            "tp_variant": sum(1 for t, p in zip(truth, variant_hits) if t and p),
            "predicted_base": sum(base_hits), "predicted_variant": sum(variant_hits),
            "gained": sum(1 for b, v in zip(base_hits, variant_hits) if v and not b),
            "lost": sum(1 for b, v in zip(base_hits, variant_hits) if b and not v),
        })
        rows[-1]["delta_tp"] = rows[-1]["tp_variant"] - rows[-1]["tp_base"]
        rows[-1]["delta_predicted"] = rows[-1]["predicted_variant"] - rows[-1]["predicted_base"]
    return rows


def run(args: argparse.Namespace) -> None:
    bundle = inputs.load_processed(args.input, parts=("original", "detection"))
    candidates = {row.key: row for row in cohorts.unique_test_candidates(bundle.original)}
    votes = cohorts.detector_votes(bundle.detection)
    missing = [name for name in CONDITIONS.values() if name not in votes]
    if missing:
        raise ValueError(f"detectors missing from detection/judgments.jsonl: {missing}")
    output = export.ensure_dir(args.output)

    conditions = [condition_row(name, votes[detector], candidates) for name, detector in CONDITIONS.items()]
    base = votes[CONDITIONS["base-e4b"]]
    base_keys = cohorts.paired_keys(base, base, candidates)
    base_references = [candidates[key].labels for key in base_keys]
    base_predictions = _predictions(base, base_keys)
    index = bootstrap.TaskIndex.of([candidates[key].candidate.task_id for key in base_keys])
    paired, transitions, subtypes = [], [], []
    for condition, detector in CONDITIONS.items():
        if condition == "base-e4b":
            continue
        variant = votes[detector]
        keys = cohorts.paired_keys(base, variant, candidates)
        positions = [base_keys.index(key) for key in keys]
        references = [base_references[position] for position in positions]
        before = [base_predictions[position] for position in positions]
        after = _predictions(variant, keys)
        exact_before = [a == r for a, r in zip(before, references)]
        exact_after = [a == r for a, r in zip(after, references)]
        draw_index = bootstrap.TaskIndex.of([candidates[key].candidate.task_id for key in keys])
        intervals = bootstrap.paired_delta(exact_after, exact_before, draw_index, draws=args.draws, seed=args.seed)
        low, high = bootstrap.percentile_ci(intervals)
        paired.append({
            "condition": condition, "n_candidates": len(keys), "base_exact_accuracy": sum(exact_before) / len(keys),
            "variant_exact_accuracy": sum(exact_after) / len(keys),
            "exact_delta": (sum(exact_after) - sum(exact_before)) / len(keys),
            "exact_delta_ci_low": low, "exact_delta_ci_high": high,
            "corrected": sum(1 for a, b in zip(exact_after, exact_before) if a and not b),
            "regressed": sum(1 for a, b in zip(exact_after, exact_before) if b and not a),
        })
        transitions.extend({"condition": condition, **cell} for cell in transition_cells(keys, references, before, after))
        subtypes.extend(subtype_rows(condition, keys, references, before, after))

    report = {
        "conditions": len(conditions), "population": len(base_keys),
        "tasks": len(index.task_ids), "draws": args.draws, "seed": args.seed,
        "ties": {row["condition"]: row["ties"] for row in conditions},
        "off_vocabulary": {name: votes[detector].off_vocabulary() for name, detector in CONDITIONS.items() if votes[detector].off_vocabulary()},
        "note": "paired comparisons use every candidate present in both arms; ties are empty predictions counted wrong",
    }
    export.write_csv(output / "rq2_conditions.csv", list(conditions[0]), conditions)
    export.write_csv(output / "rq2_paired.csv", list(paired[0]), paired)
    export.write_csv(output / "rq2_transitions.csv", ["condition", "stratum", "cell", "count"], transitions)
    export.write_csv(output / "rq2_subtypes.csv", list(subtypes[0]), subtypes)
    export.write_json(output / "rq2_validation.json", report)

    print(f"population candidates={len(base_keys)} tasks={len(index.task_ids)}")
    print("condition          exact   mf1     delta   ci_low  ci_high  corrected regressed")
    for row in paired:
        print(f"{row['condition']:18s} {row['variant_exact_accuracy']:.4f}  {row['exact_delta']:+.4f}  "
              f"{row['exact_delta_ci_low']:+.4f} {row['exact_delta_ci_high']:+.4f}   {row['corrected']:4d}      {row['regressed']:4d}")
    print(f"base exact={conditions[0]['exact_accuracy']:.4f} macro_f1={conditions[0]['macro_f1']:.4f}")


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
