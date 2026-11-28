"""Ollama chat backend (transport imported lazily).

Preserves the implemented request policy of ``src/models/ollama_handler.py``:
``num_ctx`` and ``num_predict`` travel in the per-request options, streaming is
used, and an empty answer is retried up to three times because it is transport
noise rather than a model decision. ``ollama`` is imported inside the methods
so importing this module stays cheap.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable, Mapping
from typing import Any

from .protocol import BackendError, ChatRequest, ChatResponse

LOGGER = logging.getLogger(__name__)

_EMPTY_RETRIES = 3
_KEEP_ALIVE = "-1m"


def classify_ollama_error(exc: BaseException) -> BackendError:
    """Map an Ollama/HTTP failure to ``BackendError(transient=...)``."""
    name = type(exc).__name__
    text = str(exc)
    lowered = text.lower()
    status = getattr(exc, "status_code", None)
    if isinstance(exc, TimeoutError) or "timeout" in name.lower() or "timed out" in lowered:
        return BackendError(text, transient=True, kind="timeout")
    if isinstance(exc, (ConnectionError, ConnectionRefusedError)):
        return BackendError(text, transient=True, kind="connection")
    if "connection" in lowered and ("refused" in lowered or "error" in lowered):
        return BackendError(text, transient=True, kind="connection")
    if status is not None:
        if status in (408, 429) or 500 <= int(status) < 600:
            return BackendError(text, transient=True, kind="server_error")
        if status in (401, 403):
            return BackendError(text, transient=False, kind="auth_error")
        if int(status) == 404:
            return BackendError(text, transient=False, kind="model_not_found")
    if "not found" in lowered:
        return BackendError(text, transient=False, kind="model_not_found")
    if "connect" in name.lower():
        return BackendError(text, transient=True, kind="connection")
    return BackendError(text, transient=False, kind="backend_error")


def _message_parts(message: object) -> tuple[str, str | None]:
    if isinstance(message, Mapping):
        content = message.get("content") or ""
        thinking = message.get("thinking")
    else:
        content = getattr(message, "content", "") or ""
        thinking = getattr(message, "thinking", None)
    return str(content), thinking if isinstance(thinking, str) else None


def _as_mapping(chunk: object) -> Any:
    """pydantic chunks expose ``model_dump``; plain mappings pass through unchanged."""
    dump = getattr(chunk, "model_dump", None)
    return dump() if callable(dump) else chunk


def collect_response(result: object) -> tuple[str, str | None]:
    """Normalise a streaming or non-streaming Ollama answer."""
    if isinstance(result, Mapping) or hasattr(result, "model_dump"):
        return _message_parts(_as_mapping(result).get("message", {}))
    if isinstance(result, Iterable):
        texts: list[str] = []
        thoughts: list[str] = []
        for chunk in result:
            payload = _as_mapping(chunk)
            if not isinstance(payload, Mapping):
                continue
            content, thinking = _message_parts(payload.get("message", {}))
            texts.append(content)
            if thinking:
                thoughts.append(thinking)
        return "".join(texts), "".join(thoughts) or None
    return "", None


class OllamaBackend:
    """Chat backend for a local Ollama server."""

    backend_name = "ollama"

    def __init__(
        self,
        model_id: str,
        model: str,
        *,
        temperature: float | None = None,
        context_tokens: int | None = None,
        max_tokens: int | None = None,
        timeout_seconds: float | None = None,
        host: str | None = None,
        client: object | None = None,
    ) -> None:
        self.model_id = model_id
        self._model = model
        self._temperature = temperature
        self._context_tokens = context_tokens
        self._max_tokens = max_tokens
        self._timeout_seconds = timeout_seconds
        self._host = host
        self._client = client

    def __repr__(self) -> str:
        return f"OllamaBackend(model_id={self.model_id!r})"

    def _get_client(self):
        if self._client is None:
            import ollama

            options = {}
            if self._timeout_seconds is not None:
                options["timeout"] = self._timeout_seconds
            self._client = (
                ollama.Client(host=self._host, **options)
                if self._host
                else ollama.Client(**options)
            )
        return self._client

    def _options(self, request: ChatRequest) -> dict[str, object]:
        temperature = (
            request.temperature
            if request.temperature is not None
            else self._temperature if self._temperature is not None else 0.0
        )
        options: dict[str, object] = {"temperature": temperature}
        context = request.context_tokens or self._context_tokens
        if context is not None:
            options["num_ctx"] = context
        max_tokens = request.max_tokens or self._max_tokens
        if max_tokens is not None:
            options["num_predict"] = max_tokens
        return options

    def generate(self, request: ChatRequest) -> ChatResponse:
        client = self._get_client()
        messages = [message.as_dict() for message in request.messages]
        options = self._options(request)
        text, thoughts = "", None
        for attempt in range(1, _EMPTY_RETRIES + 1):
            try:
                result = client.chat(
                    model=self._model,
                    messages=messages,
                    stream=True,
                    options=options,
                    keep_alive=_KEEP_ALIVE,
                )
            except Exception as exc:
                raise classify_ollama_error(exc) from exc
            text, thoughts = collect_response(result)
            if text.strip():
                break
            if attempt == _EMPTY_RETRIES:
                break
        meta: dict[str, int | str] = {"attempts": attempt}
        if thoughts:
            meta["thoughts"] = thoughts
        return ChatResponse(
            text=text, backend=self.backend_name, model=self.model_id, meta=meta
        )

    def close(self) -> None:
        """Close the transport only; the caller owns model lifetime via keep_alive.

        The origin also ran ``ollama stop`` here. That is removed on purpose:
        unloading a model is not the adapter's decision (it may be shared with
        other work) and the CLI writes terminal control sequences to stderr,
        which pollutes the command output.
        """
        client, self._client = self._client, None
        if client is None:
            return
        close = getattr(client, "close", None)
        if callable(close):
            try:
                close()
            except Exception as exc:
                LOGGER.debug("client close failed: %s", exc)