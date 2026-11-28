"""Message/request/response values and the backend contract."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class Message:
    role: str
    content: str

    def as_dict(self) -> dict[str, str]:
        return {"role": self.role, "content": self.content}


@dataclass(frozen=True)
class ChatRequest:
    messages: tuple[Message, ...]
    temperature: float | None = 0.0
    max_tokens: int | None = 1024
    context_tokens: int | None = None
    stop: tuple[str, ...] = ()

    @classmethod
    def of(cls, messages: list[Message] | tuple[Message, ...], **options) -> "ChatRequest":
        return cls(messages=tuple(messages), **options)

    def text(self) -> str:
        return "\n".join(f"{item.role}: {item.content}" for item in self.messages)


@dataclass(frozen=True)
class ChatResponse:
    text: str
    backend: str
    model: str
    stop_reason: str | None = None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    meta: dict = field(default_factory=dict)


class BackendError(RuntimeError):
    """Normalised backend failure. `transient` drives the shared retry policy."""

    def __init__(self, message: str, *, transient: bool = False, kind: str = "backend_error"):
        super().__init__(message)
        self.transient = transient
        self.kind = kind


@runtime_checkable
class ChatBackend(Protocol):
    backend_name: str
    model_id: str

    def generate(self, request: ChatRequest) -> ChatResponse: ...

    def close(self) -> None: ...


class EmptyBackend:
    """Test double: replays scripted responses and records requests."""

    backend_name = "empty"
    model_id = "empty"

    def __init__(self, responses: list[str] | None = None):
        self.responses = list(responses or [])
        self.requests: list[ChatRequest] = []
        self.closed = False

    def generate(self, request: ChatRequest) -> ChatResponse:
        self.requests.append(request)
        text = self.responses.pop(0) if self.responses else ""
        return ChatResponse(text=text, backend=self.backend_name, model=self.model_id)

    def close(self) -> None:
        self.closed = True
