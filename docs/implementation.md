# Implementation report

What this delivery contains, what was actually executed, and what remains
externally untested. Every command below was run in this environment; nothing
here is inferred from a passing exit code alone.

## Environment used for validation

| Item | Value |
|---|---|
| Machine | Linux, 1× NVIDIA RTX 4090 (24 GB), CUDA 13.0 |
| Python | 3.14.6 (the pre-existing environment's virtualenv; `pyproject.toml` requires ≥3.12) |
| Interpreter | `/home/forcaaerea/Documentos/HalluCodeDetection/.venv/bin/python` |
| Ollama | local service, `gemma3:4b` (3.3 GB) used for real inference |
| Hugging Face cache | `deepseek-ai/deepseek-coder-6.7b-base` (13 GB) was already cached and is the only base used |
| Disk | ~290 GB partition, 100 % used before this work; no weights were downloaded |

The environment could not be created with `uv sync` in this session: the disk had
less than 1 GB free, so a second virtualenv with Torch/EvalPlus was impossible.
All commands were therefore executed with the pre-existing virtualenv on
`PYTHONPATH=src`, which contains exactly the versions listed in
`pyproject.toml`'s extras (`torch 2.12`, `transformers 5.8.1`, `peft 0.19.1`,
`trl 1.4.0`, `optuna 4.9.0`, `evalplus`, `pyright 1.1.414`, `ruff`, `pylint`,
`semgrep`, `crosshair`, `matplotlib`, `scipy`, `pandas`). On a normal machine the
documented entry point is `uv run hallucode …`.

## Capabilities implemented

All eight activities exist with a real implementation and a CLI:

`generate`, `rationalize`, `train`, `detect`, `static`, `feedback`, `revise`
(individual and dual), plus the analyses `analysis/{rq1,rq2,static,feedback,
revision,figures}`. Details of the contracts are in `docs/architecture.md`.

## Deterministic verification

```bash
PYTHONPATH=src <python> -m pytest tests --ignore=tests/integration -q   # 179 passed
PYTHONPATH=src <python> -m compileall -q src tests analysis             # ok
<venv>/ruff check src analysis tests                                    # All checks passed
PYTHONPATH=src <python> -m mypy src/hallucode                           # Success: no issues found in 104 source files
```

Coverage highlights (all offline, no models):
configuration inheritance/cycles/list replacement/unknown keys, JSONL resume and
interrupted-tail quarantine, prompt leakage sentinels, parsing states
(`{"levels": []}` → correct vs. empty/invalid/unknown), candidate recovery and
idempotent adaptation, task-grouped split and train-only balancing, the
compile→Pyright chain (`not_run` ≠ clean), detection plain vs. feedback on one
service, both revision protocols (submit-early, revise, empty replacement, last
round, one-oracle-call spy, two role histories), weighted-loss math on small
tensors, Optuna grid exhaustion/resume with a lock, retention confinement,
metrics by hand, task-clustered bootstrap, and the 200-line/cheap-import gates.

Frozen-corpus reproduction on the packaged data (`data/processed`):

- 6,193 candidates, 18,579 rationales, 563 tasks; split 366/84/113 tasks and
  12,078/2,772/3,729 rows, identical to the archived map (563/563 tasks).
- `sample_indices.csv` identity mapping reproduced 3,729/3,729.
- Test population: 1,243 unique candidates from 113 tasks; 900 correct,
  343 with an error, 272 `functional`, 79 `runtime` references.
- Detection storage: 74,580 rows = 20 detectors × 3,729.

## Real executions (this machine)

| Operation | Evidence |
|---|---|
| Generation | `hallucode generate --config configs/smoke/01_generation.yaml`: 2 tasks through `gemma3:4b` + real EvalPlus execution; HumanEval/0 `correct` (base+plus, 1006/0), Mbpp/2 `functional` with failing-input evidence persisted |
| Rationales | `rationalize` on 2 frozen candidates: real teacher JSON parsed, status `ok`, no fallback |
| Detection (Ollama) | `detect` 2 candidates, status `ok`, labels parsed and persisted; second invocation completed 0 new rows (resume) |
| Detection (HF adapter) | `configs/smoke/04_detection_adapter.yaml` with `trained/smoke-adapter`: base + PEFT adapter loaded from disk, two structured predictions persisted |
| Static | `static` 3 candidates × compile/Pyright: real Pyright (≈0.28 s/sample), findings filtered to the fixed rule groups; second invocation reused all 6 rows |
| Feedback | `feedback` 2 candidates with a real compile+Pyright block supplied to the detector; condition `static_feedback` persisted |
| Revision individual | `revise --config configs/smoke/07_single.yaml`: initial generation, tools, self-review, decision parsing fell back (`parse_error` recorded, not a run failure), 2 cycles, one final oracle evaluation |
| Revision dual | `revise --config configs/smoke/07_dual.yaml`: Developer/Analyzer histories, Analyzer submitted on round 1, final candidate `correct` (1006/0) |
| Training | `hallucode train --config configs/smoke/03_training.yaml`: 2 optimizer steps on the cached 6.7B base, losses 0.6487/0.6471 (finite), adapter + tokenizer saved, validation ran (accuracy 0.0 on two fixture rows — two steps do not learn) |
| HF integration test | `pytest tests/integration/test_hf_training.py --live`: `..` (2 passed) — real-base adapter path asserting trainable LoRA params, ≥2 steps, changed adapter tensor, save/reload from disk and non-empty generation; plus the tiny-model `merged` path (merge → save → reload → generate) with no download |
| Search | `hallucode train --config configs/smoke/03_search.yaml`: 1 real trial persisted in SQLite; a second invocation reopened the study with zero new training steps and one trial row (resume proven) |
| Hosted backend | `pytest tests/integration/test_hosted.py --live` with the credential from the environment: one short request to `deepseek-v4.1-flash`, response persisted, key absent from output |
| No UI | Every command above ran with `--no-ui`; logs were written per session under `runs/<name>/logs/` |
| Resume | Generation/static/detection/search were each re-invoked; completed keys were reused, no duplicate rows |
| Incompatible resume | Re-using the detection output directory with a different model was refused with the saved-vs-current configuration diff |
| Exit codes | unknown model → `2`; missing local weights → `1` with a message that says weights are never downloaded implicitly; `130` is wired to the interrupt path |
| Analyses | `python -m analysis.{rq1,rq2,static,feedback,revision}` and `analysis.figures` on the extracted corpus; outputs under `runs/analysis/` |

### Analysis headline numbers (reproduced from the frozen files)

- RQ1: 1,243 candidates / 113 tasks. Base `google/gemma-4-E4B-it` exact-set
  0.4626, macro-F1 0.3790; best single detector `muse-glimmer:30b` 0.7973;
  always-`correct` baseline 0.7241 (macro-F1 0.2100, alert precision undefined).
- RQ2: paired exact-set deltas against the same base on identical candidates —
  `trained/gemma-4-e4b-best` +0.3186, weighted-MF1 +0.2735, balanced-MF1
  +0.1786, balanced-accuracy +0.2180; transition counts reproduce the frozen
  audit (both-right 502 / corrected 469 / regressed 73 / both-wrong 199 for the
  best adapter).
- Static: Pyright runtime recall 7/79 = 0.0886 on test tasks (20 false alarms);
  compile syntax recall 17/17; corpus stratum 38/329. CrossHair `status="error"`
  rows are reported as `not_run`, never as clean.
- Feedback: 24,835 valid pairs of 24,860 attempted; transitions both-right
  13,526 / corrected 1,631 / regressed 1,896 / both-wrong 7,782; global
  two-way bootstrap exact-set delta −0.0113 (95 % −0.0471…+0.0159).
- Revision: 542 evaluable tasks; net delta direct +0.0364 (CI 0.0253…0.0481),
  dual +0.0651 (0.0522…0.0783); EvalPlus is not invoked by the analysis.

## Deliberate differences from the original implementation

These are recorded because they change infrastructure or the environment, not
the scientific target:

1. **Candidate construction** is split into recovery and adaptation. Recovery
   reuses the delivered answer; adaptation places it for the benchmark. The
   detector still reads the delivered response, exactly as before.
2. **One detection service** serves the plain and the feedback conditions; the
   feedback condition never repairs code.
3. **History-budget policy** exists as an explicit configuration hook
   (`revision.max_history_chars`, unset by default); histories are never
   silently truncated.
4. **Reviewer-parse fallback** is persisted as `status: parse_error` and counted
   separately from infrastructure failures, so a local model that does not
   answer in JSON does not fail the whole run (the historical default decision
   is kept).
5. **Byte-level tokenizer repair.** The cached `deepseek-coder-6.7b-base`
   snapshot declares a byte-level vocabulary with a SentencePiece-style decoder,
   which destroys spaces and newlines under transformers 5. `hf_text.py` detects
   the mismatch and restores the byte-level pair at load time (a no-op for
   healthy tokenizers). Without it every generated program was unusable.
6. **Chat-template fallback.** Base checkpoints have no chat template;
   `hf_text.render_conversation` renders a deterministic transcript with a
   `### Response:` marker, and `training/examples.py` delegates to that same
   function, so the SFT target and the inference prompt cannot drift. Instruct
   checkpoints use their own native template in both directions.
7. **Training smoke base.** Gemma 3/4 weights were not cached and could not be
   downloaded on a full disk, so the functional training profile uses the
   cached DeepSeek Coder 6.7B base. The scientific profiles still declare Gemma
   4 E4B; nothing about the scientific condition was changed to fit this
   machine.

## Not verified here (concrete, external)

- **Gemma 3/4 (HF) inference and the four retained Gemma adapters**: weights are
  not cached, the disk is full, and they live on an external SSD in the original
  environment. The catalog and loaders support them; they were not executed.
- **Full scientific runs** (563 tasks × 11 generators, 20 detectors, six tools,
  two revision protocols) were not repeated: that is the original study, not a
  functional smoke, and reproducing it needs tens of GB of weights.
- **Scientific-profile merge** (`save_format: both` on Gemma 4 E4B): the merge
  path was proven with the tiny-model integration test, not with the 6.7B base
  (a merged copy would need ~13 GB on a full disk).
- **Ollama models other than `gemma3:4b`** and **hosted MiMo**: present in the
  catalogue, not exercised. The hosted DeepSeek call was verified.
- **`label_weighted` loss on a GPU run**: the weighted loss is unit-tested on
  small tensors (shift, mask, class-token weights, normalisation); the real
  2-step training smoke used the `standard` loss. The scientific profiles
  declare the weighted condition.
- **`uv sync` / `uv run`** in a fresh environment: not executable here for disk
  reasons (see above); the lockfile and extras are declared, and CI runs the CPU
  job.
