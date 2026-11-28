"""Persistent finite Optuna search: TPE + SQLite, explicit seed, no repetition, clear exhaustion."""

from __future__ import annotations

import fcntl
import json
from itertools import product
from pathlib import Path

from hallucode.config.training import TrainingConfig
from hallucode.domain.training import COMPLETE, FAIL

GRID_KEYS: tuple[str, ...] = (
    "lora_r",
    "lora_alpha",
    "lora_dropout",
    "learning_rate",
    "epochs",
    "loss",
    "label_weight",
)

DEFAULT_PARAMS = {
    "lora_r": lambda training: training.lora.r,
    "lora_alpha": lambda training: training.lora.alpha,
    "lora_dropout": lambda training: training.lora.dropout,
    "learning_rate": lambda training: training.learning_rate,
    "epochs": lambda training: training.epochs,
    "loss": lambda training: training.loss,
    "label_weight": lambda training: training.label_weight,
}


class SearchError(RuntimeError):
    """Invalid search configuration or contradictory persisted study state."""


class SearchExhausted(SearchError):
    """The finite grid has no point left to evaluate."""


class SearchFailed(SearchError):
    """Every executed trial failed; there is no trained model."""


def default_params(training: TrainingConfig) -> dict:
    return {name: getter(training) for name, getter in DEFAULT_PARAMS.items()}


def params_key(params: dict) -> str:
    return json.dumps(params, sort_keys=True, separators=(",", ":"), default=str)


def build_space(training: TrainingConfig) -> dict:
    """Enumerate the finite Cartesian product of the configured flat grid."""
    grid = dict(training.search.grid or {})
    unknown = set(grid) - set(GRID_KEYS)
    if unknown:
        raise SearchError(f"unknown training.search.grid keys: {sorted(unknown)}")
    names = tuple(name for name in GRID_KEYS if name in grid)
    if not names:
        return {"names": (), "choices": {}, "points": (default_params(training),)}
    choices: dict[str, tuple] = {}
    for name in names:
        values = grid[name]
        if isinstance(values, (str, bytes)) or not isinstance(values, (list, tuple)):
            raise SearchError(f"training.search.grid[{name!r}] must be a list of values")
        unique = tuple(dict.fromkeys(values))
        if not unique:
            raise SearchError(f"training.search.grid[{name!r}] is empty")
        choices[name] = unique
    points = tuple(
        dict(zip(names, combination)) for combination in product(*(choices[name] for name in names))
    )
    return {"names": names, "choices": choices, "points": points}


def apply_params(training: TrainingConfig, params: dict) -> TrainingConfig:
    """Apply flat search parameters on top of the configured training values."""
    unknown = set(params) - set(GRID_KEYS)
    if unknown:
        raise SearchError(f"unknown training parameter overrides: {sorted(unknown)}")
    merged = {**default_params(training), **params}
    lora = training.lora.model_copy(
        update={"r": int(merged["lora_r"]), "alpha": int(merged["lora_alpha"]),
                "dropout": float(merged["lora_dropout"])}
    )
    return training.model_copy(
        update={"lora": lora, "learning_rate": float(merged["learning_rate"]),
                "epochs": float(merged["epochs"]), "loss": str(merged["loss"]),
                "label_weight": float(merged["label_weight"])}
    )


def suggest(trial, space: dict) -> dict:
    if not space["names"]:
        return dict(space["points"][0])
    names = space["names"]
    return {name: trial.suggest_categorical(name, list(space["choices"][name])) for name in names}


class StudyLock:
    """Exclusive owner of one SQLite study for the lifetime of the search."""

    def __init__(self, path: Path):
        self.path = Path(str(path) + ".lock")
        self._handle = None

    def __enter__(self) -> "StudyLock":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._handle = self.path.open("a+")
        try:
            fcntl.flock(self._handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            self._handle.close()
            self._handle = None
            raise SearchError(f"study {self.path} is owned by another live process") from exc
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if self._handle is not None:
            fcntl.flock(self._handle.fileno(), fcntl.LOCK_UN)
            self._handle.close()
            self._handle = None


def mark_orphans_failed(study) -> int:
    """Fail RUNNING trials left by a dead process; only an owner may call this."""
    from optuna.trial import TrialState  # noqa: PLC0415

    orphans = study.get_trials(deepcopy=False, states=(TrialState.RUNNING,))
    for trial in orphans:
        study.tell(trial.number, state=TrialState.FAIL)
    return len(orphans)


def _states(study) -> tuple[int, int, set[str]]:
    from optuna.trial import TrialState  # noqa: PLC0415

    trials = [t for t in study.get_trials(deepcopy=False) if t.state in (TrialState.COMPLETE, TrialState.FAIL)]
    used = {params_key(trial.params) for trial in trials}
    completed = sum(trial.state is TrialState.COMPLETE for trial in trials)
    return completed, len(trials) - completed, used


def run_search(training: TrainingConfig, *, storage_path: Path, seed: int, objective) -> dict:
    """Run the objective over the finite space, persisting every trial and never repeating one."""
    from optuna.trial import TrialState  # noqa: PLC0415

    space = build_space(training)
    budget = int(training.search.trials)
    import optuna  # noqa: PLC0415

    with StudyLock(Path(storage_path)):
        Path(storage_path).parent.mkdir(parents=True, exist_ok=True)
        study = optuna.create_study(
            study_name=training.search.study_name,
            storage=f"sqlite:///{Path(storage_path).resolve()}",
            direction="maximize",
            sampler=optuna.samplers.TPESampler(seed=int(seed)),
            load_if_exists=True,
        )
        mark_orphans_failed(study)
        completed, failed, used = _states(study)
        streak = 0
        cap = max(20, 2 * len(space["points"]))
        while completed + failed < budget:
            pending = [point for point in space["points"] if params_key(point) not in used]
            if not pending:
                raise SearchExhausted(
                    f"finite grid exhausted after {len(space['points'])} points, budget {budget}"
                )
            trial = study.ask()
            params = suggest(trial, space)
            key = params_key(params)
            if key in used:
                study.tell(trial, state=TrialState.PRUNED)
                streak += 1
                if streak >= cap:
                    raise SearchError("Optuna repeatedly suggested already evaluated configurations")
                continue
            streak = 0
            try:
                value = objective(trial, params)
            except Exception as exc:  # noqa: BLE001 - persisted as a FAIL trial
                trial.set_user_attr("error", f"{type(exc).__name__}: {exc}"[:2000])
                study.tell(trial, state=TrialState.FAIL)
                failed += 1
            else:
                study.tell(trial, value)
                completed += 1
            used.add(key)
        if not completed:
            raise SearchFailed(f"all {failed} trials failed; no trained model to select")
        return {
            "study": training.search.study_name,
            "counted": completed + failed,
            "completed": completed,
            "failed": failed,
        }
