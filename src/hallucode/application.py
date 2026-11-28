"""Composition root: resolve configuration, session and the selected activity."""

from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from pathlib import Path

from hallucode.config.load import ConfigError, RootConfig

COMMANDS: dict[str, str] = {
    "generate": "hallucode.generation.run:run",
    "rationalize": "hallucode.rationales.run:run",
    "train": "hallucode.training.command:run",
    "detect": "hallucode.detection.command:run",
    "static": "hallucode.tools.command:run",
    "feedback": "hallucode.detection.command:run_feedback",
    "revise": "hallucode.revision.command:run",
}

NEEDS_MODELS = {"generate", "rationalize", "train", "detect", "feedback", "revise"}

# Commands whose default output directory is the scientific one; explicit limits and
# model overrides may only be written there by a smoke profile.
OVERRIDE_FLAGS = ("model", "limit", "retry")


@dataclass
class Options:
    command: str
    config: RootConfig
    models: tuple[str, ...] = ()
    limit: int | None = None
    retry: bool = False
    no_ui: bool = False
    log_level: str | None = None
    extra: dict = field(default_factory=dict)

    @property
    def project_root(self) -> Path:
        return self.config.project.root or Path.cwd()

    @property
    def output_dir(self) -> Path:
        return self.config.run.output_dir


def check_overrides(options: Options, overrides_used: bool) -> None:
    """A limited run must never write into the full scientific destination."""
    if overrides_used and not options.config.run.smoke:
        raise ConfigError(
            "explicit --model/--limit/--retry overrides require run.smoke: true "
            f"so they write to an isolated destination (current: {options.output_dir})"
        )


def load_command(command: str):
    try:
        module_path, attribute = COMMANDS[command].split(":")
    except KeyError as exc:
        raise ConfigError(f"unknown command {command!r}") from exc
    module = importlib.import_module(module_path)
    return getattr(module, attribute)


def select_models(config: RootConfig, requested: tuple[str, ...]) -> tuple[str, ...]:
    return config.resolve_models(tuple(requested))


def build_options(
    command: str,
    config: RootConfig,
    *,
    model: tuple[str, ...] = (),
    limit: int | None = None,
    retry: bool = False,
    no_ui: bool = False,
    log_level: str | None = None,
) -> Options:
    options = Options(
        command=command,
        config=config,
        limit=limit,
        retry=retry,
        no_ui=no_ui or config.ui.no_ui,
        log_level=log_level,
    )
    overrides_used = bool(model or limit is not None or retry)
    check_overrides(options, overrides_used)
    if command in NEEDS_MODELS:
        options.models = select_models(config, model)
    return options


def execute(options: Options) -> int:
    """Run one command inside a fully observable session."""
    from hallucode.runtime.context import Interrupted, RunSession

    activity = load_command(options.command)
    run_config = options.config.run
    ui_config = options.config.ui.model_copy(
        update={
            "no_ui": options.no_ui,
            "log_level": options.log_level or options.config.ui.log_level,
        }
    )
    resolved = options.config.model_dump(mode="json")
    with RunSession(run_config, ui_config, resolved_config=resolved) as session:
        try:
            with session.catching_interrupt():
                code = activity(options.config, options, session)
        except Interrupted:
            session.finish("run_interrupted")
            return 130
    failures = getattr(session.state, "failed", 0)
    if options.config.run.strict and failures:
        return 1
    return int(code or 0)
