# Cohort and scoring contract

## Cohorts

| Cohort | Unit | Size | Source |
|---|---|---|---|
| Corpus | candidate | 6,193 (563 tasks × 11 generators) | `dataset_base.json` |
| Held-out detection | candidate | 1,243 (113 tasks × 11) | `a4_split_dump.json` test, unique `(task, generator)` |
| General detectors | detector | 14 (11 local + 3 Gemma base) | `evaluation_results.jsonl` |
| Specialized | detector | 4 Gemma 4 E4B checkpoints | same |
| Hosted detection | detector | 2 (`deepseek-v4.1-flash`, `mimo-v2.6-flash`) | same |
| Feedback pairs | detector × candidate | 24,860 attempted | Phase 4 + Phase 7 |
| Revision | model × task | 6,193 single-agent, 6,193 dual-agent; 5,962 / 5,957 evaluable | Phase 6 files |

## Reference outcomes

900 correct, 343 failing; 17 Syntax, 79 Runtime (62 exception + 17 timeout), 272 Functional;
25 candidates carry Runtime and Functional. Correct is test-suite-relative and mutually exclusive
with errors. The 1,243 candidates include 201 candidates in 74 code-hash collision groups; the
three-part key `task:sha1(code):generator` is required (1,116 `(task, sha)` units would be wrong).

## Scoring rules

| Endpoint | Aggregation | Denote |
|---|---|---|
| RQ1 exact set | per-label majority (label if ≥2/3) | 1,243 candidates |
| RQ1 binary alert | alert of the per-label majority set | matches Table 4 (e.g., 875 base alerts) |
| RQ1 repeatability | agreement across the 3 stored judgments | descriptive only |
| RQ2 | same as RQ1 | 6 conditions |
| RQ3 feedback before | whole-set majority (modal exact set; `None` on 3 distinct) | 19 ties excluded |
| RQ3 feedback after | stored single Phase 7 response | 6 missing excluded |
| RQ3 revision | initial retrospective vs final recorded | 542 tasks |

The alert convention matters in 9 of 24,860 cells (all Phase-4 ties): binary majority vs alert of
the set. The frozen convention is the per-label set alert; it reproduces Table 4. Informedness for
`gpt-oss:20b` is 0.5064 under this convention and 0.5031 under binary majority; no other anchor
moves.

## Missing/invalid handling

- Phase 4: 0 empty predictions, 0 invalid outputs; 18 error-flagged rows carry `syntax`
  predictions (6 models × 3 indices). RQ2 excludes 3 CUDA-OOM indices; RQ1/RQ3 include the rows.
- Phase 7: 6 missing responses (5 × Mbpp/638, 1 × Mbpp/260); counted separately, not as negatives.
- Revision: 231/236/42 not evaluable because 21 MBPP tasks are absent from the current cache;
  6 dual-agent runs end with empty code. Final labels exist for all runs except the 6 empty ones.
- Pyright warnings: 23 candidates × 20 detectors = 460 cells; effective sample 23 candidates.
