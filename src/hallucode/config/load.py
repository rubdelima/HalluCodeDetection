"""YAML loading with `extends`, recursive merge, cycle detection and path roots."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import Field, model_validator

from .common import (
    ProjectConfig,
    ResourcesConfig,
    RunConfig,
    StrictModel,
    UiConfig,
)
from .data import DataConfig
from .experiments import (
    AnalysisConfig,
    DetectionConfig,
    GenerationConfig,
    RationalesConfig,
    RevisionConfig,
    StaticConfig,
    ToolsConfig,
)
from .models import ModelRef
from .training import TrainingConfig


class ConfigError(ValueError):
    """Configuration or input contract violation (CLI exit code 2)."""


class RootConfig(StrictModel):
    project: ProjectConfig = Field(default_factory=ProjectConfig)
    run: RunConfig = Field(default_factory=RunConfig)
    ui: UiConfig = Field(default_factory=UiConfig)
    resources: ResourcesConfig = Field(default_factory=ResourcesConfig)
    models: dict[str, ModelRef] = Field(default_factory=dict)
    model_ids: tuple[str, ...] = ()
    data: DataConfig = Field(default_factory=DataConfig)
    generation: GenerationConfig = Field(default_factory=GenerationConfig)
    rationales: RationalesConfig = Field(default_factory=RationalesConfig)
    detection: DetectionConfig = Field(default_factory=DetectionConfig)
    static: StaticConfig = Field(default_factory=StaticConfig)
    tools: ToolsConfig = Field(default_factory=ToolsConfig)
    revision: RevisionConfig = Field(default_factory=RevisionConfig)
    training: TrainingConfig = Field(default_factory=TrainingConfig)
    analysis: AnalysisConfig = Field(default_factory=AnalysisConfig)

    @model_validator(mode="after")
    def _validate_models(self) -> "RootConfig":
        unknown = [mid for mid in self.model_ids if mid not in self.models]
        if unknown:
            raise ValueError(f"model_ids select unknown models: {unknown}")
        return self

    def resolve_models(self, override: tuple[str, ...] = ()) -> tuple[str, ...]:
        selected = tuple(override) or self.model_ids
        if not selected:
            raise ConfigError("no model selected: set model_ids in the YAML or pass --model")
        unknown = [mid for mid in selected if mid not in self.models]
        if unknown:
            raise ConfigError(f"unknown model ids {unknown}; known: {sorted(self.models)}")
        return selected

    def with_paths(self, root: Path) -> "RootConfig":
        """Return a copy whose file paths are absolute against the project root."""
        data = self.data.model_copy(
            update={
                name: root / value
                for name, value in self.data.model_dump().items()
                if name.endswith("_file") and value is not None
            }
        )
        analysis = self.analysis.model_copy(
            update={
                "input_dir": str(root / self.analysis.input_dir),
                "output_dir": str(root / self.analysis.output_dir),
            }
        )
        return self.model_copy(
            update={
                "project": self.project.model_copy(update={"root": root}),
                "run": self.run.model_copy(update={"output_dir": root / self.run.output_dir}),
                "data": data,
                "analysis": analysis,
            }
        )


def find_project_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / "pyproject.toml").is_file():
            return candidate
    return Path.cwd()


def _read_yaml(path: Path) -> dict:
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except FileNotFoundError as exc:
        raise ConfigError(f"configuration file not found: {path}") from exc
    except yaml.YAMLError as exc:
        raise ConfigError(f"invalid YAML in {path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise ConfigError(f"{path} must contain a mapping at the top level")
    return raw


def _merge(base: dict, child: dict) -> dict:
    result = dict(base)
    for key, value in child.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _merge(result[key], value)
        else:
            result[key] = value
    return result


def raw_config(path: Path, _chain: tuple[Path, ...] = ()) -> dict:
    path = path.resolve()
    if path in _chain:
        chain = " -> ".join(str(item.name) for item in (*_chain, path))
        raise ConfigError(f"cycle in `extends`: {chain}")
    raw = _read_yaml(path)
    parent = raw.pop("extends", None)
    if parent is None:
        return raw
    parent_path = (path.parent / str(parent)).resolve()
    return _merge(raw_config(parent_path, (*_chain, path)), raw)


def load_config(path: str | Path, *, root: Path | None = None) -> RootConfig:
    config_path = Path(path).expanduser()
    if not config_path.is_file():
        raise ConfigError(f"configuration file not found: {config_path}")
    project_root = root or find_project_root(config_path.resolve().parent)
    try:
        config = RootConfig.model_validate(raw_config(config_path))
    except ConfigError:
        raise
    except Exception as exc:  # pydantic ValidationError
        raise ConfigError(f"invalid configuration {config_path}: {exc}") from exc
    return config.with_paths(project_root.resolve())
