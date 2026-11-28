"""Offline Hugging Face loading-policy contracts (no torch/transformers import)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from hallucode.providers import hf_loading
from hallucode.providers.protocol import BackendError


FAKE_TRANSFORMERS = SimpleNamespace(
    __version__="5.8.1",
    AutoModelForMultimodalLM=object(),
    AutoModelForImageTextToText=object(),
    AutoModelForCausalLM=object(),
)


def test_hf_family_resolution_never_blindly_uses_causal_lm():
    assert hf_loading.model_family("google/gemma-4-E4B-it") == hf_loading.GEMMA4
    assert hf_loading.model_family("google/gemma-3-4b-it") == hf_loading.GEMMA3
    assert hf_loading.model_family("deepseek-ai/deepseek-coder-6.7b-base") == hf_loading.GENERIC
    gemma4 = hf_loading.resolve_model_class(hf_loading.GEMMA4, FAKE_TRANSFORMERS)
    assert gemma4 is FAKE_TRANSFORMERS.AutoModelForMultimodalLM
    partial = SimpleNamespace(__version__="4.0", AutoModelForImageTextToText=object())
    assert hf_loading.resolve_model_class(hf_loading.GEMMA4, partial) is partial.AutoModelForImageTextToText


def test_hf_without_a_compatible_class_raises_clear_backend_error():
    with pytest.raises(BackendError) as excinfo:
        hf_loading.resolve_model_class(hf_loading.GEMMA4, SimpleNamespace(__version__="3.0"))
    assert excinfo.value.kind == "model_class_unavailable"
    assert "AutoModelForMultimodalLM" in str(excinfo.value)


def test_hf_generation_is_deterministic_and_ignores_temperature():
    settings = hf_loading.generation_settings(0.7)
    assert settings == {"do_sample": False, "temperature": 0.7}
    assert hf_loading.generation_settings()["do_sample"] is False
