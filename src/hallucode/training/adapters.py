"""Quantization, LoRA attachment and the single Hugging Face loading entry point."""

from __future__ import annotations

from typing import Any

ALL_LINEAR = "all-linear"


def _provider() -> Any | None:
    try:
        from hallucode.providers import hf_loading  # noqa: PLC0415
    except ImportError:  # pragma: no cover - the provider is part of the package
        return None
    return hf_loading


def torch_dtype(name: str):
    """Map a configured precision name to a torch dtype."""
    import torch  # noqa: PLC0415

    mapping = {
        "bfloat16": torch.bfloat16,
        "bf16": torch.bfloat16,
        "float16": torch.float16,
        "fp16": torch.float16,
        "float32": torch.float32,
        "fp32": torch.float32,
    }
    if name not in mapping:
        raise ValueError(f"unsupported precision {name!r}; use bfloat16, float16 or float32")
    return mapping[name]


def quantization_config(spec):
    """Build a ``BitsAndBytesConfig`` from the training quantization section."""
    if spec is None or int(getattr(spec, "bits", 0) or 0) == 0:
        return None
    provider = _provider()
    if provider is not None and hasattr(provider, "build_quantization_config"):
        return provider.build_quantization_config(spec)
    import torch  # noqa: PLC0415
    from transformers import BitsAndBytesConfig  # noqa: PLC0415

    return BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type=str(getattr(spec, "type", "nf4")),
        bnb_4bit_use_double_quant=bool(getattr(spec, "double_quant", True)),
        bnb_4bit_compute_dtype=torch_dtype(str(getattr(spec, "compute_dtype", "bfloat16"))),
    )


def lora_config(spec, *, target_modules=None):
    """Build the ``LoraConfig`` from the training LoRA section."""
    from peft import LoraConfig  # noqa: PLC0415

    modules_to_save = list(getattr(spec, "modules_to_save", ()) or ())
    return LoraConfig(
        task_type="CAUSAL_LM",
        r=int(spec.r),
        lora_alpha=int(spec.alpha),
        lora_dropout=float(spec.dropout),
        bias=str(getattr(spec, "bias", "none")),
        target_modules=target_modules or tuple(spec.target_modules),
        modules_to_save=modules_to_save or None,
        ensure_weight_tying=bool(modules_to_save),
    )


def resolve_target_modules(model, names) -> tuple[str, ...] | str:
    """Resolve configured target names against the real module paths of ``model``."""
    requested = tuple(str(name) for name in names)
    if not requested:
        raise ValueError("training.lora.target_modules cannot be empty")
    if ALL_LINEAR in requested:
        if len(requested) > 1:
            raise ValueError("`all-linear` cannot be combined with explicit target modules")
        if not any(len(list(module.children())) == 0 for _, module in model.named_modules()):
            raise ValueError("model exposes no leaf modules for `all-linear`")
        return ALL_LINEAR
    paths = [path for path, _ in model.named_modules() if path]
    resolved: list[str] = []
    for name in requested:
        if not any(path == name or path.endswith(f".{name}") for path in paths):
            suffixes = sorted({path.rsplit(".", 1)[-1] for path in paths})
            raise ValueError(
                f"target_module {name!r} matches no module of the model; "
                f"module-name suffixes seen: {suffixes[:10]}"
            )
        resolved.append(name)
    return tuple(resolved)


def trainable_parameter_count(model) -> int:
    return sum(parameter.numel() for parameter in model.parameters() if parameter.requires_grad)


def apply_lora(model, training, *, spec=None):
    """Attach LoRA adapters and return ``(peft_model, trainable_parameter_count)``."""
    from peft import get_peft_model, prepare_model_for_kbit_training  # noqa: PLC0415

    spec = spec or training.lora
    quantized = training.strategy == "qlora" and int(training.quantization.bits) > 0
    if quantized:
        model = prepare_model_for_kbit_training(
            model, use_gradient_checkpointing=bool(training.gradient_checkpointing)
        )
    elif training.gradient_checkpointing and hasattr(model, "enable_input_require_grads"):
        model.enable_input_require_grads()
    peft_model = get_peft_model(model, lora_config(spec, target_modules=resolve_target_modules(model, spec.target_modules)))
    count = trainable_parameter_count(peft_model)
    if count <= 0:
        raise RuntimeError(
            "zero trainable LoRA parameters: check lora.target_modules against the model and "
            "that the adapters were attached after quantization"
        )
    return peft_model, count


def load_tokenizer(ref: str, *, local_files_only: bool = True):
    """Load the text tokenizer through the single provider entry point."""
    provider = _provider()
    if provider is not None:
        return provider.load_tokenizer(ref, local_files_only=local_files_only)
    from transformers import AutoTokenizer  # noqa: PLC0415

    return AutoTokenizer.from_pretrained(ref, local_files_only=local_files_only)


def load_base_model(ref: str, *, quantization=None, adapter_path: str | None = None, device_map: str = "auto"):
    """Load a base checkpoint (optionally 4-bit and/or with an adapter) for training or inference."""
    provider = _provider()
    if provider is not None:
        model = provider.load_model(
            ref,
            adapter_path=adapter_path,
            quantization=quantization,
            device_map=device_map,
            local_files_only=True,
        )
    else:  # pragma: no cover - fallback for an isolated package layout
        from transformers import AutoModelForCausalLM  # noqa: PLC0415

        kwargs: dict[str, Any] = {"device_map": device_map, "local_files_only": True}
        built = quantization_config(quantization) if quantization is not None else None
        if built is not None:
            kwargs["quantization_config"] = built
        model = AutoModelForCausalLM.from_pretrained(ref, **kwargs)
        if adapter_path:
            from peft import PeftModel  # noqa: PLC0415

            model = PeftModel.from_pretrained(model, adapter_path)
        model = model.eval()
    if getattr(model, "config", None) is not None:
        model.config.use_cache = False
    return model


def generation_kwargs(*, max_new_tokens: int = 64) -> dict[str, Any]:
    provider = _provider()
    settings = provider.generation_settings(temperature=0.0) if provider is not None else {}
    return {"do_sample": False, "max_new_tokens": int(max_new_tokens), **settings}
