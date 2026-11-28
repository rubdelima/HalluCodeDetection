# Models

`configs/models.yaml` is the catalogue: a stable public ID maps to exactly one
backend reference. Result rows store the ID, so an ID must never be silently
re-pointed at a different model variant. No weight, adapter or merged model is
distributed with this repository.

## Conditions in the frozen data

| Stable ID | Backend | Exact reference | Obtaining it |
|---|---|---|---|
| `gpt-oss:20b` | ollama | `gpt-oss:20b` | `ollama pull gpt-oss:20b` |
| `gemma3:4b` | ollama | `gemma3:4b` | `ollama pull gemma3:4b` |
| `qwen2.5-coder:7b` | ollama | `qwen2.5-coder:7b` | `ollama pull qwen2.5-coder:7b` |
| `gemma4:31b` | ollama | `gemma4:31b` | `ollama pull gemma4:31b` |
| `muse-glimmer:30b` | ollama | `muse-glimmer:30b` | provider catalogue |
| `qwen3.8:27b` | ollama | `qwen3.8:27b` | provider catalogue |
| `devstral-small-2:24b` | ollama | `devstral-small-2:24b` | provider catalogue |
| `qwen2.5-coder:32b` | ollama | `qwen2.5-coder:32b` | `ollama pull qwen2.5-coder:32b` |
| `qwen3-coder:30b` | ollama | `qwen3-coder:30b` | `ollama pull qwen3-coder:30b` |
| `glm-4.7-flash:latest` | ollama | `glm-4.7-flash:latest` | provider catalogue |
| `ornith-1.5:35b` | ollama | `ornith-1.5:35b` | provider catalogue |
| `google/gemma-3-4b-it` | huggingface | `google/gemma-3-4b-it` | HF model card (gated); set `HF_TOKEN` |
| `google/gemma-4-E2B-it` | huggingface | `google/gemma-4-E2B-it` | HF model card (gated); set `HF_TOKEN` |
| `google/gemma-4-E4B-it` | huggingface | `google/gemma-4-E4B-it` | HF model card (gated); set `HF_TOKEN` |
| `deepseek-v4.1-flash` | opencode | `deepseek-v4.1-flash` | `OPENCODE_GO_API_KEY` |
| `mimo-v2.6-flash` | opencode | `mimo-v2.6-flash` | `OPENCODE_GO_API_KEY` |
| `mimo-v2.5` | opencode | `mimo-v2.5` | retired by the provider (2026-11-22); kept for provenance |

## Specialised detectors

| Stable ID | Base | Local path (`local_path`) |
|---|---|---|
| `trained/gemma-4-e4b-best` | `google/gemma-4-E4B-it` | `models/trained/gemma-4-e4b-best` |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | `google/gemma-4-E4B-it` | `models/trained/gemma-4-e4b-weighted-macro-f1-best` |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | `google/gemma-4-E4B-it` | `models/trained/gemma-4-e4b-balanced-macro-f1-best` |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | `google/gemma-4-E4B-it` | `models/trained/gemma-4-e4b-balanced-accuracy-retrained` |
| `trained/smoke-adapter` | `deepseek-ai/deepseek-coder-6.7b-base` | `runs/smoke/training/adapters/best` |

The four specialised Gemma adapters are **not** shipped: they lived on an
external SSD in the original environment and are not required to read the
frozen results. Reproduce them with `configs/experiments/03_*.yaml` and point
`local_path` at the resulting directory. A missing directory is a hard error,
never a silent download. `trained/smoke-adapter` is created by the smoke
training run used to prove save/reload/inference.

## Backend behaviour that matters

- **Ollama**: temperature, context and output limits are sent per request; a
  connection failure, timeout or 5xx is transient; "model not found" is
  permanent.
- **Hugging Face**: generation is deterministic (`do_sample=False`), so the
  configured temperature is effectively unused — the same historical behaviour
  the original implementation had. Loading is centralised in
  `providers/hf_loading.py` (model family/class, tokenizer, adapter) and
  `providers/hf_quant.py` (dtype, 4-bit BitsAndBytes). Inference through this
  backend is **unquantized** unless a caller passes a quantization spec; training
  uses QLoRA 4-bit. Weights must already exist in the HF cache or at
  `local_path`; nothing is downloaded implicitly by the CLI.
- **Tokenizer metadata repair**: `providers/hf_text.py` detects a byte-level
  vocabulary paired with a non-byte-level decoder/pre-tokenizer (the cached
  `deepseek-coder-6.7b-base` snapshot has this defect under transformers 5) and
  restores the byte-level pair once at load. Healthy tokenizers are untouched;
  without the repair, spaces and newlines vanish from every decoded program.
- **Chat templates**: instruct checkpoints use their own template; base
  checkpoints get a deterministic `### Response:` transcript from
  `hf_text.render_conversation`, the same renderer used for SFT targets.
- **OpenCode Go**: OpenAI-compatible Chat Completions over HTTPS. The key is
  read only from the environment variable named in the catalogue
  (`OPENCODE_GO_API_KEY`) and is never logged. 408/429/5xx/timeouts are
  transient; authentication errors are permanent.

## What was executed here

Local Ollama (`gemma3:4b`) generation, rationales, detection and both revision
protocols; one Hugging Face base+adapter detection; a 2-step QLoRA training with
save/reload/generate; one real Optuna trial; and one hosted request to
DeepSeek V4.1 Flash. The Gemma 3/4 weights and the four retained Gemma adapters
were not available on this machine (not cached, disk full), so they are
catalogued and documented but **not executed**. See `docs/implementation.md`.
