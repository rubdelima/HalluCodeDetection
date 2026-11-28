"""One Optuna trial: execute a candidate and persist its TrialResult row."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from hallucode.domain.training import COMPLETE, FAIL, TrialResult
from hallucode.observability.events import CHECKPOINT_SAVED, SAMPLE_FAILED
from hallucode.storage.jsonl import JsonlWriter

OBJECTIVE_KEYS: dict[str, str] = {
    "accuracy": "accuracy",
    "macro_f1": "macro_f1",
    "macro_recall": "macro_recall",
}


def metric_value(metrics: dict, target: str) -> float:
    """Read the configured validation objective from a candidate's metrics."""
    key = OBJECTIVE_KEYS.get(str(target))
    if key is None:
        raise ValueError(f"unsupported search objective {target!r}")
    value = metrics.get(key)
    if value is None:
        raise ValueError(f"trial metrics do not contain the configured objective {target!r}")
    return float(value)


def trial_row(result: TrialResult) -> dict:
    """Serialisable row: the frozen TrialResult plus the persisted status vocabulary."""
    payload = asdict(result)
    payload["status"] = "ok" if result.state == COMPLETE else "fail"
    return payload


def build_objective(
    run_trial,
    *,
    target: str,
    trials_path: Path | str,
    emit=None,
    records: list[TrialResult] | None = None,
):
    """Wrap ``run_trial(trial_id, params) -> payload`` into an Optuna objective.

    ``payload`` must contain ``metrics`` and may contain ``adapter_path`` and
    ``checkpoint``; a failing trial persists a FAIL row and re-raises so the
    search marks the Optuna trial FAIL instead of silently dropping it.
    """
    path = Path(trials_path)

    def _persist(result: TrialResult) -> None:
        with JsonlWriter(path) as writer:
            writer.write(trial_row(result))

    def objective(trial, params: dict) -> float:
        trial_id = int(trial.number)
        try:
            payload = run_trial(trial_id, dict(params))
            value = metric_value(payload["metrics"], target)
        except Exception as exc:
            result = TrialResult(
                trial_id=trial_id,
                params=dict(params),
                state=FAIL,
                error=f"{type(exc).__name__}: {exc}"[:2000],
            )
            _persist(result)
            if records is not None:
                records.append(result)
            if emit is not None:
                emit(SAMPLE_FAILED, trial=trial_id, error=result.error)
            raise
        result = TrialResult(
            trial_id=trial_id,
            params=dict(params),
            state=COMPLETE,
            objective=value,
            metrics=dict(payload.get("metrics") or {}),
            adapter_path=payload.get("adapter_path"),
        )
        _persist(result)
        if records is not None:
            records.append(result)
        if emit is not None:
            emit(CHECKPOINT_SAVED, trial=trial_id, objective=value,
                 adapter_path=result.adapter_path, metrics=dict(result.metrics))
        return value

    return objective


def best_result(records: list[TrialResult]) -> TrialResult | None:
    """Highest validation objective among COMPLETE rows; FAIL rows never win."""
    ranked = [row for row in records if row.state == COMPLETE and row.objective is not None]

    def key(row: TrialResult) -> float:
        objective = row.objective
        assert objective is not None, "the filter above keeps only scored COMPLETE rows"
        return objective

    return max(ranked, key=key) if ranked else None
