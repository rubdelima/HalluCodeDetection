"""Layered YAML loading, strict keys and root-independent paths."""

from __future__ import annotations

from pathlib import Path

import pytest

from hallucode.config.load import ConfigError, load_config, raw_config

ROOT = Path(__file__).resolve().parents[1]


def write(tmp_path: Path, name: str, text: str) -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_two_layer_inheritance_merges_mappings_and_replaces_lists(tmp_path):
    write(tmp_path, "models.yaml", "models:\n  a: {backend: ollama, model: 'm:1'}\n  b: {backend: ollama, model: 'm:2'}\n")
    write(tmp_path, "base.yaml", "extends: models.yaml\nmodel_ids: [a, b]\nrun: {name: base, output_dir: runs/base}\n")
    child = write(tmp_path, "child.yaml", "extends: base.yaml\nmodel_ids: [b]\nrun: {name: child, output_dir: runs/child}\n")
    config = load_config(child, root=tmp_path)
    assert config.model_ids == ("b",)
    assert config.run.name == "child"
    assert sorted(config.models) == ["a", "b"]


def test_cycle_is_reported_with_the_chain(tmp_path):
    write(tmp_path, "a.yaml", "extends: b.yaml\n")
    write(tmp_path, "b.yaml", "extends: a.yaml\n")
    with pytest.raises(ConfigError) as excinfo:
        raw_config(tmp_path / "a.yaml")
    assert "cycle" in str(excinfo.value) and "a.yaml" in str(excinfo.value)


def test_unknown_model_id_is_an_error(tmp_path):
    write(tmp_path, "models.yaml", "models:\n  a: {backend: ollama, model: 'm:1'}\n")
    child = write(tmp_path, "child.yaml", "extends: models.yaml\nmodel_ids: [missing]\n")
    with pytest.raises(ConfigError) as excinfo:
        load_config(child, root=tmp_path)
    assert "unknown models" in str(excinfo.value)


def test_no_model_selected_is_an_error(tmp_path):
    child = write(tmp_path, "child.yaml", "run: {name: x, output_dir: runs/x}\n")
    config = load_config(child, root=tmp_path)
    with pytest.raises(ConfigError):
        config.resolve_models()


def test_unknown_key_is_rejected(tmp_path):
    child = write(tmp_path, "child.yaml", "training:\n  max_steps_total: 3\n")
    with pytest.raises(ConfigError) as excinfo:
        load_config(child, root=tmp_path)
    assert "max_steps_total" in str(excinfo.value)


def test_paths_resolve_against_project_root_not_cwd(tmp_path, monkeypatch):
    child = write(tmp_path, "child.yaml", "data:\n  candidates_file: data/processed/x.jsonl\n")
    monkeypatch.chdir("/")
    config = load_config(child, root=tmp_path)
    assert config.data.candidates_file == tmp_path / "data/processed/x.jsonl"
    assert config.run.output_dir == tmp_path / "runs/default"


def test_real_base_config_loads_and_extends_models():
    config = load_config(ROOT / "configs" / "base.yaml", root=ROOT)
    assert config.project.root == ROOT
    assert "gemma3:4b" in config.models
    assert config.training.save_format == "adapter"


def test_every_experiment_and_smoke_config_parses():
    for path in sorted((ROOT / "configs").rglob("*.yaml")):
        if path.name == "models.yaml":
            continue
        config = load_config(path, root=ROOT)
        if config.model_ids:
            config.resolve_models()
