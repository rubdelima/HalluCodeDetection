"""Named cohort selections over the frozen corpus.

Every selection states its join explicitly.  Candidate identity is the legacy
``benchmark:benchmark_id:generator`` string, never a row position: the packaged
files are not mutually sorted.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from collections.abc import Iterable, Sequence

from hallucode.metrics.aggregation import majority_labels, majority_set

from analysis.inputs import CandidateRow, DetectionRow, FeedbackRow, RevisionRecord, SampleRow

MIN_VOTES = 2
EXPECTED_VOTES = 3
TEST = "test"


def test_tasks(splits: dict[str, str]) -> frozenset[str]:
    return frozenset(task for task, split in splits.items() if split == TEST)


def test_samples(original: tuple[tuple[CandidateRow, ...], tuple[SampleRow, ...], dict[str, str]]) -> tuple[SampleRow, ...]:
    candidates, samples, splits = original
    tasks = test_tasks(splits)
    keys = {candidate.key for candidate in candidates if candidate.candidate.task_id in tasks}
    return tuple(sample for sample in samples if sample.task_id in tasks and sample.key in keys)


def unique_test_candidates(original: tuple[tuple[CandidateRow, ...], tuple[SampleRow, ...], dict[str, str]]) -> tuple[CandidateRow, ...]:
    """One row per generated candidate on the held-out tasks (11 generators x 113 tasks)."""
    candidates, _, splits = original
    tasks = test_tasks(splits)
    rows = tuple(candidate for candidate in candidates if candidate.candidate.task_id in tasks)
    keys = [row.key for row in rows]
    if len(set(keys)) != len(keys):
        raise ValueError("duplicate candidate identity in the original corpus")
    return rows


def error_cohort(candidates: Iterable[CandidateRow]) -> tuple[CandidateRow, ...]:
    return tuple(row for row in candidates if row.labels - {"correct"})


@dataclass(frozen=True)
class DetectorVotes:
    """The three judge-conditioned responses of one detector on the test view."""

    detector: str
    rows: dict[str, tuple[DetectionRow, ...]]

    def keys(self) -> tuple[str, ...]:
        return tuple(sorted(key for key, votes in self.rows.items() if len(votes) == EXPECTED_VOTES))

    def labels_of(self, key: str) -> list[frozenset[str]]:
        """Stored labels per response; off-vocabulary labels stay as their own state."""
        return [frozenset(vote.unknown) or vote.labels for vote in self.rows[key]]

    def per_label_majority(self) -> dict[str, frozenset[str]]:
        """Label appears in at least two of the three responses (``majority_labels``)."""
        return {key: majority_labels(self.labels_of(key), minimum=MIN_VOTES) for key in self.keys()}

    def whole_set_majority(self) -> dict[str, frozenset[str] | None]:
        """Modal whole set; ``None`` when no two responses agree on exactly the same set."""
        return {key: majority_set(self.labels_of(key)) for key in self.keys()}

    def first_response(self) -> dict[str, frozenset[str]]:
        """Named sensitivity arm: the first stored response, not a vote."""
        return {key: self.labels_of(key)[0] for key in self.keys()}

    def off_vocabulary(self) -> dict[str, tuple[str, ...]]:
        return {key: tuple(labels) for key in self.keys() if (labels := tuple(sorted({label for vote in self.rows[key] for label in vote.unknown})))}


def detector_votes(rows: Sequence[DetectionRow]) -> dict[str, DetectorVotes]:
    grouped: dict[str, dict[str, list[DetectionRow]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        grouped[row.detector][row.key].append(row)
    return {detector: DetectorVotes(detector, {key: tuple(votes) for key, votes in keys.items()}) for detector, keys in sorted(grouped.items())}


def paired_keys(votes_a: DetectorVotes, votes_b: DetectorVotes, population: Iterable[str]) -> tuple[str, ...]:
    """Identical valid samples for both arms; missing or invalid rows drop the candidate from both."""
    wanted = set(population)
    return tuple(sorted(wanted & set(votes_a.keys()) & set(votes_b.keys())))


@dataclass(frozen=True)
class FeedbackPair:
    detector: str
    key: str
    reference: frozenset[str]
    before: frozenset[str]
    after: FeedbackRow


def feedback_pairs(feedback: tuple[tuple[FeedbackRow, ...], tuple[FeedbackRow, ...]], votes: dict[str, DetectorVotes]) -> tuple[FeedbackPair, ...]:
    """Before arm = whole-set majority of the three detections; after arm = one tool-assisted response."""
    pairs = []
    for row in (*feedback[0], *feedback[1]):
        detector = votes.get(row.detector)
        before = None if detector is None else detector.whole_set_majority().get(row.key)
        if before is not None and row.correct is not None and not row.error and row.reference:
            pairs.append(FeedbackPair(row.detector, row.key, row.reference, before, row))
    return tuple(sorted(pairs, key=lambda pair: (pair.detector, pair.key)))


@dataclass(frozen=True)
class RevisionPair:
    protocol: str
    model: str
    task_id: str
    initial: frozenset[str]
    final: frozenset[str]


def revision_pairs(revision: tuple[tuple[RevisionRecord, ...], tuple[RevisionRecord, ...], tuple[RevisionRecord, ...]]) -> tuple[tuple[RevisionPair, ...], int]:
    """Join the frozen initial-outcome CSV to the archived final labels by (protocol, model, task)."""
    single, dual, outcomes = revision
    finals = {(record.protocol, record.model, record.task_id): record.final_labels for record in (*single, *dual)}
    pairs, mismatched = [], 0
    for outcome in outcomes:
        final = finals.get((outcome.protocol, outcome.model, outcome.task_id))
        if final is None:
            continue
        mismatched += int(final != outcome.final_labels)
        pairs.append(RevisionPair(outcome.protocol, outcome.model, outcome.task_id, outcome.initial_labels, final))
    return tuple(pairs), mismatched


def static_populations(rows: Sequence) -> dict[str, tuple]:
    """``T`` = held-out test candidates; ``G`` = every unique generated program."""
    return {"T": tuple(row for row in rows if row.is_test), "G": tuple(rows)}


def task_of_key(key: str) -> str:
    """``mbpp:566:gpt-oss:20b`` -> ``Mbpp/566`` (identity -> task for clustering)."""
    benchmark, benchmark_id, _ = key.split(":", 2)
    return f"{'HumanEval' if benchmark.lower() == 'humaneval' else 'Mbpp'}/{benchmark_id}"


__all__ = [
    "DetectorVotes", "FeedbackPair", "RevisionPair", "detector_votes", "error_cohort",
    "feedback_pairs", "paired_keys", "revision_pairs", "static_populations", "task_of_key",
    "test_samples", "test_tasks", "unique_test_candidates",
]
