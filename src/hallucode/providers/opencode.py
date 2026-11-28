"""OpenCode Go backend: OpenAI-compatible Chat Completions over httpx.

``httpx`` is imported lazily. The API key is read only from the environment
variable named by the catalogue entry (``ModelRef.api_key_env``); it is never
included in ``repr``, log text or error messages. Retry/backoff is the caller's
policy: this adapter performs exactly one request but classifies the failure
(408/429/5xx/timeout transient; authentication/model errors permanent).
"""

from __future__ import annotations

import logging
import os
import uuid
from typing import Any

from .protocol import BackendError, ChatRequest, ChatResponse

LOGGER = logging.getLogger(__name__)

DEFAULT_BASE_URL = "https://opencode.ai/zen/go/v1/chat/completions"
DEFAULT_API_KEY_ENV = "OPENCODE_GO_API_KEY"
_TRANSIENT_STATUS = frozenset({408, 425, 429}) | frozenset(range(500, 600))


def classify_http_status(status: int, detail: str = "") -> BackendError:
    """Map an HTTP status to ``BackendError(transient=...)``."""
    message = f"HTTP {status} from the hosted backend"
    if detail:
        message = f"{message}: {detail[:200]}"
    if status in _TRANSIENT_STATUS:
        return BackendError(message, transient=True, kind="server_error")
    if status in (401, 403):
        return BackendError(message, transient=False, kind="auth_error")
    if status == 404:
        return BackendError(message, transient=False, kind="model_not_found")
    return BackendError(message, transient=False, kind="http_error")


def classify_transport_error(exc: BaseException) -> BackendError:
    """Map an httpx/transport failure to ``BackendError(transient=...)``."""
    import httpx

    text = str(exc) or type(exc).__name__
    if isinstance(exc, httpx.TimeoutException):
        return BackendError(text, transient=True, kind="timeout")
    if isinstance(exc, httpx.TransportError):
        return BackendError(text, transient=True, kind="connection")
    return BackendError(text, transient=False, kind="backend_error")


class OpenCodeBackend:
    """Hosted chat backend selected by a stable catalogue ID."""

    backend_name = "opencode"

    def __init__(
        self,
        model_id: str,
        model: str,
        *,
        api_key_env: str = DEFAULT_API_KEY_ENV,
        reasoning_effort: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        timeout_seconds: float | None = None,
        base_url: str = DEFAULT_BASE_URL,
        client: object | None = None,
    ) -> None:
        api_key = os.environ.get(api_key_env) if api_key_env else None
        if not api_key:
            raise BackendError(
                f"{api_key_env} is not set; export it or add it to the ignored .env file",
                transient=False,
                kind="missing_api_key",
            )
        self.model_id = model_id
        self._model = model
        self._api_key_env = api_key_env
        self._api_key = api_key
        self._reasoning_effort = reasoning_effort
        self._temperature = temperature
        self._max_tokens = max_tokens
        self._timeout_seconds = timeout_seconds
        self._base_url = base_url
        # httpx.Client lazily created, or a test double: only ``post``/``close`` are used.
        self._client: Any = client

    def __repr__(self) -> str:
        return (
            f"OpenCodeBackend(model_id={self.model_id!r}, "
            f"api_key_env={self._api_key_env!r})"
        )

    def _get_client(self):
        if self._client is None:
            import httpx

            self._client = httpx.Client(timeout=self._timeout_seconds)
        return self._client

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "HalluCode/0.1",
            "x-opencode-session": f"hallucode-{uuid.uuid4()}",
        }

    def _payload(self, request: ChatRequest) -> dict[str, object]:
        temperature = (
            request.temperature
            if request.temperature is not None
            else self._temperature if self._temperature is not None else 0.0
        )
        payload: dict[str, object] = {
            "model": self._model,
            "messages": [message.as_dict() for message in request.messages],
            "temperature": temperature,
            "max_tokens": request.max_tokens or self._max_tokens,
            "stream": False,
        }
        if self._reasoning_effort is not None:
            # OpenAI-compatible override; the provider ignores Xiaomi's native switch.
            payload["reasoning_effort"] = self._reasoning_effort
        else:
            payload["thinking"] = {"type": "disabled"}
        return payload

    def generate(self, request: ChatRequest) -> ChatResponse:
        import httpx

        try:
            response = self._get_client().post(
                self._base_url, json=self._payload(request), headers=self._headers()
            )
        except httpx.HTTPError as exc:
            raise classify_transport_error(exc) from exc
        if response.status_code >= 400:
            raise classify_http_status(response.status_code, response.text)
        try:
            body = response.json()
            choice = body["choices"][0]
            text = choice["message"].get("content") or ""
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise BackendError(
                f"unexpected hosted response shape for {self.model_id}: "
                f"{response.text[:200]}",
                transient=False,
                kind="unexpected_response",
            ) from exc
        if not isinstance(text, str):
            raise BackendError(
                f"hosted backend returned non-text content for {self.model_id}",
                transient=False,
                kind="unexpected_response",
            )
        usage = body.get("usage") or {}
        message = choice.get("message") or {}
        meta = {}
        thoughts = message.get("reasoning_content") or message.get("reasoning")
        if isinstance(thoughts, str) and thoughts:
            meta["thoughts"] = thoughts
        return ChatResponse(
            text=text,
            backend=self.backend_name,
            model=self.model_id,
            stop_reason=choice.get("finish_reason"),
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            meta=meta,
        )

    def close(self) -> None:
        client, self._client = self._client, None
        if client is not None and callable(getattr(client, "close", None)):
            try:
                client.close()
            except Exception as exc:
                LOGGER.debug("client close failed: %s", exc)