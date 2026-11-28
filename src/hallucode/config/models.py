"""Model catalogue: stable public IDs mapped to one backend reference."""

from __future__ import annotations

from pydantic import Field, model_validator

from .common import StrictModel

BACKENDS = {"ollama", "huggingface", "opencode"}


class ModelRef(StrictModel):
    backend: str
    model: str
    display_name: str | None = None
    local_path: str | None = None
    temperature: float | None = None
    context_tokens: int | None = Field(default=None, ge=128)
    max_tokens: int | None = Field(default=None, ge=1)
    gpu_layers: int | None = None
    threads: int | None = Field(default=None, ge=1)
    reasoning_effort: str | None = None
    api_key_env: str | None = None
    adapter_path: str | None = None
    base_model: str | None = None

    @model_validator(mode="after")
    def _check_backend(self) -> "ModelRef":
        if self.backend not in BACKENDS:
            raise ValueError(f"unknown backend {self.backend!r}; expected one of {sorted(BACKENDS)}")
        if self.backend == "huggingface" and not (self.local_path or self.model):
            raise ValueError("huggingface entries need `model` and optionally `local_path`")
        if self.backend == "opencode" and not self.api_key_env:
            raise ValueError("opencode entries must name `api_key_env`")
        return self

    @property
    def label(self) -> str:
        return self.display_name or self.model


class ModelCatalog(StrictModel):
    models: dict[str, ModelRef] = Field(default_factory=dict)

    def get(self, model_id: str) -> ModelRef:
        try:
            return self.models[model_id]
        except KeyError as exc:
            raise KeyError(f"unknown model id {model_id!r}") from exc

    def known(self, model_id: str) -> bool:
        return model_id in self.models
