"""Input files, sampling rules and the task-grouped split."""

from __future__ import annotations

from pathlib import Path

from pydantic import Field, field_validator

from .common import StrictModel


class SplitConfig(StrictModel):
    seed: int = 42
    train: float = 0.65
    validation: float = 0.15
    test: float = 0.20
    group_field: str = "task_id"

    @field_validator("validation", "test")
    @classmethod
    def _positive(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("split fractions must be positive")
        return value

    def normalised(self) -> tuple[float, float, float]:
        total = self.train + self.validation + self.test
        if total <= 0:
            raise ValueError("split fractions must sum to a positive value")
        return (self.train / total, self.validation / total, self.test / total)


class BalanceConfig(StrictModel):
    enabled: bool = False
    ratios: tuple[int, int, int] = (1, 3, 3)
    exclude_syntax: bool = True

    @field_validator("ratios")
    @classmethod
    def _non_negative(cls, value: tuple[int, int, int]) -> tuple[int, int, int]:
        if any(item < 0 for item in value) or not any(value):
            raise ValueError("balance ratios are runtime:functional:correct and cannot be all zero")
        return value


class DataConfig(StrictModel):
    tasks_file: Path = Path("data/processed/original/tasks.jsonl")
    candidates_file: Path = Path("data/processed/original/candidates.jsonl")
    rationales_file: Path = Path("data/processed/original/rationales.jsonl")
    splits_file: Path = Path("data/processed/original/task_splits.json")
    sample_indices_file: Path = Path("data/processed/original/sample_indices.csv")
    training_file: Path | None = None
    trials_file: Path = Path("data/processed/training/trials.jsonl")
    detection_file: Path = Path("data/processed/detection/judgments.jsonl")
    static_file: Path = Path("data/processed/static/diagnostics.jsonl")
    feedback_local_file: Path = Path("data/processed/feedback/local.jsonl")
    feedback_hosted_file: Path = Path("data/processed/feedback/hosted.jsonl")
    revision_single_file: Path = Path("data/processed/revision/single.jsonl")
    revision_dual_file: Path = Path("data/processed/revision/dual.jsonl")
    revision_outcomes_file: Path = Path("data/processed/revision/initial_outcomes.csv")
    split: SplitConfig = Field(default_factory=SplitConfig)
    balance: BalanceConfig = Field(default_factory=BalanceConfig)
    responses_per_candidate: int = Field(default=3, ge=1, le=10)
    split_field: str = "split"
