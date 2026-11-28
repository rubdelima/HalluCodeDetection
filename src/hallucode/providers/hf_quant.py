"""Quantization and dtype policy for local Hugging Face weights.

Kept apart from ``hf_loading`` so the loading policy (tokenizer, model family,
adapter) stays readable. Only 4-bit BitsAndBytes inference is accepted; an
unsupported specification raises instead of being silently ignored.
"""

from __future__ import annotations

from typing import Any

from .protocol import BackendError

_COMPUTE_DTYPES = {
    "bfloat16": "bfloat16",
    "bf16": "bfloat16",
    "float16": "float16",
    "fp16": "float16",
    "float32": "float32",
    "fp32": "float32",
}


def choose_dtype(torch_module: Any | None = None):
    """Return the historical inference dtype for this machine."""
    if torch_module is None:
        import torch

        torch_module = torch
    if torch_module.cuda.is_available():
        if torch_module.cuda.get_device_capability()[0] >= 8:
            return torch_module.bfloat16
        return torch_module.float16
    # The origin only ran on CUDA; float32 is the safe CPU equivalent.
    return torch_module.float32


def _field(spec: Any, name: str, default: Any) -> Any:
    if isinstance(spec, dict):
        return spec.get(name, default)
    return getattr(spec, name, default)


def build_quantization_config(spec: Any | None, transformers_module: Any | None = None):
    """Translate a quantization spec into a ``BitsAndBytesConfig`` (or ``None``).

    ``spec`` may be any object/dict with ``bits``, ``type``, ``double_quant`` and
    ``compute_dtype`` (the shape of ``config.training.QuantizationConfig``).
    """
    if spec is None:
        return None
    bits = int(_field(spec, "bits", 4))
    quant_type = str(_field(spec, "type", "nf4")).lower()
    double_quant = bool(_field(spec, "double_quant", True))
    compute_name = str(_field(spec, "compute_dtype", "bfloat16")).lower()
    if bits != 4:
        raise BackendError(
            f"only 4-bit inference quantization is supported, got bits={bits}",
            kind="unsupported_quantization",
        )
    if quant_type not in {"nf4", "fp4"}:
        raise BackendError(
            f"unsupported bnb_4bit_quant_type {quant_type!r}", kind="unsupported_quantization"
        )
    if compute_name not in _COMPUTE_DTYPES:
        raise BackendError(
            f"unsupported compute_dtype {compute_name!r}", kind="unsupported_quantization"
        )
    import torch

    if not torch.cuda.is_available():
        raise BackendError(
            "4-bit BitsAndBytes inference requires CUDA; set quantization: null to run "
            "on CPU or load a pre-quantized checkpoint",
            kind="cuda_required",
        )
    if transformers_module is None:
        import transformers

        transformers_module = transformers
    compute_dtype = getattr(torch, _COMPUTE_DTYPES[compute_name])
    return transformers_module.BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type=quant_type,
        bnb_4bit_use_double_quant=double_quant,
        bnb_4bit_compute_dtype=compute_dtype,
    )


