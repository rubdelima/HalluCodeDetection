"""Per-activity parameters: generation, rationales, detection, static, revision."""

from __future__ import annotations

from pydantic import Field, model_validator

from .common import StrictModel

TOOL_NAMES = ("compile", "pyright", "ruff", "pylint", "semgrep", "crosshair")


class GenerationConfig(StrictModel):
    temperature: float = Field(default=0.2, ge=0, le=2)
    max_tokens: int = Field(default=2048, ge=1)
    context_tokens: int | None = Field(default=None, ge=128)
    benchmarks: tuple[str, ...] = ("humaneval", "mbpp")
    task_ids: tuple[str, ...] = ()
    task_limit: int | None = Field(default=None, ge=1)
    overwrite: bool = False


class RationalesConfig(StrictModel):
    temperature: float = Field(default=0.0, ge=0, le=2)
    max_tokens: int = Field(default=1024, ge=1)
    candidate_limit: int | None = Field(default=None, ge=1)


class DetectionConfig(StrictModel):
    responses_per_candidate: int = Field(default=3, ge=1, le=10)
    temperature: float = Field(default=0.0, ge=0, le=2)
    max_tokens: int = Field(default=1024, ge=1)
    limit: int | None = Field(default=None, ge=1)
    only_errors: bool = False
    split: str = "test"
    with_feedback: bool = False


class ToolsConfig(StrictModel):
    enabled: tuple[str, ...] = ("compile", "pyright")
    pyright_after_compile: bool = True
    timeout_seconds: float = Field(default=60.0, gt=0)
    pyright_python_version: str = "3.12"
    extra_rules: tuple[str, ...] = ()

    @model_validator(mode="after")
    def _known_tools(self) -> "ToolsConfig":
        unknown = set(self.enabled) - set(TOOL_NAMES)
        if unknown:
            raise ValueError(f"unknown tools: {sorted(unknown)}")
        if "compile" not in self.enabled and self.pyright_after_compile:
            raise ValueError("pyright_after_compile requires `compile` in tools.enabled")
        return self


class StaticConfig(StrictModel):
    tools: tuple[str, ...] = ("compile", "pyright")
    limit: int | None = Field(default=None, ge=1)
    timeout_seconds: float = Field(default=60.0, gt=0)
    split: str = "all"
    pyright_python_version: str = "3.12"

    @model_validator(mode="after")
    def _known_tools(self) -> "StaticConfig":
        unknown = set(self.tools) - set(TOOL_NAMES)
        if unknown:
            raise ValueError(f"unknown tools: {sorted(unknown)}")
        return self


class RevisionConfig(StrictModel):
    protocol: str = "single"
    task_limit: int | None = Field(default=None, ge=1)
    max_rounds: int = Field(default=3, ge=1, le=10)
    generation_temperature: float = Field(default=0.0, ge=0, le=2)
    review_temperature: float = Field(default=0.0, ge=0, le=2)
    oracle_timeout_seconds: float = Field(default=60.0, gt=0)
    benchmarks: tuple[str, ...] = ("humaneval",)

    @model_validator(mode="after")
    def _protocol(self) -> "RevisionConfig":
        if self.protocol not in {"single", "dual"}:
            raise ValueError("revision.protocol must be `single` or `dual`")
        return self


class AnalysisConfig(StrictModel):
    input_dir: str = "data/processed"
    output_dir: str = "runs/analysis"
    draws: int = 10000
    seed: int = 42
