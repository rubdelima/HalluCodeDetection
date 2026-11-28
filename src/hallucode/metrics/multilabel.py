"""Per-label TP/FP/FN/TN, macro averages and exact-set accuracy."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

from hallucode.domain.candidates import ALL_LABELS


def _safe_div(numerator: float, denominator: float) -> float | None:
    return None if denominator == 0 else numerator / denominator


@dataclass(frozen=True)
class ClassScore:
    label: str
    tp: int = 0
    fp: int = 0
    fn: int = 0
    tn: int = 0

    @property
    def precision(self) -> float | None:
        return _safe_div(self.tp, self.tp + self.fp)

    @property
    def recall(self) -> float | None:
        return _safe_div(self.tp, self.tp + self.fn)

    @property
    def f1(self) -> float | None:
        precision, recall = self.precision, self.recall
        if precision is None or recall is None or precision + recall == 0:
            return 0.0 if precision == 0.0 or recall == 0.0 else None
        return 2 * precision * recall / (precision + recall)

    @property
    def support(self) -> int:
        return self.tp + self.fn


@dataclass(frozen=True)
class MultilabelReport:
    classes: dict[str, ClassScore] = field(default_factory=dict)
    exact_set_correct: int = 0
    total: int = 0

    def score(self, label: str) -> ClassScore:
        return self.classes[label]

    @property
    def exact_set_accuracy(self) -> float | None:
        return _safe_div(self.exact_set_correct, self.total)

    def macro(self, metric: str, *, labels: Sequence[str] = ALL_LABELS, undefined: float | None = 0.0) -> float | None:
        values: list[float] = []
        for label in labels:
            value = getattr(self.score(label), metric)
            if value is None:
                if undefined is None:
                    continue
                value = undefined
            values.append(value)
        return _safe_div(sum(values), len(values)) if values else None

    def macro_f1(self, *, labels: Sequence[str] = ALL_LABELS, undefined: float | None = 0.0) -> float | None:
        return self.macro("f1", labels=labels, undefined=undefined)

    def macro_recall(self, *, labels: Sequence[str] = ALL_LABELS, undefined: float | None = 0.0) -> float | None:
        return self.macro("recall", labels=labels, undefined=undefined)

    def recalls(self) -> dict[str, float | None]:
        return {label: self.score(label).recall for label in self.classes}


def class_score(label: str, references: Iterable[frozenset[str]], predictions: Iterable[frozenset[str]]) -> ClassScore:
    tp = fp = fn = tn = 0
    for truth, guess in zip(references, predictions):
        truth_has, guess_has = label in truth, label in guess
        if truth_has and guess_has:
            tp += 1
        elif guess_has:
            fp += 1
        elif truth_has:
            fn += 1
        else:
            tn += 1
    return ClassScore(label=label, tp=tp, fp=fp, fn=fn, tn=tn)


def evaluate(
    references: Sequence[frozenset[str]],
    predictions: Sequence[frozenset[str]],
    *,
    labels: Sequence[str] = ALL_LABELS,
) -> MultilabelReport:
    """Multilabel report; a row counts as exact-set correct only if the full set matches."""
    if len(references) != len(predictions):
        raise ValueError("references and predictions must have the same length")
    classes = {label: class_score(label, references, predictions) for label in labels}
    correct = sum(1 for truth, guess in zip(references, predictions) if truth == guess)
    return MultilabelReport(classes=classes, exact_set_correct=correct, total=len(references))
