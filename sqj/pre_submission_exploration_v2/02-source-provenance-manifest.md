# Source provenance manifest

## Snapshot identity

| Item | Value |
|---|---|
| Manuscript | `sqj/main.tex` + `sqj/sections/*.tex` |
| PDF | `sqj/main.pdf`, 18 pages, A4, built 2026-11-24 23:47, sha256 `3437bf5e9b02ce54…` |
| `main.tex` | 5,644 bytes, sha256 `5d8f548d94069ae9…` |
| Class | `sn-jnl.cls` (official Springer Nature), options `pdflatex,iicol,sn-apa` |
| Bibliography | `sqj/refs.bib`, 16,357 bytes, sha256 `f3683cc529ba4418…` |
| Reports | `sqj/review_reports/` (MASTER_REVIEW, FACT_CHECK_BLOCKERS, EVIDENCE_PRESERVATION, CROSS_SECTION_REQUESTS, FINAL_REDUNDANCY_AUDIT, per-section) |
| Audit directory | `sqj/pre_submission_exploration_v2/` (new; no prior directory overwritten) |

Full hash list: `evidence/source-hashes.csv` (56 files, observed 2026-11-25).

## Source hierarchy used

1. Raw experiment records: `data/results/evalplus/` (dataset_base, evaluation_results, phase5, phase6, phase7).
2. Executed code: `src/` pipeline modules and `scripts/run_statistical_analysis.py`.
3. Frozen audit tables: `analysis/rq3_evidence_investigation/final_verification/tables/`.
4. Manuscript and reports: `sqj/`.
5. Official journal pages (accessed 2026-11-25).

## Data and artifact provenance

| Artifact | Rows / size | Role | Fingerprint (prefix) |
|---|---|---|---|
| `dataset_base.json` | 6,193 | T=1.0 frozen corpus (reported results) | `0a85fdc4a0bc2730` |
| `phase1_temp0/ollama/dataset_base.json` | 6,193 | T=0.0 re-execution (not used by Phase 4/7) | `2760a3fd58979e16` |
| `phase1_temp0/hosted/dataset_base.json` | 1,126 | T=0.0 hosted re-execution | see hash file |
| `evaluation_results.jsonl` | 74,580 | Phase 4, 20 detectors × 3,729 | `0983f945910550a5` |
| `phase7_local_tools/…` | 22,374 | Phase 7 local/HF/fine-tuned, 18 × 1,243 | see hash file |
| `phase7/…` | 2,486 | Phase 7 hosted, 2 × 1,243 | `d3700f4e6d1a6d75` |
| `phase5/static_analysis_results.jsonl` | 37,158 | Phase 5, 6 tools × 6,193 | `3372bfa646178f6d` |
| `phase5_raw_original/…` | 37,158 | pre-fix raw baseline | see hash file |
| `phase1_temp0/ollama/phase5/…` | 37,158 | Phase 5 on T=0.0 corpus | see hash file |
| `phase6_local_tools_legacy_direct/…` | 6,193 | revision direct | see hash file |
| `phase6_local_agentic/…` | 6,193 | revision agentic | see hash file |
| `phase6/…` | 1,126 | revision hosted (`mimo-v2.5`) | `6c42f42c5e550138` |
| `artifacts/statistics/rq4_phase6_generation_comparisons.csv` | 2 rows | McNemar+Holm, Phase 6 vs Phase 1, 2 hosted | see file |
| `artifacts/statistics/rq4_phase7_detection_comparisons.csv` | 32 rows | permutation+Holm, 2 hosted × 16 metrics | see file |
| `artifacts/statistics/analysis_metadata.json` | — | statistics run 2026-09-20, commit 6fdcacd | — |

## Statistics input check

`analysis_metadata.json` hashes: `dataset_base`, `phase5`, `phase6` match current files;
`evaluation_results.jsonl` and hosted `phase7` do **not** match (see `D-statistical-evidence.md`).
The stale statistics outputs are preserved, not regenerated.

## Report inventory

| File | Content |
|---|---|
| `00-final-exploration-handoff.md` | lead reconciliation and verdict |
| `01-evidence-ledger.csv` | 23 issues with status and proof |
| `02-source-provenance-manifest.md` | this file |
| `03-unresolved-author-questions.md` | author-owned facts |
| `04-cross-section-factual-conflicts.md` | manuscript contradictions |
| `A-pipeline-syntax.md`, `A-syntax-record-ledger.csv` | representation, 17 Syntax records |
| `B-temperature-provenance.md` | stage-specific sampling |
| `C-model-identity.md`, `C-obsolete-identifier-locations.csv` | MiMo and roster |
| `D-statistical-evidence.md` | stored tests and cohorts |
| `E-sqj-compliance.md` | official rules and metadata |
| `05-read-only-activity-log.md` | activity certification |

## Evidence folder

`evidence/` contains: `source-hashes.csv` (56 files), copies of the small statistics CSVs used for
Track D, the 17-row Syntax ledger context, and extracted guideline passages with URLs and access
date. Large raw files are referenced by path and hash, not duplicated.
