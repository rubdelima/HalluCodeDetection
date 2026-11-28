"""Feedback contrast: whole-set majority before versus one tool-assisted response after.

A pair is valid only when the before arm has a whole-set majority and the
after arm is a usable response.  Of 24,860 attempted pairs (20 detectors x
1,243 candidates) the frozen protocol keeps 24,835: 19 before-arm ties plus 6
after-arm empty/errored cells are excluded.  The global interval resamples
detectors and tasks independently (2,000 draws); per-detector intervals cluster
by task only.  A separate named sensitivity analysis uses the first stored
before response instead of the majority.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter

import numpy as np

from hallucode.domain.candidates import ERROR_LABELS

from analysis import bootstrap, cohorts, export, inputs

ATTEMPTED = 24_860
EXPECTED_VALID = 24_835
GLOBAL_DRAWS = 2_000
GLOBAL_SEED = 20261125
DETECTOR_SEED = 20261124


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Paired before/after feedback contrast on the frozen corpus")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--draws", type=int, default=GLOBAL_DRAWS)
    parser.add_argument("--seed", type=int, default=GLOBAL_SEED)
    return parser.parse_args(argv)


def alert(labels: frozenset[str]) -> bool:
    return bool(labels & frozenset(ERROR_LABELS))


def _exact(pair: cohorts.FeedbackPair) -> tuple[bool, bool]:
    return pair.before == pair.reference, pair.after.prediction == pair.reference


def _transition(before_correct: bool, after_correct: bool) -> str:
    if before_correct and after_correct:
        return "both_right"
    if not before_correct and after_correct:
        return "corrected"
    return "regressed" if before_correct else "both_wrong"


def detector_rows(pairs: tuple[cohorts.FeedbackPair, ...], draws: int) -> list[dict]:
    rows = []
    for detector in sorted({pair.detector for pair in pairs}):
        selected = [pair for pair in pairs if pair.detector == detector]
        before = [bool(_exact(pair)[0]) for pair in selected]
        after = [bool(_exact(pair)[1]) for pair in selected]
        index = bootstrap.TaskIndex.of([cohorts.task_of_key(pair.key) for pair in selected])
        low, high = bootstrap.percentile_ci(bootstrap.paired_delta(after, before, index, draws=draws, seed=DETECTOR_SEED))
        cells = Counter(_transition(b, a) for b, a in zip(before, after))
        rows.append({"detector": detector, "n_pairs": len(selected),
                     "before_exact_accuracy": sum(before) / len(before), "after_exact_accuracy": sum(after) / len(after),
                     "delta": (sum(after) - sum(before)) / len(before), "delta_ci_low": low, "delta_ci_high": high,
                     **{cell: cells.get(cell, 0) for cell in ("both_right", "corrected", "regressed", "both_wrong")}})
    return rows


def _multiplicities(rng: np.random.Generator, n: int, draws: int) -> np.ndarray:
    picks = rng.integers(0, n, size=(draws, n))
    counts = np.zeros((draws, n), dtype=np.int32)
    np.add.at(counts, (np.repeat(np.arange(draws), n), picks.ravel()), 1)
    return counts


def global_rows(pairs: tuple[cohorts.FeedbackPair, ...], draws: int, seed: int) -> list[dict]:
    """Two-way cluster bootstrap over detectors and tasks; statistics pooled over (detector, task) cells."""
    detectors = sorted({pair.detector for pair in pairs})
    tasks = sorted({cohorts.task_of_key(pair.key) for pair in pairs})
    dpos = {name: index for index, name in enumerate(detectors)}
    tpos = {name: index for index, name in enumerate(tasks)}
    names = ("n", "before", "after", "positives", "before_hit", "after_hit", "before_alert", "after_alert")
    cells = {name: np.zeros((len(tasks), len(detectors))) for name in names}
    for pair in pairs:
        task, detector = tpos[cohorts.task_of_key(pair.key)], dpos[pair.detector]
        before, after = _exact(pair)
        reference_alert = alert(pair.reference)
        updates = {"n": 1, "before": int(before), "after": int(after), "positives": int(reference_alert),
                   "before_hit": int(reference_alert and alert(pair.before)),
                   "after_hit": int(reference_alert and alert(pair.after.prediction)),
                   "before_alert": int(alert(pair.before)), "after_alert": int(alert(pair.after.prediction))}
        for name, value in updates.items():
            cells[name][task, detector] += value
    rng = np.random.default_rng(seed)
    detector_counts = _multiplicities(rng, len(detectors), draws)
    task_counts = _multiplicities(rng, len(tasks), draws)

    def pooled(name: str) -> np.ndarray:
        return ((task_counts @ cells[name]) * detector_counts).sum(axis=1)

    total = pooled("n")
    with np.errstate(divide="ignore", invalid="ignore"):
        pairs_of_rates = {
            "exact_accuracy": (pooled("before") / total, pooled("after") / total),
            "alert_recall": (pooled("before_hit") / pooled("positives"), pooled("after_hit") / pooled("positives")),
            "alert_precision": (pooled("before_hit") / pooled("before_alert"), pooled("after_hit") / pooled("after_alert")),
        }
    rows = []
    for statistic, (before, after) in pairs_of_rates.items():
        delta = after - before
        low, high = bootstrap.percentile_ci(delta)
        rows.append({"statistic": statistic, "before": float(np.nanmean(before)), "after": float(np.nanmean(after)),
                     "delta": float(np.nanmean(delta)), "ci_low": low, "ci_high": high})
    return rows

def sensitivity_rows(feedback, votes: dict[str, cohorts.DetectorVotes], draws: int) -> tuple[list[dict], int]:
    """Named sensitivity analysis: the first stored before response replaces the whole-set majority."""
    pairs = []
    for row in (*feedback[0], *feedback[1]):
        detector = votes.get(row.detector)
        before = None if detector is None else detector.first_response().get(row.key)
        if before is not None and row.correct is not None and not row.error and row.reference:
            pairs.append(cohorts.FeedbackPair(row.detector, row.key, row.reference, before, row))
    before = [pair.before == pair.reference for pair in pairs]
    after = [pair.after.prediction == pair.reference for pair in pairs]
    index = bootstrap.TaskIndex.of([cohorts.task_of_key(pair.key) for pair in pairs])
    low, high = bootstrap.percentile_ci(bootstrap.paired_delta(after, before, index, draws=draws, seed=DETECTOR_SEED))
    return [{"arm": "first-response before", "n_pairs": len(pairs), "before_exact_accuracy": sum(before) / len(before),
             "after_exact_accuracy": sum(after) / len(after), "delta": (sum(after) - sum(before)) / len(before),
             "delta_ci_low": low, "delta_ci_high": high}], len(pairs)


def run(args: argparse.Namespace) -> None:
    bundle = inputs.load_processed(args.input, parts=("detection", "feedback"))
    votes = cohorts.detector_votes(bundle.detection)
    pairs = cohorts.feedback_pairs(bundle.feedback, votes)
    attempted = len(bundle.feedback[0]) + len(bundle.feedback[1])
    detector_table = detector_rows(pairs, args.draws)
    global_table = global_rows(pairs, args.draws, args.seed)
    sensitivity, sensitivity_pairs = sensitivity_rows(bundle.feedback, votes, args.draws)
    transitions = Counter(_transition(*_exact(pair)) for pair in pairs)
    output = export.ensure_dir(args.output)

    report = {
        "attempted_pairs": attempted, "valid_pairs": len(pairs), "expected_valid_pairs": EXPECTED_VALID,
        "delta_valid": len(pairs) - EXPECTED_VALID,
        "excluded": {"before_tie_or_missing": attempted - len(pairs)},
        "global_draws": args.draws, "global_seed": args.seed, "detector_seed": DETECTOR_SEED,
        "sensitivity_valid_pairs": sensitivity_pairs,
        "transitions": dict(transitions),
        "note": "before arm = whole-set majority over three stored detections; after arm = one tool-assisted response",
    }
    export.write_csv(output / "feedback_detectors.csv", list(detector_table[0]), detector_table)
    export.write_csv(output / "feedback_global.csv", list(global_table[0]), global_table)
    export.write_csv(output / "feedback_sensitivity.csv", list(sensitivity[0]), sensitivity)
    export.write_csv(output / "feedback_transitions.csv", ["scope", "cell", "count"],
                     [{"scope": "valid_pairs", "cell": cell, "count": count} for cell, count in sorted(transitions.items())])
    export.write_json(output / "feedback_validation.json", report)

    print(f"attempted={attempted} valid={len(pairs)} expected={EXPECTED_VALID} delta={len(pairs) - EXPECTED_VALID}")
    print("transitions", dict(transitions))
    print("statistic          before   after    delta    ci_low   ci_high")
    for row in global_table:
        print(f"{row['statistic']:18s} {row['before']:.4f}  {row['after']:.4f}  {row['delta']:+.4f}  {row['ci_low']:+.4f}  {row['ci_high']:+.4f}")
    print(f"sensitivity first-response before: n={sensitivity_pairs} delta={sensitivity[0]['delta']:+.4f} "
          f"CI {sensitivity[0]['delta_ci_low']:+.4f}..{sensitivity[0]['delta_ci_high']:+.4f}")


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
