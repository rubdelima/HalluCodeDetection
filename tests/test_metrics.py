"""Hand-computed metric cases, including undefined values."""

from __future__ import annotations

from hallucode.domain.candidates import ALL_LABELS, CORRECT, FUNCTIONAL, RUNTIME, SYNTAX
from hallucode.metrics.aggregation import majority_alert, majority_labels, majority_set
from hallucode.metrics.alerts import alert_scores, always_correct_baseline
from hallucode.metrics.multilabel import evaluate


def test_exact_set_accuracy_and_per_class_counts():
    refs = [frozenset({CORRECT}), frozenset({RUNTIME}), frozenset({FUNCTIONAL})]
    preds = [frozenset({CORRECT}), frozenset({FUNCTIONAL}), frozenset({FUNCTIONAL})]
    report = evaluate(refs, preds)
    assert report.exact_set_correct == 2
    assert report.exact_set_accuracy == 2 / 3
    runtime = report.score(RUNTIME)
    assert (runtime.tp, runtime.fp, runtime.fn, runtime.tn) == (0, 0, 1, 2)
    functional = report.score(FUNCTIONAL)
    assert (functional.tp, functional.fp, functional.fn) == (1, 1, 0)


def test_precision_undefined_without_alerts_stays_none():
    refs = [frozenset({CORRECT}), frozenset({CORRECT})]
    preds = [frozenset({CORRECT}), frozenset({CORRECT})]
    scores = alert_scores(refs, preds)
    assert scores.precision is None
    assert scores.informedness is None
    baseline = always_correct_baseline(refs)
    assert baseline["alert_precision"] is None
    assert baseline["exact_set_accuracy"] == 1.0


def test_macro_f1_uses_declared_undefined_policy():
    refs = [frozenset({SYNTAX})]
    preds = [frozenset({SYNTAX})]
    report = evaluate(refs, preds)
    assert report.macro_f1() == 0.25
    assert report.macro_f1(undefined=None) == 1.0


def test_three_aggregations_differ_for_disagreeing_responses():
    responses = [frozenset({FUNCTIONAL}), frozenset({RUNTIME}), frozenset({SYNTAX})]
    assert majority_labels(responses) == frozenset()
    assert majority_alert(responses) is True
    assert majority_set(responses) is None


def test_majority_labels_requires_two_votes_and_keeps_overlap():
    responses = [frozenset({FUNCTIONAL, RUNTIME}), frozenset({FUNCTIONAL}), frozenset({SYNTAX})]
    assert majority_labels(responses) == frozenset({FUNCTIONAL})
    assert majority_set(responses) is None


def test_all_labels_vocabulary_is_frozen():
    assert ALL_LABELS == ("correct", "functional", "runtime", "syntax")
