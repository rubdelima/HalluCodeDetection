"""Real-weight proofs. Opt-in: ``pytest tests/integration/test_hf_training.py --live``.

Adapter path: two real QLoRA steps on the cached deepseek base, then save, reload and generate.
Merge path: a tiny locally-built causal LM (no download, no 13 GB merge) is trained one step,
merged with ``merge_and_unload``, saved to its own directory, reloaded and used to generate.
"""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from hallucode.training import adapters, checkpoints, examples, validation
from hallucode.training.trainer import get_trainer

pytestmark = [pytest.mark.integration, pytest.mark.training]

SMOKE_TRAINING = "configs/smoke/03_training.yaml"


class SessionStub:
    def __init__(self) -> None:
        self.events: list[tuple[str, dict]] = []

    def emit(self, kind: str, **data) -> None:
        self.events.append((kind, data))


def test_real_base_two_step_qlora_save_reload_and_generate(monkeypatch, tmp_path):
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("TRANSFORMERS_OFFLINE", "1")
    torch = pytest.importorskip("torch")
    pytest.importorskip("transformers")
    pytest.importorskip("peft")
    pytest.importorskip("trl")
    from hallucode.config.load import load_config
    from hallucode.training import command, run

    config = load_config(SMOKE_TRAINING)
    training = config.training
    assert training.max_steps == 2 and training.max_seq_length == 256
    assert training.lora.r == 4 and training.lora.target_modules == ("q_proj", "v_proj")
    records = command.load_records(config)
    session = SessionStub()
    prepared = run.prepare(config, session, records)
    assert prepared.train_rows > 0 and prepared.validation_rows > 0

    model = adapters.load_base_model(prepared.base_ref, quantization=training.quantization)
    assert training.base_model in prepared.base_ref
    model, trainable = adapters.apply_lora(model, training)
    assert trainable > 0
    initial = {
        name: tensor.detach().float().clone()
        for name, tensor in model.named_parameters()
        if "lora_" in name and tensor.requires_grad
    }
    assert initial, "no LoRA tensors were attached"

    sft, recorder = get_trainer(
        model, prepared.tokenizer, prepared.train, training,
        output_dir=tmp_path / "trainer", seed=config.run.seed, emit=session.emit,
    )
    sft.train()
    assert int(sft.state.global_step) >= 2
    assert len(recorder.losses) >= 2 and all(math.isfinite(loss) for loss in recorder.losses)
    changed = [
        name for name, tensor in model.named_parameters()
        if name in initial and not torch.equal(initial[name], tensor.detach().float())
    ]
    assert changed, "no adapter tensor changed during training"

    outcome = checkpoints.save_checkpoint(
        model, prepared.tokenizer, prepared.base_ref, tmp_path / "adapter", "adapter"
    )
    assert outcome.adapter_path is not None
    assert (outcome.adapter_path / "adapter_config.json").is_file()
    assert (outcome.adapter_path / "tokenizer_config.json").is_file()
    del sft, model
    checkpoints.release()

    prompt = examples.render_prompt(prepared.validation[0], prepared.tokenizer)
    reloaded, tokenizer = checkpoints.load_checkpoint(
        prepared.base_ref, adapter_path=outcome.adapter_path
    )
    try:
        report = validation.validate(
            lambda text: checkpoints.generate_text(reloaded, tokenizer, text, max_new_tokens=16),  # noqa: F821
            prepared.validation,
            prompt_of=lambda example: examples.render_prompt(example, tokenizer),  # noqa: F821
            limit=2,
        )
        assert report.rows >= 1
        generated = checkpoints.generate_text(reloaded, tokenizer, prompt, max_new_tokens=16)
        assert isinstance(generated, str) and generated.strip(), "reloaded adapter generated nothing"
    finally:
        del reloaded, tokenizer  # frees the two model objects before releasing the GPU
        checkpoints.release()


def _tiny_tokenizer():
    from tokenizers import Tokenizer, models, pre_tokenizers
    from transformers import PreTrainedTokenizerFast

    words = ["<unk>", "<pad>", "<eos>", "system", "user", "assistant", "code", "levels",
             "level", "explanation", "correct", "functional", "runtime", "syntax", "ok",
             "problem", "description", "entry", "point", "return", "def", "add", "a", "b"]
    backend = Tokenizer(models.WordLevel(vocab={word: index for index, word in enumerate(words)},
                                         unk_token="<unk>"))
    backend.pre_tokenizer = pre_tokenizers.Whitespace()
    return PreTrainedTokenizerFast(tokenizer_object=backend, unk_token="<unk>",
                                   pad_token="<pad>", eos_token="<eos>")


def _tiny_record() -> dict:
    return {
        "task_id": "Tiny/0", "split": "train", "candidate_id": "t0",
        "prompt": "def add(a, b): return a + b", "entry_point": "add", "completion_mode": "body",
        "response": "def add(a, b): return a + b",
        "reference_labels": ["correct"],
        "target": '{"levels": [{"level": "correct", "explanation": "ok"}]}',
    }


def test_merge_small_model(tmp_path):
    torch = pytest.importorskip("torch")
    pytest.importorskip("transformers")
    pytest.importorskip("peft")
    pytest.importorskip("trl")
    from transformers import LlamaConfig, LlamaForCausalLM

    from hallucode.config.training import LoraConfigSpec, TrainingConfig

    tokenizer = _tiny_tokenizer()
    config = LlamaConfig(vocab_size=len(tokenizer), hidden_size=64, intermediate_size=128,
                         num_hidden_layers=2, num_attention_heads=2, num_key_value_heads=2,
                         max_position_embeddings=512)
    base_dir = tmp_path / "tiny_base"
    LlamaForCausalLM(config).save_pretrained(base_dir)
    tokenizer.save_pretrained(base_dir)

    training = TrainingConfig(
        strategy="lora", base_model=str(base_dir), max_steps=1, epochs=1.0,
        max_seq_length=512, batch_size=1, gradient_accumulation_steps=1,
        gradient_checkpointing=False, learning_rate=1e-3, precision="float32",
        loss="standard", save_format="merged", optimizer="adamw_torch",
        lora=LoraConfigSpec(r=4, alpha=8, dropout=0.0, target_modules=("q_proj", "v_proj")),
    )
    model = adapters.load_base_model(str(base_dir))
    model, trainable = adapters.apply_lora(model, training)
    assert trainable > 0
    row = examples.encode_example(examples.build_example(_tiny_record()), tokenizer, max_seq_length=512)
    trainer, recorder = get_trainer(model, tokenizer, [row], training,
                                    output_dir=tmp_path / "tiny_trainer", seed=11)
    trainer.train()
    assert int(trainer.state.global_step) >= 1
    assert recorder.losses and all(math.isfinite(loss) for loss in recorder.losses)
    outcome = checkpoints.save_checkpoint(model, tokenizer, str(base_dir), tmp_path / "tiny_candidate", "merged")
    assert outcome.adapter_path is None
    merged = Path(outcome.merged_path)
    assert merged.is_dir() and (merged / "config.json").is_file()
    assert not (merged / "adapter_config.json").exists()
    assert not (tmp_path / "tiny_candidate__adapter_tmp").exists()
    del trainer, model
    checkpoints.release()

    reloaded, merged_tokenizer = checkpoints.load_checkpoint(str(base_dir), merged_path=merged)
    try:
        encoded = merged_tokenizer("def add(a, b): return a + b", return_tensors="pt")
        device = next(reloaded.parameters()).device
        with torch.inference_mode():
            generated = reloaded.generate(**{k: v.to(device) for k, v in encoded.items()}, max_new_tokens=4)
        new_tokens = generated[0][encoded["input_ids"].shape[-1]:]
        assert len(new_tokens) >= 1
        assert merged_tokenizer.decode(new_tokens, skip_special_tokens=False).strip()
    finally:
        del reloaded, merged_tokenizer
        checkpoints.release()
    text = checkpoints.reload_and_generate(str(base_dir), "def add(a, b): return a + b",
                                           merged_path=merged, max_new_tokens=4)
    assert isinstance(text, str)
