# RQ3 provenance, coverage and pairing

Source files, fingerprints and the machine-readable inventory are in
`file-fingerprints.csv`, `experiment-cohorts.csv`, `model-roster.csv`,
`matching-audit.csv` and `RQ3-manifest.json` (same directory).

## Source files

| Setting | File | Rows | Fingerprint |
|---|---|---|---|
| Standalone static | `data/results/evalplus/phase5/static_analysis_results.jsonl` | 37,158 | recorded |
| Feedback with tools | `phase7_local_tools/classification_with_tools.jsonl` | 22,374 | recorded |
| Feedback with tools | `phase7/classification_with_tools.jsonl` | 2,486 | recorded |
| Revision direct | `phase6_local_tools_legacy_direct/generation_with_tools.jsonl` | 6,193 | recorded |
| Revision agentic | `phase6_local_agentic/generation_with_tools.jsonl` | 6,193 | recorded |
| Revision hosted | `phase6/generation_with_tools.jsonl` | 1,126 | recorded |
| No-feedback detector | `evaluation_results.jsonl` | 74,580 | recorded |
| Corpus / oracle | `dataset_base.json`, `sqj/revisao/a4_split_dump.json` | 6,193 / 3,729 | recorded |

## Cohorts

| Setting | Candidates | Models | Judgments |
|---|---|---|---|
| Standalone static (test) | 1,243 | n/a (tools) | 7,458 = 6 tools × 1,243 |
| Standalone static (corpus) | 6,193 | n/a | 37,158 |
| Paired feedback | 1,243 | 20 | 74,580 without tools + 24,860 with tools |
| Revision direct | 563 tasks | 11 | 6,193 runs |
| Revision agentic | 563 tasks | 11 | 6,193 runs |
| Revision hosted | 563 tasks | 2 | 1,126 runs |

## Pairing audit

- Phase 4 and Phase 7: **20 of 20 detectors** have exactly the same 1,243 candidate keys
  (`candidate_key` = task + sha1(code) + generator). No missing or extra candidate for any
  detector. Detector-level ties reduce a few Phase 4 comparisons to 1,232 to 1,243 keys.
- Phase 5 and Phase 7: the Phase 5 test subset covers **1,243 of 1,243** candidate sample ids.
- Phase 6: initial code is `rounds[0].code`; final code is `final_code`. 231 direct, 236 agentic
  and 42 hosted runs could not be paired because the task is absent from the cached EvalPlus
  release (21 MBPP tasks), and 0 direct/hosted runs lacked a final code (6 agentic runs lacked it).
- Revision initial labels are **derived** by executing the stored initial code with the study's
  existing EvalPlus harness (no new generation); final labels are the stored Phase 6 labels.
- Phase 7 has 6 error rows and 6 empty predictions; these are counted separately, not as negatives.

## Missingness and scope caveats

- 21 MBPP tasks in the corpus are absent from the cached MbppPlus release; loops involving them are
  `NOT_EVALUABLE`.
- Phase 5 has 81 tool-execution errors, all from CrossHair (71 corpus, 10 test); those rows are
  separate from "no diagnostic".
- The four fine-tuned detectors occur in Phase 4/7 but not in Phase 6 (revision uses base models);
  hosted models occur only in the hosted cohorts.
- No run manifest stores per-run timestamps, prompts or decoding parameters for Phases 4/5/7;
  pairing is established by model id + candidate key + identical stored expected labels.
