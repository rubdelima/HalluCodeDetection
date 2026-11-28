"""Functional training path: data -> LoRA/QLoRA -> save -> reload from disk -> validate."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

from hallucode.observability.events import CHECKPOINT_SAVED, MODEL_LOADING, MODEL_READY
from hallucode.training import adapters, checkpoints, examples, search, validation
from hallucode.training.trainer import get_trainer


@dataclass(frozen=True)
class Prepared:
    base_ref: str
    tokenizer: object
    train: tuple[dict, ...]
    validation: tuple[dict, ...]
    train_rows: int
    validation_rows: int


def resolve_base_model(config, selected: tuple[str, ...] = ()) -> str:
    """Resolve the training base from the selected model ids or ``training.base_model``."""
    for reference in (*selected, config.training.base_model):
        if not reference:
            continue
        model = config.models.get(reference)
        return str(model.local_path or model.model) if model is not None else str(reference)
    raise ValueError("no base model: set training.base_model or select a model id")


def _split_rows(records, split_field: str, wanted: str) -> list[dict]:
    return [record for record in records if str(record.get(split_field, "")) == wanted]


def prepare(config, session, records, *, base_ref: str | None = None) -> Prepared:
    """Read examples, balance only the train split, build conversations and tokenize."""
    base = base_ref or resolve_base_model(config)
    split_field = config.data.split_field
    labelled = [record for record in records if record.get(split_field) is not None]
    train_rows = _split_rows(labelled, split_field, "train")
    validation_rows = _split_rows(labelled, split_field, "validation")
    if not train_rows:
        raise ValueError(f"no train rows in the training file (split field {split_field!r})")
    balanced = examples.balance_train_records(train_rows, config.data.balance)
    if not balanced:
        raise ValueError("train balancing removed every training row")
    limit = config.training.validation_limit
    if limit is not None:
        validation_rows = validation_rows[: int(limit)]
    tokenizer = adapters.load_tokenizer(base)
    if getattr(tokenizer, "pad_token", None) is None:
        if getattr(tokenizer, "eos_token", None) is None:
            raise ValueError("tokenizer has neither pad_token nor eos_token")
        tokenizer.pad_token = tokenizer.eos_token
    max_length = int(config.training.max_seq_length)
    train_examples = [examples.build_example(record) for record in balanced]
    tokenized = tuple(examples.encode_example(example, tokenizer, max_seq_length=max_length) for example in train_examples)
    validation_examples = tuple(examples.build_example(record) for record in validation_rows)
    session.emit(
        "data_prepared",
        train_rows=len(balanced),
        validation_rows=len(validation_examples),
        max_seq_length=max_length,
    )
    return Prepared(
        base_ref=base,
        tokenizer=tokenizer,
        train=tokenized,
        validation=validation_examples,
        train_rows=len(balanced),
        validation_rows=len(validation_examples),
    )


def train_candidate(
    config,
    session,
    prepared: Prepared,
    params: dict,
    *,
    adapters_dir: Path | str,
    trial_id: int = 0,
    save_format: str | None = None,
    max_new_tokens: int = 128,
) -> dict:
    """Train one concrete candidate, save it, reload it from disk and validate it."""
    training = search.apply_params(config.training, params)
    directory = Path(adapters_dir) / f"trial_{int(trial_id):04d}"
    fmt = checkpoints.parse_save_format(save_format or training.save_format)
    quantized = training.strategy == "qlora" and int(training.quantization.bits) > 0
    model = trainer = None
    try:
        session.emit(MODEL_LOADING, model=prepared.base_ref, strategy=training.strategy)
        model = adapters.load_base_model(
            prepared.base_ref, quantization=training.quantization if quantized else None
        )
        model, trainable = adapters.apply_lora(model, training)
        session.emit(MODEL_READY, model=prepared.base_ref, trainable_params=int(trainable))
        trainer, recorder = get_trainer(
            model,
            prepared.tokenizer,
            prepared.train,
            training,
            output_dir=directory / "trainer",
            seed=int(config.run.seed),
            emit=session.emit,
        )
        trainer.train()
        steps = int(getattr(trainer.state, "global_step", 0) or 0)
        losses = recorder.losses
        if not losses:
            raise RuntimeError("no optimizer step produced a logged loss")
        if any(not math.isfinite(loss) for loss in losses):
            raise RuntimeError(f"non-finite training loss: {list(losses)}")
        staged_format, staged_adapter = checkpoints.stage_adapter(
            model, prepared.tokenizer, directory, fmt.name
        )
    finally:
        del trainer, model
        checkpoints.release()
    outcome = checkpoints.commit_merged(
        prepared.base_ref, staged_adapter, directory, staged_format
    )
    session.emit(
        CHECKPOINT_SAVED,
        save_format=outcome.save_format,
        adapter_path=str(outcome.adapter_path) if outcome.adapter_path else None,
        merged_path=str(outcome.merged_path) if outcome.merged_path else None,
    )

    reloaded = None
    try:
        reloaded, reload_tokenizer = checkpoints.load_checkpoint(
            prepared.base_ref,
            adapter_path=outcome.adapter_path,
            merged_path=outcome.merged_path,
        )
        def generate(prompt: str, model=reloaded, tokenizer=reload_tokenizer) -> str:
            return checkpoints.generate_text(model, tokenizer, prompt, max_new_tokens=max_new_tokens)

        report = validation.validate(
            generate,
            prepared.validation,
            prompt_of=lambda example: examples.render_prompt(example, reload_tokenizer),
            emit=session.emit,
        )
    finally:
        del reloaded
        checkpoints.release()

    return {
        "metrics": report.as_metrics(),
        "adapter_path": str(outcome.adapter_path or outcome.merged_path),
        "checkpoint_paths": [str(path) for path in outcome.paths()],
        "save_format": fmt.name,
        "trainable_params": int(trainable),
        "optimizer_steps": steps,
        "losses": list(losses),
        "rows": report.rows,
        "empty_predictions": report.empty_predictions,
        "params": dict(params),
    }
