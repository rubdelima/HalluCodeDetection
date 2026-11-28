"""Single owner of the Hugging Face loading policy.

The origin (``src/models/loading.py``, ``src/models/gemma.py``) did **not** use
``AutoModelForCausalLM`` blindly: Gemma 4 checkpoints load through
``AutoModelForMultimodalLM`` and Gemma 3 through
``AutoModelForImageTextToText``. The resolver below keeps that family
knowledge, checks which auto classes the *installed* transformers actually
exposes, and raises ``BackendError`` instead of silently picking a class that
cannot load the checkpoint.

torch/transformers/peft are imported inside the functions on purpose: importing
this module must stay cheap. Weights are never downloaded implicitly; callers
pass ``local_files_only=True`` unless they have already provisioned the cache.
"""

from __future__ import annotations

from typing import Any, Protocol

from .hf_quant import build_quantization_config, choose_dtype
from .hf_text import repair_byte_level_metadata
from .protocol import BackendError

GEMMA4 = "gemma4"
GEMMA3 = "gemma3"
GENERIC = "generic"

_CLASS_ORDER: dict[str, tuple[str, ...]] = {
    GEMMA4: ("AutoModelForMultimodalLM", "AutoModelForImageTextToText"),
    GEMMA3: ("AutoModelForImageTextToText",),
    GENERIC: ("AutoModelForCausalLM",),
}

class AutoModelClass(Protocol):
    """The single classmethod ``load_model`` needs from a resolved auto class."""

    @classmethod
    def from_pretrained(cls, path: str, **kwargs: Any) -> Any: ...


_COMPUTE_DTYPES = {
    "bfloat16": "bfloat16",
    "bf16": "bfloat16",
    "float16": "float16",
    "fp16": "float16",
    "float32": "float32",
    "fp32": "float32",
}


def model_family(name: str) -> str:
    """Return the loader family for a checkpoint name or local path."""
    lowered = str(name).lower()
    if "gemma-4" in lowered or "gemma4" in lowered:
        return GEMMA4
    if "gemma-3" in lowered or "gemma3" in lowered:
        return GEMMA3
    return GENERIC


def resolve_model_class(
    family: str, transformers_module: Any | None = None
) -> type[AutoModelClass]:
    """Return the auto class compatible with ``family`` and this transformers."""
    if family not in _CLASS_ORDER:
        raise BackendError(
            f"unknown HF model family {family!r}", kind="model_class_unavailable"
        )
    if transformers_module is None:
        import transformers as transformers_module
    tried = _CLASS_ORDER[family]
    for name in tried:
        candidate = getattr(transformers_module, name, None)
        if candidate is not None:
            return candidate
    version = getattr(transformers_module, "__version__", "unknown")
    raise BackendError(
        f"installed transformers ({version}) exposes none of {list(tried)} needed for "
        f"the {family} family; refusing to fall back to an incompatible auto class",
        kind="model_class_unavailable",
    )


def load_tokenizer(path: str, *, local_files_only: bool = True):
    """Load the text tokenizer without importing multimodal processors."""
    import transformers

    try:
        tokenizer = transformers.AutoTokenizer.from_pretrained(
            path, local_files_only=local_files_only
        )
    except Exception as exc:
        raise BackendError(
            f"failed to load tokenizer from {path!r}: {exc}", kind="model_load_error"
        ) from exc
    repair_byte_level_metadata(tokenizer)
    return tokenizer


def load_model(
    path: str,
    *,
    adapter_path: str | None = None,
    quantization: Any | None = None,
    device_map: str = "auto",
    local_files_only: bool = True,
):
    """Load one causal/multimodal checkpoint, optionally with a PEFT adapter."""
    import torch

    family = model_family(path)
    model_class = resolve_model_class(family)
    kwargs: dict[str, Any] = {
        "device_map": device_map,
        "local_files_only": local_files_only,
        "dtype": choose_dtype(torch),
    }
    config = build_quantization_config(quantization)
    if config is not None:
        kwargs["quantization_config"] = config
    try:
        model = model_class.from_pretrained(path, **kwargs)
    except Exception as exc:
        kind = "out_of_memory" if "out of memory" in str(exc).lower() else "model_load_error"
        raise BackendError(f"failed to load model {path!r}: {exc}", kind=kind) from exc
    if adapter_path:
        try:
            import peft

            model = peft.PeftModel.from_pretrained(model, adapter_path, is_trainable=False)
        except Exception as exc:
            raise BackendError(
                f"failed to load adapter {adapter_path!r}: {exc}", kind="adapter_load_error"
            ) from exc
    return model.eval()


def generation_settings(temperature: float = 0.0) -> dict[str, Any]:
    """Return the deterministic historical generation settings.

    ``do_sample=False`` makes the configured temperature inert for Hugging Face
    models; the value is still forwarded so the record shows what was requested.
    """
    return {"do_sample": False, "temperature": temperature}
