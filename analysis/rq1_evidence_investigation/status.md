# Investigation status

Lead agent: root (`lead`). Spec: `sqj/guia/07-RQ1-agentic-investigation-prompt.md`.

## Waves

| Wave | Workstreams | State |
|---|---|---|
| 0 — data identity | A01 provenance/joins, A02 oracle/taxonomy, A03 landscape | completed |
| 1 — independent computation | A04 detector metrics, A05 alert risk, A06 consensus, A08 self-detection | completed |
| 1b — qualitative | A07 case investigation (7 cases + contrast) | completed |
| 2 — adversarial audit | A09 independent metric/statistical audit (+ A07 verification) | completed |
| 3 — synthesis | A10 finding ledger, argument map, visual plan | completed |
| Lead | final report, unresolved questions, methods/denominators | completed |

All ten workstreams completed. Final deliverables:
`rq1-final-investigation-report.md`, `rq1-unresolved-questions.md`,
`rq1-methods-and-denominators.md`. A09 reproduced 5,500/5,500 A04 values and
verified the 7 A07 cases against the raw records. No repository file outside
this directory was modified; bytecode caches created during analysis were
removed.

## Wave 0 results (verified)

- A01: split order reproduced exactly (12,078/2,772/3,729); 0 invalid JSON,
  0 missing or duplicate judgments, 13 contradictions; canonical tables written
  (`provenance/canonical_rq1_rows.csv`, `canonical_rq1_candidates.csv`).
- A02: reference labels verified; `correct` exclusive; 0 unknown subtypes;
  syntax split into grammar 68 / contract-recoverable 16 / empty 6 (corpus),
  14 / 3 / 0 among test candidates; runtime into exception 333 / timeout 65
  (corpus) and 62 / 17 (test candidates); 32 reference anomalies counted, none
  in the held-out split except 3 parser-recoverable syntax candidates.
- A03: test cohort 1,243 candidates, 900 correct (72.41%), 343 failing
  (27.59%); always-correct exact-set baseline 72.41% with macro-F1 0.21;
  failures concentrate (42 tasks fail for all 11 generators; top 83 tasks hold
  half of them).
- Lead: `DETECTOR-MANIFEST.csv` frozen (20 detectors), decisions D1-D5 recorded
  in `provenance/LEAD-DECISIONS.md`.

## Decisions taken by the lead

- MiMo condition is `mimo-v2.6-flash`; V2.5 is excluded from every analysis.
- `analysis/rq1_evidence_investigation/` is the only writable location.
- RQ1 scope: general-purpose detectors (16 of 20 conditions). The four
  fine-tuned detectors are analysed only as RQ2 context and must be labelled.
- Tool-assisted Phase 7 data (22,374 local rows) belongs to RQ3 and is not used
  for RQ1 detection metrics.
- Row-level unit (3,729, rationales duplicated) vs candidate-level unit (1,243)
  is adjudicated by A09 and reported in the methods file.

## Provenance of this directory

Created 2026-11-24 by the lead agent. No repository file outside this directory
was modified.
