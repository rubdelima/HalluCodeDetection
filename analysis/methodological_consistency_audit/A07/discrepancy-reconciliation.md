# A07 — Discrepancy reconciliation with prior reports

| Prior statement | Source | This audit | Reconciliation |
|---|---|---|---|
| "Direct and agentic cover 11 local models with 6,193 attempts each; hosted 1,126" | Guide 12 V05; manuscript 06 | Confirmed | Counts correct |
| "5,957 agentic evaluable" | Guide 12; manuscript | Confirmed; 5,957 = 5,962 − 5, not − 6, because one missing-final row is also a missing-task row | Prior reports did not explain the overlap; no numeric error |
| "Six agentic missing final outputs" | Guide 12 text | Confirmed: 6 rows, all muse-glimmer, 5 rounds, empty code; guard missing in agentic branch | New mechanism; exclusion correct |
| "All protocols cover 542 tasks" | manuscript 06:126 | The **paired analysis** covers 542; the runs cover 563. 21 tasks are absent from the current cache, not from the experiment | Scope wording needs correction |
| "21 MBPP tasks absent from the cached release" | manuscript | True for the current cache; Phase 7 processed Mbpp/249, so the cache changed after the run | Reanalysis limitation, not run-time exclusion |
| "Direct is one-shot" (author recollection) | author prompt to this audit | False for Phase 6 direct; true for Phase 1 | Report disagreement; manuscript does not claim one-shot |
| "Hosted is a distinct protocol" | table caption | False; hosted uses the direct code path on API models | Construct ambiguity |
| "Initial labels are stored" (implicit) | RQ3 reports | False; derived by E07 re-execution | Provenance gap |
| "McNemar/Holm for revision" | manuscript 02:164 | Stored table is Phase 6 vs Phase 1 (2 hosted models); reported analysis is bootstrap | Statistical scope mismatch |
| "17/17 raw-input compile signal" | manuscript 06:20 | Recorded signal is pre-fix normalized; current normalizer compiles one contract candidate | Wording; row numeric |
| "Pre-submission audit: evidence complete with author questions" | prior ZIP | Consistent on A–E; this audit adds A01/A02 findings not covered there | Prior verdict remains valid for its scope; new P1s are revision-provenance issues |

## What remains unreconciled

- No source establishes the historical extraction version per Phase 6 run.
- No source stores initial labels; the derived file is the only evidence.
- No source explains why the hosted config lacks `interaction_mode` while being called a protocol.
- No source establishes the official MBPP set-equivalence semantics for Mbpp/249.
