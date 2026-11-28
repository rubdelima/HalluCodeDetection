"""QLoRA/LoRA parameters, finite search space and retention policy."""

from __future__ import annotations

from pydantic import Field, model_validator

from .common import StrictModel


class QuantizationConfig(StrictModel):
    bits: int = 4
    type: str = "nf4"
    double_quant: bool = True
    compute_dtype: str = "bfloat16"


class LoraConfigSpec(StrictModel):
    r: int = Field(default=16, ge=1)
    alpha: int = Field(default=32, ge=1)
    dropout: float = Field(default=0.05, ge=0, le=1)
    bias: str = "none"
    target_modules: tuple[str, ...] = ("q_proj", "v_proj")
    modules_to_save: tuple[str, ...] = ()


class SearchConfig(StrictModel):
    trials: int = Field(default=4, ge=1)
    study_name: str = "search"
    objective: str = "macro_f1"
    max_saved_models: int = Field(default=1, ge=1)
    # Flat parameter names: lora_r, lora_alpha, lora_dropout, learning_rate, epochs, loss, label_weight.
    grid: dict[str, tuple] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _objective(self) -> "SearchConfig":
        if self.objective not in {"accuracy", "macro_f1", "macro_recall"}:
            raise ValueError("search.objective must be accuracy, macro_f1 or macro_recall")
        return self


class TrainingConfig(StrictModel):
    mode: str = "single"
    strategy: str = "qlora"
    base_model: str | None = None
    max_steps: int = Field(default=-1)
    epochs: float = Field(default=1.0, gt=0)
    max_seq_length: int = Field(default=512, ge=32)
    batch_size: int = Field(default=1, ge=1)
    gradient_accumulation_steps: int = Field(default=1, ge=1)
    gradient_checkpointing: bool = True
    learning_rate: float = Field(default=1e-4, gt=0)
    precision: str = "bfloat16"
    loss: str = "standard"
    label_weight: float = Field(default=1.0, ge=1.0)
    optimizer: str = "paged_adamw_8bit"
    save_format: str = "adapter"
    validation_limit: int | None = Field(default=None, ge=1)
    quantization: QuantizationConfig = Field(default_factory=QuantizationConfig)
    lora: LoraConfigSpec = Field(default_factory=LoraConfigSpec)
    search: SearchConfig = Field(default_factory=SearchConfig)

    @model_validator(mode="after")
    def _check(self) -> "TrainingConfig":
        if self.mode not in {"single", "search"}:
            raise ValueError("training.mode must be `single` or `search`")
        if self.strategy not in {"qlora", "lora"}:
            raise ValueError("training.strategy must be `qlora` or `lora`")
        if self.loss not in {"standard", "label_weighted"}:
            raise ValueError("training.loss must be `standard` or `label_weighted`")
        if self.save_format not in {"adapter", "merged", "both"}:
            raise ValueError("training.save_format must be adapter, merged or both")
        if self.loss == "label_weighted" and self.label_weight <= 1.0:
            raise ValueError("label_weighted loss needs label_weight > 1.0")
        return self
