# Read-only activity log

**Date:** 2026-11-25. **Scope:** audit of the current 18-page `sqj/` manuscript and its archived
evidence. **Writer:** exploration lead, single process (no subagent fan-out was used; previous
fan-out attempts in this project did not return artifacts).

## Access and tools

- Read-only file inspection: `ls`, `stat`, `sha256sum`, `wc`, `sed`/`grep`, Python JSON/CSV readers.
- No file inside `sqj/`, `data/`, `src/`, `artifacts/` or `analysis/` was modified.
- New files were written only under `sqj/pre_submission_exploration_v2/`.
- Official journal instructions and the special-collection page were retrieved on **2026-11-25**
  through the `r.jina.ai` text proxy because the journal pages reject non-JavaScript clients; the
  source URLs are the official Springer pages. The MiMo V2.6 model card was retrieved the same day
  from Hugging Face.

## Inspected sources

| Area | Paths |
|---|---|
| Manuscript | `sqj/main.tex`, `sqj/sections/*.tex`, `sqj/refs.bib`, `sqj/main.pdf` (pdfinfo, 18 pages) |
| Reports | `sqj/review_reports/{FACT_CHECK_BLOCKERS,MASTER_REVIEW,EVIDENCE_PRESERVATION,CROSS_SECTION_REQUESTS,FINAL_REDUNDANCY_AUDIT}.md` |
| Pipeline code | `src/dataset/build.py`, `src/models/base.py`, `src/evaluations/{run,classify,extraction}.py`, `src/phase7/run.py`, `src/static_analysis/{run,feedback}.py` |
| Data | `data/results/evalplus/dataset_base.json`, `phase1_temp0/`, `evaluation_results.jsonl`, `phase5/`, `phase5_raw_original/`, `phase7*/`, `phase6*/`, `phase1_opencode_baselines/` |
| Statistics | `artifacts/statistics/*.csv`, `analysis_metadata.json`, `scripts/run_statistical_analysis.py` |
| Frozen audit | `analysis/rq3_evidence_investigation/final_verification/tables/*` |
| Configs | `config.yaml`, `config_phase1_temp0_ollama.yaml`, `config_phase1_opencode_baselines.yaml`, `config_phase6_phase7_local.yaml`, `config_phase7_complete.yaml` |

## Prohibited actions not performed

- No LLM inference, hosted API call, generation, fine-tuning or revision run.
- No re-execution of the EvalPlus harness, compiler, Pyright or benchmark.
- No McNemar, Holm, bootstrap, permutation or new confidence interval.
- No `.tex`, `.bib`, figure, dataset, result table, config or manuscript asset edit.
- No PDF rebuild; no submission attempt.
- No replacement paragraphs, abstract, declarations or bibliography entries.

## Consistency checks performed

- SHA-256 of 56 source files (`evidence/source-hashes.csv`).
- Join of split dump and Phase 7 sample ids to `dataset_base.json` by code SHA (T=1.0 corpus).
- Per-detector Phase 7 `compile_ok` distribution for the two recovery candidates.
- Abstract word count (199) and keyword count (6).
- Hash comparison of statistics inputs against `analysis_metadata.json`.

## Limitations

- No raw HTTP request log stores the provider endpoint/alias; model identity rests on stored
  `model_id` fields.
- Per-request temperature is not stored in result rows; settings are inferred from configuration
  and handler defaults.
- The journal site was accessed via a text proxy; exact wording was captured but not the rendered
  page.
