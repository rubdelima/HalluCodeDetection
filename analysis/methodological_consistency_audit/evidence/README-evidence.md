# Portable evidence guide

This folder lets an external reviewer check the P0/P1 findings without the repository.

| Path | What it proves |
|---|---|
| `phase6/run_py_200_300.txt` | the exact Phase 6 loop: direct review/revise, agentic analyzer/developer, cap break before review |
| `phase6/phase6_config_defaults.txt` | `interaction_mode` default is `direct`; `max_rounds=5` |
| `phase6/hosted_config.txt` | hosted Phase 6 config has no `interaction_mode` |
| `phase6/agentic_config.txt` | agentic config sets `interaction_mode: agentic` |
| `phase6/cohort-flow.csv` | 6,193/6,193/1,126 attempted; 231/236/42 non-evaluable; 5,962/5,957/1,084 |
| `phase6/cycle-stats.csv` | cycle histograms and means |
| `phase6/trajectory-excerpts.json` | six real runs with decisions, tool flags, diffs |
| `phase6/empty_final_rows.json` | six agentic empty-final rows |
| `oracle/classify_match_excerpt.txt` | local oracle `_match`; no set-equality branch |
| `oracle/missing_tasks.txt` | 21 tasks absent from the current cache |
| `oracle/format_failures.json` | 20 rows / 2 test labels depending on pre-fix extraction |
| `statistics/analysis_metadata.json` | statistics run date/commit and input hashes |
| `statistics/rq4_phase6_generation_comparisons.csv` | stored McNemar/Holm = Phase6 vs Phase1, 2 hosted |
| `manuscript/manuscript-anchors.txt` | exact current sentences quoted in the findings |
| `guides/prior-guide-quotes.txt` | Guide 12/13 cohort and comparison warnings |

Hashes of all audited sources: `source-hashes.csv` in this folder (copy of the baseline manifest).
Verify a file with `sha256sum`; prefixes are 16 hex characters.
