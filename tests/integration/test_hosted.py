"""One short hosted request. Opt-in: requires --live AND a real API key."""

from __future__ import annotations

import os

import pytest

from hallucode.config.load import load_config
from hallucode.providers.protocol import ChatRequest, Message
from hallucode.providers.registry import build_backend, close_backend

pytestmark = pytest.mark.integration


def test_hosted_backend_one_short_call():
    if not os.environ.get("OPENCODE_GO_API_KEY"):
        pytest.fail("OPENCODE_GO_API_KEY is required for the hosted integration test")
    config = load_config("configs/experiments/01_generation_hosted.yaml")
    model_id = "deepseek-v4.1-flash"
    backend = build_backend(model_id, config.models, project_root=config.project.root,
                            temperature=0.0, max_tokens=24)
    try:
        response = backend.generate(
            ChatRequest.of([Message("user", "Reply with the single word: pong")], temperature=0.0, max_tokens=16)
        )
        assert response.text.strip()
        assert os.environ["OPENCODE_GO_API_KEY"] not in (response.text or "")
    finally:
        close_backend(backend)
