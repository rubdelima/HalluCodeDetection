"""Adapter/merged checkpoint persistence, disk reload and generation."""

from __future__ import annotations

import gc
import shutil
from dataclasses import dataclass
from pathlib import Path

from hallucode.training import adapters

SAVE_FORMATS: dict[str, tuple[bool, bool]] = {
    "adapter": (True, False),
    "merged": (False, True),
    "both": (True, True),
}


@dataclass(frozen=True)
class SaveFormat:
    name: str
    adapter: bool
    merged: bool


@dataclass(frozen=True)
class SaveOutcome:
    save_format: str
    adapter_path: Path | None = None
    merged_path: Path | None = None

    def paths(self) -> tuple[Path, ...]:
        return tuple(path for path in (self.adapter_path, self.merged_path) if path is not None)


def parse_save_format(value: str) -> SaveFormat:
    """Translate ``adapter|merged|both`` into exactly one non-contradictory pair of flags."""
    flags = SAVE_FORMATS.get(str(value))
    if flags is None:
        raise ValueError(f"training.save_format must be adapter, merged or both; got {value!r}")
    return SaveFormat(name=str(value), adapter=flags[0], merged=flags[1])


def save_adapter(model, tokenizer, directory: Path | str) -> Path:
    target = Path(directory)
    target.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(target))
    tokenizer.save_pretrained(str(target))
    return target


def merge_adapter(base_ref: str, adapter_path: Path | str, merged_path: Path | str) -> Path:
    """Merge the adapter into a fresh base and write the merged checkpoint to its own directory."""
    from peft import PeftModel

    target = Path(merged_path)
    target.mkdir(parents=True, exist_ok=True)
    base = None
    peft_model = None
    merged = None
    try:
        base = adapters.load_base_model(base_ref)
        peft_model = PeftModel.from_pretrained(base, str(adapter_path))
        merged = peft_model.merge_and_unload()
        merged.save_pretrained(str(target), safe_serialization=True)
        tokenizer = adapters.load_tokenizer(str(adapter_path))
        tokenizer.save_pretrained(str(target))
    finally:
        del merged, peft_model, base
        release()
    return target


def stage_adapter(model, tokenizer, directory: Path | str, save_format: str) -> tuple[SaveFormat, Path]:
    """Write the trained adapter before any model is released.

    ``merged``-only profiles stage into a temporary sibling that
    :func:`commit_merged` removes, so the final tree honours the format exactly.
    """
    fmt = parse_save_format(save_format)
    target = Path(directory) if fmt.adapter else Path(f"{directory}__adapter_tmp")
    return fmt, save_adapter(model, tokenizer, target)


def commit_merged(base_ref: str, adapter_path: Path | str, directory: Path | str, fmt: SaveFormat) -> SaveOutcome:
    """Merge a staged adapter into its own directory; call after the trainer is released."""
    merged = None
    if fmt.merged:
        merged = merge_adapter(base_ref, adapter_path, Path(f"{directory}__merged"))
        if not fmt.adapter:
            shutil.rmtree(Path(adapter_path), ignore_errors=True)
    return SaveOutcome(
        fmt.name,
        adapter_path=Path(adapter_path) if fmt.adapter else None,
        merged_path=merged,
    )


def save_checkpoint(model, tokenizer, base_ref: str, directory: Path | str, save_format: str) -> SaveOutcome:
    """Save exactly what ``save_format`` asks for: adapter, merged or both."""
    fmt, staged = stage_adapter(model, tokenizer, directory, save_format)
    return commit_merged(base_ref, staged, directory, fmt)


def load_checkpoint(
    base_ref: str,
    *,
    adapter_path: Path | str | None = None,
    merged_path: Path | str | None = None,
    quantization=None,
):
    """Load a model instance from disk: a merged directory, or base + adapter."""
    if (adapter_path is None) == (merged_path is None):
        raise ValueError("load_checkpoint needs exactly one of adapter_path or merged_path")
    if merged_path is not None:
        model = adapters.load_base_model(str(merged_path), quantization=quantization)
        tokenizer = adapters.load_tokenizer(str(merged_path))
        return model, tokenizer
    model = adapters.load_base_model(
        base_ref, quantization=quantization, adapter_path=str(adapter_path)
    )
    tokenizer = adapters.load_tokenizer(str(adapter_path))
    return model, tokenizer


def generate_text(model, tokenizer, prompt: str, *, max_new_tokens: int = 64) -> str:
    """Deterministic greedy generation for one prompt."""
    import torch

    encoded = tokenizer(prompt, return_tensors="pt")
    device = getattr(model, "device", None)
    if device is None:
        device = next(model.parameters()).device
    inputs = {name: tensor.to(device) for name, tensor in encoded.items()}
    with torch.inference_mode():
        generated = model.generate(**inputs, **adapters.generation_kwargs(max_new_tokens=max_new_tokens))
    new_tokens = generated[0][inputs["input_ids"].shape[-1]:]
    return tokenizer.decode(new_tokens, skip_special_tokens=True).strip()


def reload_and_generate(
    base_ref: str,
    prompt: str,
    *,
    adapter_path: Path | str | None = None,
    merged_path: Path | str | None = None,
    max_new_tokens: int = 64,
    quantization=None,
) -> str:
    """Prove the artifact: load base+adapter (or merged) from disk in a fresh instance and infer."""
    model = tokenizer = None
    try:
        model, tokenizer = load_checkpoint(
            base_ref,
            adapter_path=adapter_path,
            merged_path=merged_path,
            quantization=quantization,
        )
        return generate_text(model, tokenizer, prompt, max_new_tokens=max_new_tokens)
    finally:
        del model, tokenizer
        release()


def release(*objects) -> None:
    """Close the in-memory instance and return GPU memory before the reload proof."""
    del objects
    gc.collect()
    try:
        import torch

        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except ImportError:  # pragma: no cover - torch is a training dependency
        pass
