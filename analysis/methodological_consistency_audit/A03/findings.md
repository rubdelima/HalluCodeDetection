# A03 — Findings

## Verified

1. **Stage configuration is documented in configs and handlers.** Detector, judge, feedback and
   revision inference are 0.0; the reported corpus was generated at 1.0. The T=0.0 corpus is a
   separate build and is not the corpus behind Phase 4/7 (SHA join). `SUPPORTED_NO_DIVERGENCE` for
   the configuration map; `CONFIRMED_DIVERGENCE` for the manuscript's global "all inference 0.0".
2. **No label/test leakage into detector or revision prompts.** Teachers receive execution labels for
   rationale generation (disclosed). `SUPPORTED_NO_DIVERGENCE`.
3. **Model roster is 11 local + 3 HF Gemma + 4 specialized + 2 hosted.** Detection rows are
   consistent with the roster; the hosted revision and Phase-1 baseline use `mimo-v2.5`.
   `CONFIRMED_DIVERGENCE` for the V2.5/V2.6 split.
4. **Training provenance is partial.** Two checkpoints have local trial/run metadata; two balanced
   checkpoints are documented only (no local trial/metric row; `/mnt/ssd` absent). `KNOWN_LIMITATION`
   — P2 for reproducibility of the specialized conditions.

## Confounds that remain after this audit

- Hosted vs direct confounds protocol with model/backend.
- Direct vs agentic shares models but changes agent architecture, history and prompts; the contrast
  is not decomposed.
- Base vs specialized bundles rationale, weighting, balancing and checkpoint selection; no ablation.
- With/without feedback changes a whole prompt block.
- Revision has no iteration-only control.

## What cannot be established

- Whether the historical runs used exactly the current prompt versions (no prompt hash per row).
- Whether the hosted provider precision/decoding matches the local configuration (not logged).
- Whether the two documented-only checkpoints would reproduce their reported validation metrics;
  the external SSD is unavailable.
