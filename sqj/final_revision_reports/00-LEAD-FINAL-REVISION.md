# 00 — Lead final revision report

**Date:** 2026-11-25.
**Guide:** `sqj/guia/20-final-evidence-grounded-manuscript-revision-guide.md`.
**Evidence package:** `sqj/pre_submission_exploration_v2/`; ZIP SHA-256
`f28e8e43de5484292e8eea8aa79e3230bbb7cdbbc51fe5ba0c1e43f18ee50f92`, matching
`MANIFEST.sha256`.
**Final status:** `BLOCKED_AUTHOR_INPUT`.

## Baseline and final

| Item | Baseline | Final |
|---|---:|---:|
| PDF pages, same `iicol` geometry | 18 | 18 |
| Overfull boxes | 0 | 0 |
| Undefined references/citations | 0 | 0 |
| Bibliography entries | 37 | 37 |
| Abstract words | 199 | 199 |

The final PDF is 18 pages including references but **excluding** the mandatory
Statements and Declarations, which remain commented out. No template geometry,
font, margin or column setting was changed.

## Files changed

| File | Change | Evidence |
|---|---|---|
| `sections/02_methodology.tex` | Detector input corrected from normalized code to raw stored response; oracle now explicitly evaluates the recovered candidate; McNemar/Holm revision claim removed and replaced by the task-clustered bootstrap. | `A-pipeline-syntax.md`, `D-statistical-evidence.md` |
| `sections/03_experimental_setup.tex` | Stage-specific temperature; MiMo V2.6 Flash with 309B; hosted roles changed to detection comparators; operational SLM definition added. | `B-temperature-provenance.md`, `C-model-identity.md` |
| `sections/06_results_rq3.tex` | 17/17 row scoped to the archived Phase 5 signal on the historical extraction; Hosted revision row and all hosted revision prose removed; Direct/Agentic retained. | `A-pipeline-syntax.md`, `C-model-identity.md`, `D-statistical-evidence.md` |
| `sections/08_threats_to_validity.tex` | Raw stored response versus recovered oracle candidate aligned with Methods. | `A-pipeline-syntax.md` |
| `sections/00_introduction.tex` | Plural revision protocols, no promise of three published cohorts. | `C-model-identity.md` |
| `refs.bib` | Replaced the V2.5 entry with the verified V2.6 Flash model card. | Official card, accessed 2026-11-25 |

`04_results_rq1.tex`, `05_results_rq2.tex`, `09_conclusion.tex`, `main.tex`
and all figures were left unchanged in this pass.

## Resolved factual issues

- **X1 detector input:** raw stored response, not normalized code; the oracle
  evaluates the recovered candidate. Methods and Threats now agree.
- **X2 temperature:** candidate acquisition 1.0; teacher, detector, feedback
  and revision 0.0. The overbroad "all inference used 0.0" is gone.
- **X3 MiMo identity:** V2.6 Flash only, 309B total, detection comparator. The
  V2.5 bibliography entry is removed.
- **X4 compilation scope:** 17/17 is the archived Phase 5 signal on the
  historical extraction, not independent validation of all Syntax subtypes.
- **X5 revision statistics:** McNemar/Holm removed; initial-to-final results
  use task-clustered percentile bootstrap intervals.
- **X8 parameter count:** 310B replaced by the official 309B total.

## Scope decision

The combined Hosted revision cohort is excluded from the published manuscript.
Its runs used the older endpoint and cannot be presented as V2.6. Direct and
Agentic rows remain unchanged, including their evaluable counts, corrections,
regressions and bootstrap intervals. This is an exclusion of out-of-scope
results, not a relabeling or recomputation.

## Unresolved / author input

- Full author list, affiliations, corresponding e-mail and ORCID.
- Competing interests, funding, contributions, ethics/consent, and
  data-availability statement.
- Re-enable the Statements and Declarations input only after those facts are
  confirmed. The final PDF does not yet contain them, so submission readiness
  is not claimed.
- The two-column `iicol` mode and the 18-page target are the author's current
  layout choice; the journal instructions retrieved do not impose a page limit.

See `04-AUTHOR-DECISIONS-AND-DECLARATIONS.md`.
