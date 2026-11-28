"""Offline provider contracts: registry resolution and the Ollama adapter."""

from __future__ import annotations

import sys
from types import SimpleNamespace

import pytest

from hallucode.config.models import ModelRef
from hallucode.providers.huggingface import HuggingFaceBackend
from hallucode.providers.ollama import (
    OllamaBackend,
    classify_ollama_error,
    collect_response,
)
from hallucode.providers.protocol import (
    BackendError,
    ChatBackend,
    ChatRequest,
    EmptyBackend,
    Message,
)
from hallucode.providers.registry import build_backend, close_backend


def test_empty_backend_is_the_protocol_double():
    backend = EmptyBackend(["answer"])
    assert isinstance(backend, ChatBackend)
    response = backend.generate(ChatRequest.of([Message("user", "hi")]))
    assert response.text == "answer"
    assert backend.requests[0].messages[0].content == "hi"


def test_registry_unknown_id_lists_known_ids(tmp_path):
    catalogue = {"known": ModelRef(backend="ollama", model="known:1b")}
    with pytest.raises(KeyError) as excinfo:
        build_backend("missing", catalogue, project_root=tmp_path)
    assert "known ids" in str(excinfo.value)
    assert "known" in str(excinfo.value)


def test_registry_explicit_overrides_win_over_model_ref_defaults(tmp_path):
    catalogue = {
        "local": ModelRef(
            backend="ollama", model="remote:1b", temperature=0.1, max_tokens=7
        )
    }
    backend = build_backend(
        "local",
        catalogue,
        project_root=tmp_path,
        temperature=0.9,
        max_tokens=42,
        context_tokens=4096,
    )
    assert isinstance(backend, OllamaBackend)
    assert (backend._temperature, backend._max_tokens, backend._context_tokens) == (
        0.9,
        42,
        4096,
    )


def test_registry_rejects_option_a_backend_does_not_support(tmp_path):
    catalogue = {
        "local": ModelRef(backend="ollama", model="m", adapter_path="adapters/x")
    }
    with pytest.raises(BackendError) as excinfo:
        build_backend("local", catalogue, project_root=tmp_path)
    assert excinfo.value.kind == "unsupported_option"
    assert excinfo.value.transient is False
    assert "adapter_path" in str(excinfo.value)


def test_registry_rejects_context_override_for_hosted_backend(tmp_path):
    catalogue = {
        "hosted": ModelRef(
            backend="opencode",
            model="remote",
            api_key_env="OPENCODE_GO_API_KEY",
        )
    }
    with pytest.raises(BackendError) as excinfo:
        build_backend("hosted", catalogue, project_root=tmp_path, context_tokens=2048)
    assert excinfo.value.kind == "unsupported_option"


def test_huggingface_missing_local_path_fails_before_any_download(tmp_path):
    catalogue = {
        "trained/missing": ModelRef(
            backend="huggingface",
            model="google/gemma-4-E4B-it",
            local_path="models/absent",
        )
    }
    before = set(sys.modules)
    with pytest.raises(BackendError) as excinfo:
        build_backend("trained/missing", catalogue, project_root=tmp_path)
    assert excinfo.value.kind == "model_not_found"
    assert excinfo.value.transient is False
    assert str(tmp_path / "models" / "absent") in str(excinfo.value)
    assert not {"torch", "transformers", "peft"} & (set(sys.modules) - before)


def test_huggingface_resolves_relative_paths_against_project_root(tmp_path):
    (tmp_path / "models" / "merged").mkdir(parents=True)
    catalogue = {
        "trained/ok": ModelRef(
            backend="huggingface",
            model="google/gemma-4-E4B-it",
            local_path="models/merged",
        )
    }
    before = set(sys.modules)
    backend = build_backend("trained/ok", catalogue, project_root=tmp_path)
    assert isinstance(backend, HuggingFaceBackend)
    assert backend.model_path == str(tmp_path / "models" / "merged")
    assert {"torch", "transformers", "peft"} & (set(sys.modules) - before) == set()


def test_trained_id_without_local_path_is_not_looked_up_on_the_hub(tmp_path):
    catalogue = {"trained/x": ModelRef(backend="huggingface", model="google/gemma-4-E4B-it")}
    with pytest.raises(BackendError) as excinfo:
        build_backend("trained/x", catalogue, project_root=tmp_path)
    assert excinfo.value.kind == "model_not_found"


def test_close_backend_never_raises():
    close_backend(EmptyBackend())

    class Exploding:
        def close(self) -> None:
            raise RuntimeError("boom")

    close_backend(Exploding())


def test_ollama_collects_streaming_and_non_streaming_shapes():
    assert collect_response({"message": {"content": "whole"}}) == ("whole", None)
    chunks = [{"message": {"content": "Hel", "thinking": "h"}}, {"message": {"content": "lo"}}]
    assert collect_response(chunks) == ("Hello", "h")


def test_ollama_generate_normalises_stream_and_passes_options():
    class FakeClient:
        def __init__(self):
            self.calls = []

        def chat(self, **kwargs):
            self.calls.append(kwargs)
            return [{"message": {"content": "def f(): pass"}}]

    client = FakeClient()
    backend = OllamaBackend(
        "local", "remote:1b", context_tokens=1024, max_tokens=32, client=client
    )
    response = backend.generate(ChatRequest.of([Message("user", "solve")], max_tokens=32))
    assert response.text == "def f(): pass"
    assert response.backend == "ollama" and response.model == "local"
    call = client.calls[0]
    assert call["stream"] is True and call["model"] == "remote:1b"
    assert call["options"]["num_ctx"] == 1024
    assert call["options"]["num_predict"] == 32


def test_ollama_empty_answer_is_retried_three_times():
    class EmptyClient:
        def __init__(self):
            self.calls = 0

        def chat(self, **kwargs):
            self.calls += 1
            return [{"message": {"content": "   "}}]

    client = EmptyClient()
    backend = OllamaBackend("local", "remote", client=client)
    assert backend.generate(ChatRequest.of([Message("user", "x")])).text.strip() == ""
    assert client.calls == 3


@pytest.mark.parametrize(
    ("error", "transient", "kind"),
    [
        (TimeoutError("read timed out"), True, "timeout"),
        (ConnectionError("connection refused"), True, "connection"),
        (SimpleNamespace(status_code=503), True, "server_error"),
        (SimpleNamespace(status_code=401), False, "auth_error"),
        (SimpleNamespace(status_code=404), False, "model_not_found"),
    ],
)
def test_ollama_error_classification(error, transient, kind):
    mapped = classify_ollama_error(error)
    assert isinstance(mapped, BackendError)
    assert mapped.transient is transient
    assert mapped.kind == kind


