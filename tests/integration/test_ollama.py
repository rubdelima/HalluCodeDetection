"""Real local Ollama call using the configured smoke model. Requires --live."""

from __future__ import annotations

import pytest

from hallucode.config.load import load_config
from hallucode.domain.tasks import BODY, TaskSpec
from hallucode.providers.protocol import ChatRequest, Message
from hallucode.providers.registry import build_backend, close_backend

pytestmark = pytest.mark.integration


def test_local_ollama_answers_and_closes(tmp_path):
    config = load_config("configs/smoke/04_detection.yaml")
    model_id = config.model_ids[0]
    backend = build_backend(model_id, config.models, project_root=config.project.root,
                            temperature=0.0, max_tokens=32)
    try:
        request = ChatRequest.of(
            [Message("user", "Reply with the single word: pong")],
            temperature=0.0, max_tokens=16,
        )
        response = backend.generate(request)
        assert response.text.strip()
        assert response.backend == "ollama"
        task = TaskSpec(task_id="HumanEval/0", benchmark="humaneval", prompt="def add(a, b):\n",
                        entry_point="add", signature="def add(a, b):", completion_mode=BODY)
        assert task.public_view()["task_id"] == "HumanEval/0"
    finally:
        close_backend(backend)
