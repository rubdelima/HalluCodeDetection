"""Resolve a stable catalogue ID to exactly one chat backend.

Rules characterised from the origin model registry and the guide:

* the public ID, the backend model name and the local checkpoint path are
  different fields; a ``trained/...`` ID resolves a configured local path and
  is never looked up on the Hub;
* a configured ``local_path``/``adapter_path`` resolves against the project
  root, and a missing directory is a permanent ``model_not_found`` error raised
  *before* any attempt to load or download weights;
* provider options are not interchangeable: a field the chosen backend does not
  implement is rejected with an explanation instead of being silently ignored;
* explicit arguments win over ``ModelRef`` defaults.
"""

from __future__ import annotations

import importlib
import logging
from pathlib import Path
from typing import TYPE_CHECKING

from .protocol import BackendError, ChatBackend

LOGGER = logging.getLogger(__name__)

if TYPE_CHECKING:  # pragma: no cover - typing only
    from collections.abc import Mapping

    from ..config.models import ModelRef

_ADAPTERS: dict[str, tuple[str, str]] = {
    "ollama": (".ollama", "OllamaBackend"),
    "huggingface": (".huggingface", "HuggingFaceBackend"),
    "opencode": (".opencode", "OpenCodeBackend"),
}

_COMMON_FIELDS = frozenset({"backend", "model", "display_name", "temperature"})
_SUPPORTED: dict[str, frozenset[str]] = {
    "ollama": _COMMON_FIELDS | {"context_tokens", "max_tokens"},
    "huggingface": _COMMON_FIELDS
    | {"local_path", "adapter_path", "context_tokens", "max_tokens"},
    "opencode": _COMMON_FIELDS | {"api_key_env", "reasoning_effort", "max_tokens"},
}


def _adapter_class(backend: str) -> type:
    module_name, class_name = _ADAPTERS[backend]
    module = importlib.import_module(module_name, __package__)
    return getattr(module, class_name)


def _reject_unsupported_options(model_id: str, ref: ModelRef) -> None:
    supported = _SUPPORTED[ref.backend]
    fields = type(ref).model_fields
    unsupported = sorted(
        name
        for name in fields
        if name not in supported and getattr(ref, name, None) is not None
    )
    if unsupported:
        raise BackendError(
            f"model {model_id!r} sets options the {ref.backend} backend does not "
            f"implement: {unsupported}; supported: {sorted(supported)}",
            transient=False,
            kind="unsupported_option",
        )


def _resolve(project_root: Path, value: str | None) -> Path | None:
    if value is None:
        return None
    path = Path(value)
    return path if path.is_absolute() else Path(project_root) / path


def _require_directory(path: Path, model_id: str, what: str) -> Path:
    if not path.is_dir():
        raise BackendError(
            f"{what} for {model_id!r} is missing at {path}; weights are never "
            "downloaded implicitly (provision the checkpoint or fix the config)",
            transient=False,
            kind="model_not_found",
        )
    return path


def _effective(override, configured):
    return override if override is not None else configured


def build_backend(
    model_id: str,
    catalogue: Mapping[str, ModelRef],
    *,
    project_root: Path,
    temperature: float | None = None,
    max_tokens: int | None = None,
    context_tokens: int | None = None,
) -> ChatBackend:
    """Build the backend for ``model_id`` from the configured catalogue."""
    try:
        ref = catalogue[model_id]
    except KeyError as exc:
        raise KeyError(
            f"unknown model id {model_id!r}; known ids: {sorted(catalogue)}"
        ) from exc
    if ref.backend not in _ADAPTERS:
        raise BackendError(
            f"model {model_id!r} names unsupported backend {ref.backend!r}",
            transient=False,
            kind="unsupported_backend",
        )
    _reject_unsupported_options(model_id, ref)
    if context_tokens is not None and "context_tokens" not in _SUPPORTED[ref.backend]:
        raise BackendError(
            f"model {model_id!r}: the {ref.backend} backend has no request context "
            "window, so context_tokens would be silently ignored",
            transient=False,
            kind="unsupported_option",
        )
    adapter = _adapter_class(ref.backend)
    supported = _SUPPORTED[ref.backend]
    options = {
        name: value
        for name, value in {
            "temperature": _effective(temperature, ref.temperature),
            "max_tokens": _effective(max_tokens, ref.max_tokens),
            "context_tokens": _effective(context_tokens, ref.context_tokens),
        }.items()
        if name in supported
    }

    if ref.backend == "ollama":
        return adapter(model_id, ref.model, **options)

    if ref.backend == "opencode":
        return adapter(
            model_id,
            ref.model,
            api_key_env=ref.api_key_env,
            reasoning_effort=ref.reasoning_effort,
            **options,
        )

    local_path = _resolve(project_root, ref.local_path)
    adapter_path = _resolve(project_root, ref.adapter_path)
    if local_path is not None:
        _require_directory(local_path, model_id, "local checkpoint")
    if adapter_path is not None:
        _require_directory(adapter_path, model_id, "adapter checkpoint")
    if local_path is None and adapter_path is None and model_id.startswith("trained/"):
        raise BackendError(
            f"{model_id!r} is a specialised ID but the catalogue configures no "
            "local_path/adapter_path; refusing to look it up on the Hub",
            transient=False,
            kind="model_not_found",
        )
    return adapter(
        model_id,
        ref.model,
        local_path=local_path,
        adapter_path=adapter_path,
        local_files_only=True,
        **options,
    )


def close_backend(backend: ChatBackend) -> None:
    """Close ``backend`` and never raise; used from ``finally`` blocks."""
    try:
        backend.close()
    except Exception as exc:
        LOGGER.debug("closing backend %s failed: %s", getattr(backend, "model_id", "?"), exc)
