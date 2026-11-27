# A03 — Leakage and confounds

## Verified non-leakage

- Detector prompts contain no labels, tests, expected outputs or rationales (Phase 4 and 7).
- Teacher prompts contain execution labels; disclosed and intended for supervision.
- The revision loop never sees test outcomes.

## Confounds by comparison

| Comparison | Confounds | Consequence |
|---|---|---|
| Base vs specialized | training data, rationale presence, loss weighting, balancing, checkpoint selection | bundled procedure, no rationale ablation (disclosed) |
| Local vs hosted | model family, size, quantization, provider precision, decoding stack | not a clean size or "SLM vs large" contrast |
| Direct vs agentic | same 11 models, different agent architecture and history handling | protocol difference is real but unisolated from prompt/history changes |
| Hosted vs direct | different models and backend, same code path | **not a protocol comparison**; model and backend are confounded |
| With vs without static feedback | diagnostics + reliability instruction in one block | effect of the block, not of a specific sentence |
| Revision vs Phase 1 | fresh generation, tools, up to 5 attempts, reviewer | no iteration-only control (disclosed) |

## Selection and post-hoc issues

- Fine-tuned checkpoints were selected on validation; test used once. Two of four checkpoints lack a
  local trial/metric row (documented only).
- The 21 absent benchmark tasks are a reanalysis limitation, not a run-time exclusion.
- The initial revision labels were derived after the fact; see A01.

## Model identity

- Detection: `mimo-v2.6-flash`; revision and Phase-1 baseline: `mimo-v2.5`.
- The manuscript roster/citation still says V2.5; the RQ1 table says V2.6. The hosted revision cohort
  must not be attributed to V2.6.
- "Small language model" has no explicit parameter cutoff in the manuscript; the roster separates 14
  local models (≤35B) from two hosted comparators.

## Temperature

- Corpus generation: 1.0 (historical); detector/judge/feedback/revision inference: 0.0.
- The manuscript's "all inference 0.0" is overbroad; per-row temperature is not stored.
