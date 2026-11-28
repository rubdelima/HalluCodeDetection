"""Offline hosted-backend contracts (httpx MockTransport, no network)."""

from __future__ import annotations

import json

import httpx
import pytest

from hallucode.providers.opencode import OpenCodeBackend, classify_http_status
from hallucode.providers.protocol import BackendError, ChatRequest, Message


def test_hosted_missing_api_key_is_permanent(monkeypatch):
    monkeypatch.delenv("TEST_HOSTED_KEY", raising=False)
    with pytest.raises(BackendError) as excinfo:
        OpenCodeBackend("hosted", "remote", api_key_env="TEST_HOSTED_KEY")
    assert excinfo.value.kind == "missing_api_key"
    assert excinfo.value.transient is False


def _hosted(monkeypatch, handler, **kwargs) -> OpenCodeBackend:
    monkeypatch.setenv("TEST_HOSTED_KEY", "secret-key-123")
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return OpenCodeBackend(
        "hosted", "remote", api_key_env="TEST_HOSTED_KEY", client=client, **kwargs
    )


def test_hosted_generate_sends_key_and_parses_usage(monkeypatch):
    seen = {}

    def handler(request):
        seen["request"] = request
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": "def f(): pass"}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 5, "completion_tokens": 2},
            },
        )

    backend = _hosted(monkeypatch, handler, reasoning_effort="none")
    response = backend.generate(ChatRequest.of([Message("user", "solve")], max_tokens=64))
    assert response.text == "def f(): pass"
    assert (response.prompt_tokens, response.completion_tokens) == (5, 2)
    assert response.stop_reason == "stop"
    request = seen["request"]
    assert request.headers["authorization"] == "Bearer secret-key-123"
    body = json.loads(request.content)
    assert body["model"] == "remote" and body["stream"] is False
    assert body["max_tokens"] == 64 and body["reasoning_effort"] == "none"
    assert "thinking" not in body
    assert "secret-key-123" not in repr(backend)


@pytest.mark.parametrize(
    ("status", "transient", "kind"),
    [(429, True, "server_error"), (408, True, "server_error"), (500, True, "server_error"),
     (401, False, "auth_error"), (403, False, "auth_error"), (404, False, "model_not_found"),
     (400, False, "http_error")],
)
def test_hosted_http_status_classification(status, transient, kind):
    error = classify_http_status(status, "detail")
    assert error.transient is transient and error.kind == kind


def test_hosted_timeout_is_transient(monkeypatch):
    def handler(request):
        raise httpx.ReadTimeout("slow", request=request)

    backend = _hosted(monkeypatch, handler)
    with pytest.raises(BackendError) as excinfo:
        backend.generate(ChatRequest.of([Message("user", "x")]))
    assert excinfo.value.transient is True
    assert excinfo.value.kind == "timeout"


