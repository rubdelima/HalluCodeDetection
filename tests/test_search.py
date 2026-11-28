"""Unit tests: finite grid enumeration, persistent TPE resume, ownership and failure semantics."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from hallucode.config.load import RootConfig
from hallucode.config.data import DataConfig
from hallucode.config.training import TrainingConfig
from hallucode.domain.training import COMPLETE, FAIL, TrialResult
import types

from hallucode.storage.jsonl import read_jsonl
from hallucode.training import command, objective, run, search


def _training(trials: int = 2, grid: dict | None = None) -> TrainingConfig:
    return TrainingConfig(search={"trials": trials, "study_name": "unit", "grid": grid or {}})


def _open(path, name: str = "unit"):
    import optuna

    return optuna.create_study(
        study_name=name,
        storage=f"sqlite:///{path.resolve()}",
        direction="maximize",
        load_if_exists=True,
    )


def _constant_objective(calls: list) -> callable:
    def run(trial, params):
        calls.append(params)
        return float(params.get("lora_r", 1))

    return run


def test_build_space_enumerates_finite_cartesian_product():
    space = search.build_space(
        _training(4, {"lora_r": [4, 8], "loss": ["standard", "label_weighted"]})
    )
    assert len(space["points"]) == 4
    assert space["names"] == ("lora_r", "loss")
    assert {point["lora_r"] for point in space["points"]} == {4, 8}
    assert len({search.params_key(point) for point in space["points"]}) == 4
    single = search.build_space(_training(1))
    assert single["points"] == (search.default_params(_training(1)),)


def test_build_space_rejects_unknown_and_empty_axes():
    with pytest.raises(search.SearchError, match="unknown"):
        search.build_space(_training(1, {"lora_rank": [4]}))
    with pytest.raises(search.SearchError, match="empty"):
        search.build_space(_training(1, {"lora_r": []}))


def test_apply_params_overrides_flat_names_only():
    training = _training(2, {"lora_r": [8], "learning_rate": [5e-5], "loss": ["label_weighted"]})
    applied = search.apply_params(training, {"lora_r": 8, "learning_rate": 5e-5,
                                             "loss": "label_weighted", "label_weight": 3.0})
    assert applied.lora.r == 8
    assert applied.learning_rate == pytest.approx(5e-5)
    assert applied.loss == "label_weighted"
    assert applied.lora.alpha == training.lora.alpha
    with pytest.raises(search.SearchError, match="unknown"):
        search.apply_params(training, {"r": 8})


def test_run_search_persists_resumes_and_never_repeats_complete_trials(tmp_path):
    database = tmp_path / "study.db"
    calls: list[dict] = []
    summary = search.run_search(
        _training(2, {"lora_r": [4, 8]}), storage_path=database, seed=7,
        objective=_constant_objective(calls),
    )
    assert summary == {"study": "unit", "counted": 2, "completed": 2, "failed": 0}
    assert len(calls) == 2 and database.exists()
    again = search.run_search(_training(2, {"lora_r": [4, 8]}), storage_path=database, seed=7,
                              objective=_constant_objective(calls))
    assert again["completed"] == 2 and len(calls) == 2
    with pytest.raises(search.SearchExhausted, match="exhausted"):
        search.run_search(_training(3, {"lora_r": [4, 8]}), storage_path=database, seed=7,
                          objective=_constant_objective(calls))
    assert len(calls) == 2


def test_finite_space_exhaustion_is_a_clear_error_not_a_loop(tmp_path):
    calls: list[dict] = []
    with pytest.raises(search.SearchExhausted, match="finite grid exhausted"):
        search.run_search(_training(5, {"lora_r": [4, 8]}), storage_path=tmp_path / "s.db",
                          seed=1, objective=_constant_objective(calls))
    assert len(calls) == 2


def test_orphan_running_is_failed_only_while_the_process_owns_the_study(tmp_path):
    database = tmp_path / "owned.db"
    study = _open(database)
    trial = study.ask()
    with search.StudyLock(database):
        with pytest.raises(search.SearchError, match="owned by another"):
            search.run_search(_training(2, {"lora_r": [4, 8]}), storage_path=database,
                              seed=1, objective=_constant_objective([]))
    assert _open(database).trials[0].state.name == "RUNNING"
    calls: list[dict] = []
    summary = search.run_search(_training(2, {"lora_r": [4, 8]}), storage_path=database,
                                seed=1, objective=_constant_objective(calls))
    assert summary["failed"] == 1 and summary["completed"] == 1
    assert _open(database).trials[0].state.name == "FAIL"
    assert trial.number == 0


def test_all_trials_failing_is_reported_as_search_failure(tmp_path):
    failing = tmp_path / "failing.db"
    trials = tmp_path / "trials.jsonl"

    def failing_trial(trial, params):
        raise RuntimeError("cuda exploded")

    with pytest.raises(search.SearchFailed, match="all 1 trials failed"):
        search.run_search(
            _training(1, {"lora_r": [4]}), storage_path=failing, seed=3,
            objective=objective.build_objective(failing_trial, target="accuracy", trials_path=trials),
        )
    rows = [json.loads(line) for line in trials.read_text().splitlines()]
    assert rows and rows[0]["status"] == "fail" and "cuda exploded" in rows[0]["error"]


def test_objective_persists_trial_rows_and_selects_the_best(tmp_path):
    trials = tmp_path / "trials.jsonl"
    records: list[TrialResult] = []

    def run(trial, params):
        return {"metrics": {"accuracy": params["lora_r"] / 10.0, "macro_f1": 0.1},
                "adapter_path": f"adapters/trial_{params['lora_r']}"}

    summary = search.run_search(
        _training(2, {"lora_r": [4, 8]}), storage_path=tmp_path / "study.db", seed=5,
        objective=objective.build_objective(run, target="accuracy", trials_path=trials,
                                            records=records),
    )
    rows = list(read_jsonl(trials))
    assert summary["completed"] == 2 and len(rows) == 2
    assert all(row["status"] == "ok" and row["state"] == COMPLETE for row in rows)
    best = objective.best_result(records)
    assert best is not None and best.adapter_path == "adapters/trial_8"
    assert best.ranked_key() <= objective.best_result(records).ranked_key()


def test_metric_value_rejects_unknown_or_missing_objectives():
    assert objective.metric_value({"macro_f1": 0.4}, "macro_f1") == 0.4
    with pytest.raises(ValueError, match="unsupported"):
        objective.metric_value({"macro_f1": 0.4}, "bleu")
    with pytest.raises(ValueError, match="do not contain"):
        objective.metric_value({}, "accuracy")


def test_failed_row_is_persisted_and_re_raised(tmp_path):
    trials = tmp_path / "trials.jsonl"
    state: list[TrialResult] = []

    def run(trial, params):
        return {"metrics": {"accuracy": None}}

    with pytest.raises(ValueError):
        objective.build_objective(run, target="accuracy", trials_path=trials,
                                  records=state)(types.SimpleNamespace(number=0), {"lora_r": 4})
    assert state[0].state == FAIL and json.loads(trials.read_text().splitlines()[-1])["status"] == "fail"


def test_command_run_search_writes_paths_trials_and_retention(monkeypatch, tmp_path):
    fixture = Path(__file__).parent / "fixtures" / "training.jsonl"
    training = TrainingConfig(mode="search", base_model="tiny/base", max_steps=1,
                              search={"trials": 2, "study_name": "cmd", "objective": "accuracy",
                                      "max_saved_models": 1, "grid": {"lora_r": [4, 8]}})
    config = RootConfig(training=training, data=DataConfig(training_file=fixture))
    prepared = run.Prepared(base_ref="tiny/base", tokenizer=None, train=(), validation=(),
                            train_rows=1, validation_rows=1)
    monkeypatch.setattr(run, "prepare", lambda *args, **kwargs: prepared)

    def fake_train(config, session, prepared, params, *, adapters_dir, trial_id=0, **kwargs):
        directory = Path(adapters_dir) / f"trial_{trial_id:04d}"
        directory.mkdir(parents=True, exist_ok=True)
        return {"metrics": {"accuracy": params["lora_r"] / 10.0}, "adapter_path": str(directory)}

    monkeypatch.setattr(run, "train_candidate", fake_train)
    session = types.SimpleNamespace(output_dir=tmp_path, emit=lambda *args, **kwargs: None)
    assert command.run(config, types.SimpleNamespace(models=()), session) == 0
    paths = command.training_paths(session)
    assert paths.study_db.exists() and paths.results.exists()
    rows = list(read_jsonl(paths.trials))
    assert [row["status"] for row in rows] == ["ok", "ok"]
    result = list(read_jsonl(paths.results))[0]
    assert result["objective_value"] == 0.8
    assert [p.name for p in paths.adapters.iterdir()] == [f"trial_{result['selected_trial']:04d}"]
