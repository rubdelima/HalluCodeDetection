"""SFTConfig/SFTTrainer construction: every training number comes from configuration."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import TypedDict

from hallucode.config.training import TrainingConfig
from hallucode.observability.events import TRAINING_STEP
from hallucode.training.loss import make_compute_loss_func


class PrecisionFlags(TypedDict):
    """The two mutually exclusive TrainingArguments mixed-precision switches."""

    bf16: bool
    fp16: bool


def precision_flags(name: str) -> PrecisionFlags:
    lowered = str(name).lower()
    if lowered in {"bfloat16", "bf16"}:
        return {"bf16": True, "fp16": False}
    if lowered in {"float16", "fp16"}:
        return {"bf16": False, "fp16": True}
    if lowered in {"float32", "fp32"}:
        return {"bf16": False, "fp16": False}
    raise ValueError(f"unsupported precision {name!r}")


def sft_config(training: TrainingConfig, *, output_dir: Path | str, seed: int):
    """Build the SFTConfig. No training hyperparameter is hard-coded here."""
    from trl import SFTConfig

    return SFTConfig(
        output_dir=str(output_dir),
        max_length=int(training.max_seq_length),
        num_train_epochs=float(training.epochs),
        max_steps=int(training.max_steps),
        per_device_train_batch_size=int(training.batch_size),
        gradient_accumulation_steps=int(training.gradient_accumulation_steps),
        learning_rate=float(training.learning_rate),
        optim=str(training.optimizer),
        gradient_checkpointing=bool(training.gradient_checkpointing),
        seed=int(seed),
        data_seed=int(seed),
        logging_strategy="steps",
        logging_steps=1,
        save_strategy="no",
        eval_strategy="no",
        report_to="none",
        remove_unused_columns=False,
        dataloader_num_workers=0,
        dataloader_pin_memory=False,
        **precision_flags(training.precision),
    )


class StepRecorder:
    """Callback that emits one TRAINING_STEP event per logged optimizer step."""

    def __init__(self, emit: Callable[..., None] | None = None):
        self.emit = emit
        self.records: list[dict] = []

    def __call__(self, logs: dict | None, step: int) -> None:
        payload = logs or {}
        loss = payload.get("loss")
        if loss is None or not step:
            return
        record = {
            "step": int(step),
            "loss": float(loss),
            "lr": float(payload.get("learning_rate") or 0.0),
        }
        if record["loss"] != record["loss"] or record["loss"] in (float("inf"), float("-inf")):
            raise RuntimeError(f"non-finite training loss at step {record['step']}: {record['loss']}")
        self.records.append(record)
        if self.emit is not None:
            self.emit(TRAINING_STEP, **record)

    @property
    def losses(self) -> tuple[float, ...]:
        return tuple(record["loss"] for record in self.records)


def _callback(recorder: StepRecorder):
    from transformers import TrainerCallback

    class TrainingStepCallback(TrainerCallback):
        def on_log(self, args, state, control, logs=None, **kwargs):
            recorder(logs, int(getattr(state, "global_step", 0) or 0))

    return TrainingStepCallback()


def get_trainer(
    model,
    tokenizer,
    dataset: Sequence[dict],
    training: TrainingConfig,
    *,
    output_dir: Path | str,
    seed: int,
    emit: Callable[..., None] | None = None,
):
    """Build the trainer. Returns ``(trainer, recorder)``; the dataset is already tokenized."""
    from datasets import Dataset
    from trl import SFTTrainer

    recorder = StepRecorder(emit)
    loss_func = make_compute_loss_func(
        training.loss, tokenizer=tokenizer, label_weight=float(training.label_weight)
    )
    trainer = SFTTrainer(
        model=model,
        args=sft_config(training, output_dir=output_dir, seed=seed),
        train_dataset=Dataset.from_list([dict(row) for row in dataset]),
        processing_class=tokenizer,
        compute_loss_func=loss_func,
        callbacks=[_callback(recorder)],
    )
    # The custom loss normalises by valid weights itself; do not let the trainer
    # forward ``num_items_in_batch`` to the model for its own reduction.
    trainer.model_accepts_loss_kwargs = False
    return trainer, recorder
