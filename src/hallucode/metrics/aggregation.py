"""Three deliberately different aggregations; never hidden behind one default."""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence

from hallucode.domain.candidates import ERROR_LABELS


def majority_labels(responses: Sequence[frozenset[str]], *, minimum: int = 2) -> frozenset[str]:
    """Label present in at least `minimum` responses (RQ1/RQ2 aggregation)."""
    votes: Counter[str] = Counter()
    for labels in responses:
        votes.update(labels)
    return frozenset(label for label, count in votes.items() if count >= minimum)


def majority_alert(responses: Sequence[frozenset[str]], *, minimum: int = 2) -> bool:
    """Direct vote on the binary error indicator (historical analyses only)."""
    votes = sum(1 for labels in responses if labels & set(ERROR_LABELS))
    return votes >= minimum


def majority_set(responses: Sequence[frozenset[str]]) -> frozenset[str] | None:
    """Whole-set majority; None when no two responses agree on the same set."""
    counts = Counter(responses)
    label_set, count = counts.most_common(1)[0]
    return frozenset(label_set) if count >= 2 and count > len(responses) - count else None
