"""Alert-level metrics: intercepting an error is not naming its subtype."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from hallucode.domain.candidates import ERROR_LABELS


def is_alert(labels: frozenset[str]) -> bool:
    return bool(labels & set(ERROR_LABELS))


@dataclass(frozen=True)
class AlertScores:
    tp: int
    fp: int
    fn: int
    tn: int

    @property
    def precision(self) -> float | None:
        total = self.tp + self.fp
        return None if total == 0 else self.tp / total

    @property
    def recall(self) -> float | None:
        total = self.tp + self.fn
        return None if total == 0 else self.tp / total

    @property
    def specificity(self) -> float | None:
        total = self.tn + self.fp
        return None if total == 0 else self.tn / total

    @property
    def informedness(self) -> float | None:
        recall, specificity = self.recall, self.specificity
        if recall is None or specificity is None:
            return None
        return recall + specificity - 1


def alert_scores(references: Sequence[frozenset[str]], predictions: Sequence[frozenset[str]]) -> AlertScores:
    tp = fp = fn = tn = 0
    for truth, guess in zip(references, predictions):
        truth_flag, guess_flag = is_alert(truth), is_alert(guess)
        if truth_flag and guess_flag:
            tp += 1
        elif guess_flag:
            fp += 1
        elif truth_flag:
            fn += 1
        else:
            tn += 1
    return AlertScores(tp=tp, fp=fp, fn=fn, tn=tn)


def always_correct_baseline(references: Sequence[frozenset[str]]) -> dict[str, float | int | None]:
    """Trivial baseline, not the Gemma base: no alerts, undefined alert precision."""
    total = len(references)
    errors = sum(1 for truth in references if is_alert(truth))
    return {
        "total": total,
        "errors": errors,
        "exact_set_accuracy": (total - errors) / total if total else None,
        "alert_precision": None,
        "alert_recall": 0.0 if total else None,
    }
