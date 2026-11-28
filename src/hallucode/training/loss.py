"""Causal SFT losses: plain cross-entropy and class-token weighted cross-entropy."""

from __future__ import annotations

from collections.abc import Callable, Sequence

from hallucode.domain.candidates import ALL_LABELS

CLASS_WORDS: tuple[str, ...] = tuple(ALL_LABELS)
IGNORE_INDEX = -100


def class_token_ids(tokenizer, class_words: Sequence[str] = CLASS_WORDS) -> tuple[int, ...]:
    """Union of token ids that encode each class word with and without a leading space."""
    seen: set[int] = set()
    for word in class_words:
        for text in (word, f" {word}"):
            for token in tokenizer.encode(text, add_special_tokens=False):
                seen.add(int(token))
    return tuple(sorted(seen))


def _shift(logits, labels):
    if logits.dim() != 3 or labels.dim() != 2:
        raise ValueError("logits must be 3-D and labels 2-D")
    if logits.shape[:-1] != labels.shape:
        raise ValueError(f"logits {tuple(logits.shape)} and labels {tuple(labels.shape)} disagree")
    return logits[..., :-1, :].contiguous(), labels[..., 1:].contiguous()


def standard_causal_loss(logits, labels):
    """Causal cross-entropy: shift logits/targets, mean over non-ignored tokens."""
    import torch.nn.functional as F

    shift_logits, shift_labels = _shift(logits, labels)
    return F.cross_entropy(
        shift_logits.view(-1, shift_logits.size(-1)),
        shift_labels.reshape(-1),
        ignore_index=IGNORE_INDEX,
    )


def weighted_causal_loss(
    logits,
    labels,
    tokenizer,
    label_weight: float,
    class_words: Sequence[str] = CLASS_WORDS,
):
    """Causal cross-entropy weighted on class-word token ids, normalised by valid weights.

    Weight is ``label_weight`` for target ids in the union of the class-word
    tokenizations and ``1.0`` elsewhere. Masked targets (``-100``) contribute
    neither loss nor normaliser, so the mean is over the sum of valid weights.
    """
    import torch
    import torch.nn.functional as F

    if label_weight < 1.0:
        raise ValueError("label_weight must be >= 1.0")
    shift_logits, shift_labels = _shift(logits, labels)
    token_loss = F.cross_entropy(
        shift_logits.view(-1, shift_logits.size(-1)),
        shift_labels.reshape(-1),
        ignore_index=IGNORE_INDEX,
        reduction="none",
    ).view_as(shift_labels)
    valid = shift_labels.ne(IGNORE_INDEX)
    weights = torch.ones_like(token_loss)
    ids = class_token_ids(tokenizer, class_words)
    if ids:
        id_tensor = torch.tensor(ids, device=shift_labels.device, dtype=shift_labels.dtype)
        is_class_token = torch.isin(shift_labels, id_tensor) & valid
        weights = torch.where(is_class_token, torch.full_like(weights, label_weight), weights)
    total = (token_loss * weights * valid).sum()
    normaliser = (weights * valid).sum().clamp_min(1)
    return total / normaliser


def make_compute_loss_func(
    strategy: str,
    *,
    tokenizer=None,
    label_weight: float = 1.0,
    class_words: Sequence[str] = CLASS_WORDS,
) -> Callable:
    """Build the ``compute_loss_func`` handed to the HF trainer (unshifted logits)."""
    if strategy not in {"standard", "label_weighted"}:
        raise ValueError(f"unknown loss strategy: {strategy!r}")
    if strategy == "label_weighted" and tokenizer is None:
        raise ValueError("label_weighted loss requires a tokenizer")

    def compute_loss_func(outputs, labels, num_items_in_batch=None):
        if labels is None:
            raise ValueError("compute_loss_func requires labels")
        logits = outputs.logits if hasattr(outputs, "logits") else outputs["logits"]
        if strategy == "standard":
            return standard_causal_loss(logits, labels)
        return weighted_causal_loss(logits, labels, tokenizer, label_weight, class_words)

    return compute_loss_func
