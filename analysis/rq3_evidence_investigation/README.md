# RQ3 evidence investigation

RQ3: *How do static-analysis tools complement SLM-based failure detection, and how does their
feedback affect automated code validation?*

Three settings are kept separate: (1) standalone compilation/Pyright validity, (2) the same
detector's classification with and without compiler/Pyright text, (3) iterative code revision with
static feedback. No manuscript file was edited and no model inference or training was run;
initial revision code was evaluated with the study's existing EvalPlus harness as a derived
measurement.

## Read in this order

1. `rq3-final-investigation-report.md` — full evidence dossier.
2. `rq3-writing-handoff.md` — validated findings, arguments, tables and figures.
3. `rq3-unresolved-questions.md` — blockers and decisions.
4. `DATA_DICTIONARY.md` — units, statuses and definitions.

## Directories

| Path | Content |
|---|---|
| `provenance/` | manifest, cohorts, roster, matching audit, file fingerprints |
| `static/` | compile/Pyright metrics, diagnostic mapping, tool exceptions, subtype caveat |
| `complementarity/` | SLM/tool coverage intersections and OR/AND combinations |
| `feedback/` | paired Phase 4 vs Phase 7 metrics, exact and alert transitions, conditional tables |
| `taxonomy/` | grammar/contract and exception/timeout strata, multilabel crosswalk |
| `revision/` | initial/final transitions, per-model outcomes, cycles, stop decisions, trajectories |
| `cases/` | 10 audited cases and evidence files |
| `validation/` | independent recomputation, crosschecks, bootstraps, discrepancies |
| `tables/` | validated summary tables |
| `synthesis/` | claim ledger |
| `scripts/` | E01 to E10 reproducible scripts |

Orchestration note: a parallel subagent fan-out was attempted and failed before producing any
artifact; following the guide's fallback, the ten workstreams were executed sequentially with
separate scripts, and core metrics were recomputed independently in `validation/`.
