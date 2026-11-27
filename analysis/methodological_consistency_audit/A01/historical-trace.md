# A01 — Historical trace of Direct/Agentic/Hosted and cycle labels

## Code chronology (git, read-only)

| Commit | Date | Change relevant to this audit |
|---|---|---|
| `cd92540` "create phases 6 and ..." | 2026-09-15 08:26 | Phase 6 created with a generate → tool-check → review → revise loop (already a revision protocol, not one-shot). |
| `c3d93ba` "finish phase 6 and 7" | 2026-09-18 18:13 | Introduced `interaction_mode` (`direct`/`agentic`), developer/analyzer handlers, `config_phase6_agentic_local.yaml`; added the `review_thoughts`/`critique` fields. |
| `3f24828` | 2026-11-24 | Extraction/taxonomy changes; no Phase 6 mode change. |

`git show cd92540:src/phase6/run.py` already contains `for round_number in range(1, max_rounds+1)`,
`review_generated_code`, `submit/revise` and full-code replacement. Therefore **`direct` was never a
one-shot generator in Phase 6**. The one-shot baseline is Phase 1.

## Defaults and cohort definitions

- `src/constants/phase6.py` defaults `interaction_mode="direct"` and `max_rounds=5`.
- The hosted config (`config.yaml:281-293`) has no `interaction_mode`, so the hosted cohort ran the
  **direct** code path on two API models. It is a model/backend cohort, not a distinct protocol.
- `config_phase6_agentic_local.yaml` sets `interaction_mode: agentic` and a separate results dir.
- The archived directory name `phase6_local_tools_legacy_direct` appears in the data tree; the
  "legacy_direct" suffix is an archive label, not a code mode.

## Where the three-cohort language enters the record

- Guide 12 (final verification, V05) is the first supplied document that enumerates the three
  cohorts with counts (`6193/6193/1126`, `5962/5957/1084`). It treats them as separate analysis
  populations.
- Guide 13 repeats the counts and warns at line 218 not to write "agentic is conclusively better"
  and at line 284 not to compare direct/agentic/hosted "as if they were controlled interventions".
- The current manuscript (`06_results_rq3.tex:115-155`) reports all three under a table captioned
  "Iterative revision by protocol" and describes hosted as "two models". It does not claim that
  agentic is superior.
- The author's recollection supplied with this audit ("direct = one generation, no revision")
  matches **Phase 1**, not the archived Phase 6 `direct`. The manuscript does not claim a one-shot
  direct protocol; the disagreement is between the author's recollection and the code/records.

## Earliest traceable evidence

The earliest code evidence is `cd92540` (2026-09-15), which already implements the review/revise
loop. The earliest document evidence for the three-cohort labels is Guide 12; the term "hosted"
as a strategy is not present in code, only as a data directory (`phase6/`) and as an analysis cohort
label. No source was found that historically defined `direct` as one-shot generation.
