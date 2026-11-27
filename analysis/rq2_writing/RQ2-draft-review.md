# RQ2 draft review note

**Draft:** `RQ2-draft.md` (1,900 words, four subsubsections).
**Basis:** `analysis/rq2_evidence_investigation/` only. No repository file outside
`analysis/` was read-modified.

## Evidence traceability

| Draft claim | Number | Source |
|---|---|---|
| Exact agreement 575 to 971 of 1,243 | 46.3% to 78.1% | `reliability/RQ2-conditions.csv` |
| Alert precision 0.365 to 0.508-0.656 | 319/875, 248/378, 278/495, 239/518, 237/466 | same |
| Alert recall 0.930 to 0.691-0.810 | 319/343, 248/343, 278/343, 239/343, 237/343 | same |
| False alarms 556 to 130-279 of 900 | 61.8% to 14.4%-31.0% | `risk/RQ2-alert-risk.csv` |
| Missed failures 24 to 65-106 of 343 | 7.0% to 19.0%-30.9% | same |
| 433 clears of 469 corrections; 3 new detections | mechanism split | `reliability/RQ2-transitions.json` |
| 60 lost detections of 73 regressions | mechanism split | same |
| McNemar p = 8.7e-72 | exact two-sided | `reliability/RQ2-conditions.csv` |
| Confidence intervals | task-clustered bootstrap, 113 clusters, 2,000 draws | `risk/RQ2-paired-uncertainty.json` |
| Breadth: 469 corrections over 93 tasks, 11.3% in top five tasks | counts | `provenance/RQ2-candidate-ids.json` + task map |
| Six cases and their labels | case ids RQ2-C01 to C06 | `cases/RQ2-case-registry.csv` |
| Replica unanimity 6,215 cells | counts | `cases/RQ2-case-analysis.md` |

## Constraint checks

- **No RQ1 duplication:** the section uses the base model only as a control and
  does not re-argue the reliability of the general detector roster. One sentence
  refers to replica stability "unlike several local detectors in the broader
  evaluation" without restating RQ1 findings.
- **No RQ3 material:** no Pyright, static tool, or feedback result appears. The
  closing sentence explicitly defers static analysis to a separate section.
- **No rationale attribution:** the draft states twice that all variants trained
  on label plus rationale data, that no rationale-only ablation exists, and that
  the effect belongs to the bundled training procedure.
- **Unit discipline:** candidate level (1,243) throughout; row unit is not used.
- **Style:** no em or en dashes; no repository paths; one performance table and
  one case table; claims precede evidence; every percentage has numerator and
  denominator.

## Residual risks

- The four variants are not replications, so between-design comparisons are
  descriptive; the draft says so.
- Case RQ2-C03's functional label rests on two genuine base-input failures; one
  stored evidence line is a Phase-1 harness artifact, documented in the case
  packet.
- ProseQA audit: 4/100, grade A (3 flags, all in the RQ question, the opening
  thesis sentence and the case-summary sentence; numbers were added to the
  surrounding sentences).
