# Track C — MiMo V2.6 Flash and model identity

The author's decision is binding: the only permitted manuscript label is **MiMo V2.6 Flash**. This
track verifies which endpoint/model ID produced the retained results, inventories stale labels and
checks technical metadata. It does not retag any record.

## C.1 Canonical roster (stored IDs)

| Role | Stored `model_id` | Rows | Evidence |
|---|---|---|---|
| General local SLMs (11) | `gpt-oss:20b`, `gemma3:4b`, `qwen2.5-coder:7b`, `gemma4:31b`, `muse-glimmer:30b`, `qwen3.8:27b`, `devstral-small-2:24b`, `qwen2.5-coder:32b`, `qwen3-coder:30b`, `glm-4.7-flash:latest`, `ornith-1.5:35b` | 3,729 each (Phase 4); 1,243 each (Phase 7) | `evaluation_results.jsonl`; `phase7_local_tools/` |
| General HF Gemma (3) | `google/gemma-3-4b-it`, `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it` | 3,729; 1,243 | same |
| Specialized (4) | `trained/gemma-4-e4b-best`, `trained/gemma-4-e4b-weighted-macro-f1-best`, `trained/gemma-4-e4b-balanced-macro-f1-best`, `trained/gemma-4-e4b-balanced-accuracy-retrained` | 3,729; 1,243 | same |
| Hosted comparator | `deepseek-v4.1-flash` | 3,729; 1,243 | same |
| Hosted comparator | **`mimo-v2.6-flash`** | 3,729; 1,243 | same |
| Hosted revision cohort | `mimo-v2.5` | 563 | `phase6/generation_with_tools.jsonl` |
| Hosted Phase-1 baseline | `mimo-v2.5` | 563 | `phase1_opencode_baselines/dataset_base.json` |

## C.2 Endpoint verdict

- The retained Phase 4 and Phase 7 detection results are stored with `model_id=mimo-v2.6-flash`
  (3,729 rows per detector; 1,243 unique candidates). The provider alias is not stored in a raw
  request log, so the strongest statement is: **the stored result rows identify the endpoint as
  `mimo-v2.6-flash`**; no independent HTTP log confirms the alias mapping.
- Status: `ENDPOINT_CONFIRMED_BY_RESULT_ROW` (not alias-level proof); `AUTHOR_DECIDED` for the
  manuscript label.
- Official model family exists: model card `XiaomiMiMo/MiMo-V2.6-Flash-RL` (Hugging Face, accessed
  2026-11-25), technical report MiMo-V2.6 (arXiv 2610.11959). The card describes the checkpoint as
  the efficiency-balanced MiMo-V2.6 variant.

## C.3 Technical metadata

| Claim | Manuscript | Official source | Verdict |
|---|---|---|---|
| Total parameters | 310B (`03_experimental_setup.tex:62`) | model card: 309B total / 15B activated | `PARAMETER_COUNT_UNVERIFIED` (310B not supported; 309B supported) |
| Citation | `xiaomimimo2026mimov25` (V2.5 card) | V2.6 card + technical report | `SOURCE_UNVERIFIED` for V2.5; V2.6 source not in `refs.bib` |

The V2.5 bibliography entry must not be used for a V2.6 claim. The later writer needs a verified
V2.6 source; this audit does not add a bibliography entry.

## C.4 Obsolete identifier inventory

See `C-obsolete-identifier-locations.csv`. Active manuscript locations:

1. `sections/03_experimental_setup.tex:62` — roster row "MiMo V2.5 & 310B & Generation, detection".
2. `sections/03_experimental_setup.tex:83` — "and MiMo V2.5 \citep{xiaomimimo2026mimov25}".
3. `refs.bib:298-303` — entry key/title/URL for MiMo-V2.5.

The RQ1 results table (`sections/04_results_rq1.tex:80,142`) already uses "MiMo V2.6 Flash" and its
numbers match the `mimo-v2.6-flash` Phase 4 rows (877/1,243 exact). Those two locations are correct
and must not be changed to V2.5.

## C.5 Hidden cohort conflict (material)

The **hosted revision cohort** (Phase 6, 563 runs) and the **hosted Phase-1 baseline** were produced
with `mimo-v2.5`, not V2.6. The RQ3 revision section names only "hosted covers two models" and does
not name MiMo, so no obsolete label is printed; however, if the later writer attributes those hosted
revision results to "MiMo V2.6 Flash", the attribution would be false. Options require author input:
keep the hosted revision cohort unnamed, describe it as a legacy endpoint, or drop it from the
article. No retagging of stored rows is permitted.

## C.6 "Small language model" boundary

The roster separates 14 general SLMs (≤35B local) from two hosted comparators (552B, ~309B) without
an explicit parameter cutoff. No manuscript sentence defines the operational selection criterion.
Label: `NOT_AUTHOR_DECIDED`; the author must define or retain the roster-based usage.

Other-name scan: the 20 stored IDs in Phase 4/7 match the manuscript roster one-to-one (11 local, 3 HF Gemma base, 4 specialized, DeepSeek, MiMo); no additional alias mismatch found. The only mismatch is the MiMo version split described above.

Evidence: `evaluation_results.jsonl`; `phase7*/`; `phase6/generation_with_tools.jsonl`;
`phase1_opencode_baselines/`; `config.yaml:100-120`; `refs.bib:298-303`;
`https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL` (accessed 2026-11-25).
