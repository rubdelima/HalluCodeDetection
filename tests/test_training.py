"""Unit tests: losses, SFT examples, adapters, trainer config, checkpoints, retention, validation."""

from __future__ import annotations

import math
import sys
import types

import pytest

from hallucode.config.training import LoraConfigSpec, TrainingConfig
from hallucode.training import adapters, checkpoints, examples, loss, retention, trainer, validation

RECORD = {
    "task_id": "HumanEval/0",
    "split": "train",
    "candidate_id": "c0",
    "prompt": "def add(a, b):\n    '''Return the sum.'''\n",
    "entry_point": "add",
    "completion_mode": "body",
    "response": "def add(a, b):\n    return a + b\n",
    "reference_labels": ["correct"],
    "explanations": [{"level": "correct", "explanation": "ok"}],
    "target": '{"levels": [{"level": "correct", "explanation": "ok"}]}',
}
CLASS_WORDS = ("correct",)


class WordTokenizer:
    def encode(self, text, add_special_tokens=False):
        return {"correct": [2], " correct": [3]}.get(text, [1])


class CharTokenizer:
    """Character ids so a prompt prefix stays a prefix of the full sequence."""

    def encode(self, text, add_special_tokens=False):
        return [ord(character) % 23 + 1 for character in text]


def _tiny_model():
    pytest.importorskip("torch")
    from torch import nn

    class Block(nn.Module):
        def __init__(self):
            super().__init__()
            self.q_proj = nn.Linear(4, 4)
            self.v_proj = nn.Linear(4, 4)
            self.mlp = nn.Linear(4, 8)

    class Model(nn.Module):
        def __init__(self):
            super().__init__()
            self.model = nn.ModuleDict({"layers": nn.ModuleList([Block()])})
            self.config = types.SimpleNamespace(use_cache=True)

        def prepare_inputs_for_generation(self, *args, **kwargs):
            return {}

    return Model()


def test_standard_and_weighted_loss_hand_checked():
    torch = pytest.importorskip("torch")
    logits = torch.zeros(2, 3, 4)
    logits[0, 0, 2] = 1.0
    labels = torch.tensor([[-100, 2, 0], [-100, -100, -100]])
    tokenizer = WordTokenizer()
    assert loss.class_token_ids(tokenizer, CLASS_WORDS) == (2, 3)
    class_token, plain_token = math.log(3 + math.e) - 1.0, math.log(4)
    standard = loss.standard_causal_loss(logits, labels).item()
    weighted = loss.weighted_causal_loss(logits, labels, tokenizer, 3.0, CLASS_WORDS).item()
    neutral = loss.weighted_causal_loss(logits, labels, tokenizer, 1.0, CLASS_WORDS).item()
    assert standard == pytest.approx((class_token + plain_token) / 2, rel=1e-6)
    assert weighted == pytest.approx((3 * class_token + plain_token) / 4, rel=1e-6)
    assert neutral == pytest.approx(standard, rel=1e-6)


def test_examples_keep_target_out_of_prompt_and_format_deterministically():
    example = examples.build_example(RECORD)
    target = example["target"]
    assert [message["role"] for message in example["messages"]] == ["system", "user"]
    assert all(target not in message["content"] for message in example["messages"])
    assert examples.to_text(example) == examples.to_text(example)
    assert examples.to_text(example).endswith(target)
    assert examples.target_labels(example) == ("correct",)
    with pytest.raises(ValueError, match="leaked"):
        examples.build_example(dict(RECORD, prompt=f"{target}\ncode"))


def test_encode_example_masks_prompt_and_keeps_supervised_target():
    tokenizer = CharTokenizer()
    example = examples.build_example(RECORD)
    full = examples.encode_example(example, tokenizer, max_seq_length=4096)
    prompt_ids = tokenizer.encode(examples.render_prompt(example))
    assert full["labels"][: len(prompt_ids)] == [-100] * len(prompt_ids)
    assert full["labels"][len(prompt_ids):] == tokenizer.encode(example["target"])
    assert len(full["attention_mask"]) == len(full["input_ids"])
    with pytest.raises(ValueError, match="truncates"):
        examples.encode_example(example, tokenizer, max_seq_length=len(prompt_ids))


def test_resolve_target_modules_against_real_module_names():
    model = _tiny_model()
    assert adapters.resolve_target_modules(model, ("q_proj",)) == ("q_proj",)
    assert adapters.resolve_target_modules(model, ("all-linear",)) == "all-linear"
    with pytest.raises(ValueError, match="matches no module"):
        adapters.resolve_target_modules(model, ("gate_proj",))


def test_apply_lora_counts_trainable_and_fails_loudly_on_zero(monkeypatch):
    model = _tiny_model()
    training = TrainingConfig(strategy="lora", lora=LoraConfigSpec(r=4, alpha=8, target_modules=("q_proj",)))
    peft_model, count = adapters.apply_lora(model, training)
    assert count > 0
    assert any("lora_A" in name for name, _ in peft_model.named_parameters())
    monkeypatch.setattr(adapters, "trainable_parameter_count", lambda instance: 0)
    with pytest.raises(RuntimeError, match="zero trainable"):
        adapters.apply_lora(_tiny_model(), training)


def test_save_format_flags_are_exact_and_contradictions_rejected():
    def flags(name):
        fmt = checkpoints.parse_save_format(name)
        return fmt.adapter, fmt.merged

    assert flags("adapter") == (True, False)
    assert flags("both") == (True, True)
    assert flags("merged") == (False, True)
    with pytest.raises(ValueError, match="save_format"):
        checkpoints.parse_save_format("adapter+merged")


def test_retention_keeps_best_and_protected_only_inside_scope(tmp_path):
    root = tmp_path / "run" / "adapters"
    for name in ("trial_0001", "trial_0002", "trial_0003"):
        (root / name).mkdir(parents=True)
    scope = retention.RetentionScope(root)
    scores = {"1": 0.1, "2": 0.5, "3": 0.9}
    candidates = [retention.Retained(label, score, (root / f"trial_000{label}",))
                  for label, score in scores.items()]
    kept = retention.retain(scope, candidates, 1, protected=(root / "trial_0002",))
    assert set(kept) == {"2", "3"}
    assert not (root / "trial_0001").exists()
    assert (root / "trial_0002").is_dir() and (root / "trial_0003").is_dir()


def test_retention_rejects_symlinks_parent_escapes_and_cache_roots(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    root = tmp_path / "run" / "adapters"
    root.mkdir(parents=True)
    (root / "link").symlink_to(outside, target_is_directory=True)
    scope = retention.RetentionScope(root)
    for escaped in (root / "link", root / ".." / "outside", outside):
        with pytest.raises(retention.RetentionError):
            scope.resolve(escaped)
    cache = tmp_path / ".cache" / "hub"
    cache.mkdir(parents=True)
    with pytest.raises(retention.RetentionError, match="cache"):
        retention.RetentionScope(cache)


def test_validation_generates_on_validation_rows_and_scores_metrics():
    rows = [
        examples.build_example(dict(RECORD, split="validation", candidate_id="v0")),
        examples.build_example(dict(RECORD, split="validation", candidate_id="v1",
                                    reference_labels=["functional"], target='{"levels": [{"level": "functional"}]}')),
    ]
    parser = lambda text: (frozenset({"correct"}), None, "ok")
    report = validation.validate(lambda prompt: "answer", rows,
                                 prompt_of=lambda example: example["task_id"], parse_fn=parser)
    assert (report.rows, report.accuracy) == (2, 0.5)
    assert report.macro_f1 is not None and report.macro_recall is not None
    with pytest.raises(ValueError, match="test-split"):
        validation.validate(lambda prompt: "", [dict(rows[0], split="test")],
                            prompt_of=lambda example: "", parse_fn=parser)


def test_default_parser_is_the_project_parser(monkeypatch):
    parent = types.ModuleType("hallucode.parsing")
    parent.__path__ = []
    child = types.ModuleType("hallucode.parsing.judgments")
    child.parse_prediction = lambda text: (frozenset({"correct"}), "why", "ok")
    monkeypatch.setitem(sys.modules, "hallucode.parsing", parent)
    monkeypatch.setitem(sys.modules, "hallucode.parsing.judgments", child)
    assert validation.default_parser()("text") == (frozenset({"correct"}), "why", "ok")


def test_sft_config_takes_every_number_from_configuration():
    pytest.importorskip("trl")
    training = TrainingConfig(strategy="lora", max_steps=3, epochs=2.0, max_seq_length=128,
                              batch_size=2, gradient_accumulation_steps=2, learning_rate=5e-5,
                              precision="float16", optimizer="adamw_torch")
    config = trainer.sft_config(training, output_dir="out", seed=9)
    assert (config.max_steps, config.max_length, config.num_train_epochs) == (3, 128, 2.0)
    assert (config.per_device_train_batch_size, config.gradient_accumulation_steps) == (2, 2)
    assert config.learning_rate == pytest.approx(5e-5) and config.optim == "adamw_torch"
    assert (config.fp16, config.bf16, config.seed) == (True, False, 9)
