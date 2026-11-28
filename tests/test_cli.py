"""CLI boundary: override guard, configuration errors and exit codes."""

from __future__ import annotations

from pathlib import Path

import pytest

from hallucode.application import build_options, check_overrides, load_command
from hallucode.cli import main
from hallucode.config.load import ConfigError, load_config

ROOT = Path(__file__).resolve().parents[1]


def test_overrides_are_rejected_outside_smoke_profiles():
    scientific = load_config(ROOT / "configs" / "experiments" / "04_detection.yaml")
    options = build_options("detect", scientific)
    with pytest.raises(ConfigError):
        check_overrides(options, overrides_used=True)
    smoke = load_config(ROOT / "configs" / "smoke" / "04_detection.yaml")
    build_options("detect", smoke, limit=1)
    check_overrides(build_options("detect", smoke), overrides_used=True)


def test_missing_config_and_missing_command_exit_with_2(tmp_path):
    assert main([]) == 2
    assert main(["detect", "--config", str(tmp_path / "absent.yaml")]) == 2


def test_invalid_configuration_exits_with_2(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("training: {unknown_key: 1}\n", encoding="utf-8")
    assert main(["train", "--config", str(bad)]) == 2


def test_unknown_command_is_not_silently_dropped():
    with pytest.raises(ConfigError):
        load_command("does-not-exist")


def test_smoke_profile_resolves_models_and_output_directory():
    config = load_config(ROOT / "configs" / "smoke" / "01_generation.yaml")
    options = build_options("generate", config, limit=1)
    assert options.models == ("gemma3:4b",)
    assert options.output_dir == ROOT / "runs/smoke/generation"
    assert options.config.run.smoke is True
