"""Validation-only generation and multilabel metrics; the test split is never touched."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from hallucode.domain.judgments import STATUS_OK
from hallucode.metrics.multilabel import evaluate
from hallucode.training.examples import target_labels


@dataclass(frozen=True)
class ValidationReport:
    rows: int = 0
    accuracy: float | None = None
    macro_f1: float | None = None
    macro_recall: float | None = None
    empty_predictions: int = 0
    references: tuple[frozenset[str], ...] = ()
    predictions: tuple[frozenset[str], ...] = ()

    def as_metrics(self) -> dict[str, float | None]:
        return {
            "accuracy": self.accuracy,
            "macro_f1": self.macro_f1,
            "macro_recall": self.macro_recall,
        }


def default_parser() -> Callable[[str], tuple[frozenset[str], str | None, str]]:
    from hallucode.parsing.judgments import parse_prediction

    return parse_prediction


def validate(
    generate: Callable[[str], str],
    examples: Sequence[dict],
    *,
    prompt_of: Callable[[dict], str],
    parse_fn: Callable[[str], tuple[frozenset[str], str | None, str]] | None = None,
    limit: int | None = None,
    emit: Callable[..., None] | None = None,
) -> ValidationReport:
    """Generate on validation rows only, parse each answer and score multilabel metrics."""
    rows = list(examples)
    if any(example.get("split") == "test" for example in rows):
        raise ValueError("validation received test-split rows; the test split stays reserved")
    if limit is not None:
        rows = rows[: int(limit)]
    parser = parse_fn or default_parser()
    references: list[frozenset[str]] = []
    predictions: list[frozenset[str]] = []
    empty = 0
    for example in rows:
        references.append(frozenset(target_labels(example)))
        text = generate(prompt_of(example)) or ""
        labels, _explanation, status = parser(text)
        parsed = frozenset(labels or ())
        if not parsed or status != STATUS_OK:
            empty += 1
        predictions.append(parsed)
    report = evaluate(references, predictions)
    summary = ValidationReport(
        rows=len(rows),
        accuracy=report.exact_set_accuracy,
        macro_f1=report.macro_f1(),
        macro_recall=report.macro_recall(),
        empty_predictions=empty,
        references=tuple(references),
        predictions=tuple(predictions),
    )
    if emit is not None:
        emit("validation_finished", rows=summary.rows, accuracy=summary.accuracy,
             macro_f1=summary.macro_f1, macro_recall=summary.macro_recall,
             empty_predictions=summary.empty_predictions)
    return summary
