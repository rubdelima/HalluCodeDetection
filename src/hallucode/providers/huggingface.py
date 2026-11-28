"""Local Hugging Face chat backend.

Historical behaviour preserved from ``src/models/gemma.py``: generation is
deterministic (``do_sample=False``), so ``temperature`` is effectively ignored
for Hugging Face models even though it is still recorded in the response
metadata. All loading policy (tokenizer, family-specific class, dtype,
quantization, adapter) lives in ``hf_loading.py``; this adapter only builds the
conversation, runs generation and frees the weights.
"""

from __future__ import annotations

import gc
import logging
from pathlib import Path
from typing import Any

from .hf_loading import generation_settings, load_model, load_tokenizer
from .hf_text import render_conversation
from .protocol import BackendError, ChatRequest, ChatResponse

LOGGER = logging.getLogger(__name__)


def _encode_conversation(tokenizer, messages: list[dict], options: dict):
    """Use the model's chat template when it exists; otherwise a plain transcript.

    Base checkpoints (for example ``deepseek-coder-6.7b-base``) have no
    ``chat_template``; transformers 5 refuses to guess one, so the fallback keeps
    local generation usable and is recorded in the response metadata.
    """
    text = render_conversation(tokenizer, messages)
    tokenizer_kwargs: dict[str, object] = {"return_tensors": "pt"}
    if options.get("truncation"):
        tokenizer_kwargs["truncation"] = True
        if options.get("max_length"):
            tokenizer_kwargs["max_length"] = options["max_length"]
    return tokenizer(text, **tokenizer_kwargs)


class HuggingFaceBackend:
    """In-process generator for a base checkpoint or a PEFT adapter."""

    backend_name = "huggingface"

    def __init__(
        self,
        model_id: str,
        model: str,
        *,
        local_path: str | Path | None = None,
        adapter_path: str | Path | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        context_tokens: int | None = None,
        quantization: object | None = None,
        local_files_only: bool = True,
        timeout_seconds: float | None = None,
    ) -> None:
        # `timeout_seconds` is accepted for the uniform adapter contract; local
        # generation has no transport timeout.
        self.model_id = model_id
        self._model_ref = model
        self._local_path = Path(local_path) if local_path is not None else None
        self._adapter_path = Path(adapter_path) if adapter_path is not None else None
        self._temperature = temperature
        self._max_tokens = max_tokens
        self._context_tokens = context_tokens
        self._quantization = quantization
        self._local_files_only = local_files_only
        self._timeout_seconds = timeout_seconds
        # Loaded lazily by ``_ensure_loaded``; the HF objects are third-party shapes.
        self._tokenizer: Any = None
        self._model: Any = None

    def __repr__(self) -> str:
        return f"HuggingFaceBackend(model_id={self.model_id!r})"

    @property
    def model_path(self) -> str:
        """Checkpoint directory: the configured local path or the catalogue name."""
        return str(self._local_path or self._model_ref)

    def _ensure_loaded(self) -> None:
        if self._model is not None:
            return
        self._tokenizer = load_tokenizer(
            self.model_path, local_files_only=self._local_files_only
        )
        self._model = load_model(
            self.model_path,
            adapter_path=str(self._adapter_path) if self._adapter_path else None,
            quantization=self._quantization,
            local_files_only=self._local_files_only,
        )

    def generate(self, request: ChatRequest) -> ChatResponse:
        self._ensure_loaded()
        import torch

        model, tokenizer = self._model, self._tokenizer
        messages = [message.as_dict() for message in request.messages]
        max_tokens = request.max_tokens or self._max_tokens or 1024
        template_options: dict[str, object] = {}
        if self._context_tokens is not None:
            template_options["max_length"] = self._context_tokens
            template_options["truncation"] = True
        temperature = (
            request.temperature if request.temperature is not None else self._temperature or 0.0
        )
        try:
            inputs = _encode_conversation(tokenizer, messages, template_options).to(model.device)
            input_length = inputs["input_ids"].shape[-1]
            with torch.inference_mode():
                generation = model.generate(
                    **inputs,
                    max_new_tokens=max_tokens,
                    **generation_settings(temperature),
                )
            new_tokens = generation[0][input_length:]
            text = tokenizer.decode(new_tokens, skip_special_tokens=True)
        except BackendError:
            raise
        except Exception as exc:
            kind = "out_of_memory" if "out of memory" in str(exc).lower() else "generation_error"
            raise BackendError(
                f"huggingface generation failed for {self.model_id}: {exc}", kind=kind
            ) from exc
        stop_reason = "length" if int(new_tokens.shape[-1]) >= max_tokens else "stop"
        return ChatResponse(
            text=text,
            backend=self.backend_name,
            model=self.model_id,
            stop_reason=stop_reason,
            completion_tokens=int(new_tokens.shape[-1]),
            meta={"deterministic": True, "requested_temperature": temperature},
        )

    def close(self) -> None:
        """Free the model; the historical temperature handling stays documented."""
        model = self._model
        self._model = None
        self._tokenizer = None
        if model is None:
            return
        del model
        gc.collect()
        try:
            import torch

            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception as exc:
            LOGGER.debug("cuda cache cleanup failed: %s", exc)