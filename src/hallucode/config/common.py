"""Operational configuration shared by every activity."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StrictModel(BaseModel):
    """Every configuration object rejects unknown keys."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class RunConfig(StrictModel):
    name: str = "run"
    output_dir: Path = Path("runs/default")
    seed: int = 42
    strict: bool = False
    smoke: bool = False
    overwrite: bool = False

    @field_validator("output_dir")
    @classmethod
    def _not_root(cls, value: Path) -> Path:
        if str(value).strip() in {"", "."}:
            raise ValueError("run.output_dir must name a directory")
        return value


class UiConfig(StrictModel):
    no_ui: bool = False
    refresh_per_second: float = Field(default=8.0, gt=0, le=60)
    log_level: str = "INFO"


class ResourcesConfig(StrictModel):
    local_concurrency: int = Field(default=1, ge=1, le=64)
    tool_concurrency: int = Field(default=2, ge=1, le=16)
    hosted_concurrency: int = Field(default=4, ge=1, le=64)
    retry_attempts: int = Field(default=3, ge=1, le=10)
    retry_backoff_seconds: float = Field(default=2.0, ge=0, le=60)


class ProjectConfig(StrictModel):
    """Root marker; paths resolve against the repository root, not the CWD."""

    root: Path | None = None
    benchmark_version: str = "evalplus-human-eval-plus/mbpp-plus"
