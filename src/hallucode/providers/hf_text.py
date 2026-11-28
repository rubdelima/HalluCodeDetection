"""Tokenizer metadata repair and the conversation renderer shared by train/infer.

The SFT target and the inference prompt must be rendered by the same function;
otherwise a model trained on one marker is asked with another. Some cached
checkpoints also ship internally inconsistent byte-level tokenizer metadata, so
spaces and newlines vanish on decode and the generated code is unusable.
"""

from __future__ import annotations

import logging

LOGGER = logging.getLogger(__name__)

RESPONSE_MARKER = "\n\n### Response:\n"


def has_chat_template(tokenizer) -> bool:
    """True when the checkpoint declares its own chat template."""
    return bool(getattr(tokenizer, "chat_template", None))


def repair_byte_level_metadata(tokenizer) -> bool:
    """Restore the byte-level pre-tokenizer/decoder when the snapshot declares them wrong.

    Detected by a byte-level vocabulary (tokens such as ``Ġadd``/``Ċ``) paired
    with a non-byte-level decoder. This is a loader fix for the tokenizer file,
    not a change to the model, and it is a no-op for healthy tokenizers.
    """
    backend = getattr(tokenizer, "backend_tokenizer", None)
    if backend is None:
        return False
    try:
        from tokenizers import decoders, pre_tokenizers
    except Exception:  # noqa: BLE001 - tokenizers is an optional import here
        return False
    vocab = backend.get_vocab()
    sample = list(vocab)[:2000] + list(vocab)[-500:]
    if not any(token.startswith(("Ġ", "Ċ")) for token in sample):
        return False
    repaired = False
    if not isinstance(backend.pre_tokenizer, pre_tokenizers.ByteLevel):
        backend.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=True, use_regex=True)
        repaired = True
    if not isinstance(backend.decoder, decoders.ByteLevel):
        backend.decoder = decoders.ByteLevel()
        repaired = True
    if repaired:
        LOGGER.warning("repaired byte-level tokenizer metadata for %s", getattr(tokenizer, "name_or_path", "?"))
    return repaired


def render_conversation(tokenizer, messages) -> str:
    """One text renderer shared by training targets and inference prompts.

    Instruct checkpoints use their own chat template. Base checkpoints have no
    template (transformers refuses to guess one), so the conversation becomes a
    deterministic transcript followed by :data:`RESPONSE_MARKER`; the SFT target
    uses exactly the same marker.
    """
    normalised = [
        item if isinstance(item, dict) else {"role": item.role, "content": item.content}
        for item in messages
    ]
    if has_chat_template(tokenizer):
        return tokenizer.apply_chat_template(
            normalised, tokenize=False, add_generation_prompt=True
        )
    return "\n\n".join(item["content"] for item in normalised) + RESPONSE_MARKER
