"""``train`` command: compose configuration, options and session around the pipeline."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from hallucode.config.load import RootConfig
from hallucode.domain.judgments import Rationale
from hallucode.domain.training import COMPLETE, TrialResult
from hallucode.storage.jsonl import JsonlWriter, read_jsonl
from hallucode.training import objective, retention, search
from hallucode.training import run as pipeline


@dataclass(frozen=True)
class TrainingPaths:
    root: Path
    study_db: Path
    trials: Path
    adapters: Path
    results: Path


def training_paths(session) -> TrainingPaths:
    root = Path(session.output_dir) / "training"
    paths = TrainingPaths(root, root / "study.db", root / "trials.jsonl",
                          root / "adapters", root / "results.jsonl")
    paths.adapters.mkdir(parents=True, exist_ok=True)
    return paths


def load_records(config: RootConfig) -> list[dict]:
    """Load SFT records: the frozen training JSONL, or the corpus when it is null."""
    rows = (
        [dict(row) for row in read_jsonl(config.data.training_file)]
        if config.data.training_file is not None
        else _records_from_corpus(config)
    )
    if not rows:
        raise ValueError("no training records: the training file and the corpus produced none")
    return rows


def _records_from_corpus(config: RootConfig) -> list[dict]:
    """Join candidates + rationales + task prompts, keeping train and validation only."""
    from hallucode.storage.legacy import (
        candidate_from_row,
        rationale_from_row,
        reference_from_row,
        task_spec_from_row,
    )

    splits_payload = json.loads(Path(config.data.splits_file).read_text(encoding="utf-8"))
    splits = splits_payload.get("task_splits") or splits_payload.get("splits") or splits_payload
    tasks = {spec.task_id: spec for spec in (task_spec_from_row(row) for row in read_jsonl(config.data.tasks_file))}
    rationales: dict[str, Rationale] = {}
    for row in read_jsonl(config.data.rationales_file):
        parsed = rationale_from_row(row)
        current = rationales.get(parsed.candidate_id)
        if current is None or (parsed.status == "ok" and current.status != "ok"):
            rationales[parsed.candidate_id] = parsed
    records: list[dict] = []
    for row in read_jsonl(config.data.candidates_file):
        candidate = candidate_from_row(row)
        split = str(splits.get(candidate.task_id, ""))
        task = tasks.get(candidate.task_id)
        rationale = rationales.get(candidate.candidate_id)
        if split not in {"train", "validation"} or task is None or rationale is None:
            continue
        reference = reference_from_row(row)
        levels = [{"level": item.level, "explanation": item.explanation} for item in rationale.explanations]
        records.append({
            "task_id": candidate.task_id, "split": split, "candidate_id": candidate.candidate_id,
            "generator": candidate.generator, "prompt": task.prompt, "entry_point": task.entry_point,
            "completion_mode": task.completion_mode, "response": candidate.response,
            "reference_labels": sorted(reference.labels), "explanations": levels,
            "target": json.dumps({"levels": levels}, ensure_ascii=False),
        })
    return records


def _write_rows(path: Path, rows: list[dict]) -> None:
    with JsonlWriter(path) as writer:
        writer.write_many(rows)


def _persisted_trials(path: Path) -> list[dict]:
    if not Path(path).exists():
        return []
    return [row for row in read_jsonl(path) if row.get("status") == "ok" and row.get("objective") is not None]


def _retained(rows: list[dict]) -> list[retention.Retained]:
    entries = []
    for row in rows:
        directory = Path(str(row.get("adapter_path") or ""))
        merged = directory.with_name(f"{directory.name}__merged")
        paths = (directory, merged) if merged.is_dir() else (directory,)
        entries.append(retention.Retained(str(row.get("trial_id")), float(row["objective"]), paths))
    return entries


def _max_new_tokens(config: RootConfig, options) -> int:
    for reference in (*options.models, config.training.base_model):
        model = config.models.get(reference) if reference else None
        if model is not None and model.max_tokens:
            return int(model.max_tokens)
    return 128


def _run_trial(config, session, prepared, paths, max_new_tokens):
    def trial_runner(trial_id: int, params: dict) -> dict:
        return pipeline.train_candidate(
            config, session, prepared, params,
            adapters_dir=paths.adapters, trial_id=trial_id, max_new_tokens=max_new_tokens,
        )
    return trial_runner


def run(config: RootConfig, options, session) -> int:
    """Entry point used by ``hallucode.application``: return 0 on success, raise otherwise."""
    training = config.training
    paths = training_paths(session)
    prepared = pipeline.prepare(config, session, load_records(config),
                                base_ref=pipeline.resolve_base_model(config, tuple(options.models)))
    max_new_tokens = _max_new_tokens(config, options)
    target = training.search.objective
    session.emit("training_started", mode=training.mode, base_model=prepared.base_ref,
                 study=training.search.study_name, train_rows=prepared.train_rows,
                 validation_rows=prepared.validation_rows)
    trial_runner = _run_trial(config, session, prepared, paths, max_new_tokens)
    if training.mode == "single":
        params = search.default_params(training)
        payload = trial_runner(0, params)
        result = TrialResult(0, dict(params), COMPLETE, objective.metric_value(payload["metrics"], target),
                             dict(payload["metrics"]), payload.get("adapter_path"))
        _write_rows(paths.trials, [objective.trial_row(result)])
        summary = {"study": "single", "counted": 1, "completed": 1, "failed": 0}
    else:
        records: list[TrialResult] = []
        wrapped = objective.build_objective(trial_runner, target=target, trials_path=paths.trials,
                                            emit=session.emit, records=records)
        summary = search.run_search(training, storage_path=paths.study_db,
                                    seed=int(config.run.seed), objective=wrapped)
    rows = _persisted_trials(paths.trials)
    if not rows:
        raise RuntimeError("no COMPLETE trial row was persisted; refusing to select a model")
    best_row = max(rows, key=lambda row: float(row["objective"]))
    selected = Path(str(best_row.get("adapter_path")))
    scope = retention.RetentionScope(paths.adapters)
    retention.retain(scope, _retained(rows), int(training.search.max_saved_models), protected=(selected,))
    _write_rows(paths.results, [{
        "study": summary["study"], "base_model": prepared.base_ref,
        "selected_trial": best_row.get("trial_id"), "adapter_path": best_row.get("adapter_path"),
        "save_format": training.save_format, "objective_target": target,
        "objective_value": best_row.get("objective"), "metrics": best_row.get("metrics") or {},
        "params": best_row.get("params") or {}, "counted_trials": summary["counted"],
        "completed_trials": summary["completed"], "failed_trials": summary["failed"],
        "rows": len(rows),
    }])
    return 0
