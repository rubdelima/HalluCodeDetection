# RQ2 evidence dossier

Specialized fine-tuning and code-failure detection. Read-only with respect to
the repository: every derived artifact is under
`analysis/rq2_evidence_investigation/`.

**Validated evidence (current):** `RQ2-final-validated-evidence.md`, produced after the
scientific review in `sqj/guia/RQ2-scientific-review-and-corrections.md`.
**Writing handoff:** `RQ2-writing-handoff.md` (validated findings, arguments, tables and figures).
The earlier `rq2-final-investigation-report.md` is superseded where the two differ.

**Scope.** RQ2 asks to what extent specialized fine-tuning improves the
reliability of code-failure detection. Treatment group: the four retained Gemma
4 E4B fine-tunes. Control: the same-family base `google/gemma-4-E4B-it`.
Population: 113 held-out tasks, 1,243 candidates, 900 correct and 343 failing.
Primary unit: candidate (per-label majority of three identical requests).

**Out of scope.** RQ1 general-purpose detectors beyond the base control; RQ3
static tools and feedback (no Pyright or tool-assisted result enters this
dossier); earlier snapshots of the detector file.

## Result in one paragraph

Fine-tuning raises exact label-set agreement from 46.3% to 64.1-78.1% and alert
precision from 0.365 to 0.508-0.656, but lowers alert recall from 0.930 to
0.691-0.810 and raises the missed-failure rate from 7.0% to 19.0-30.9%. Of the
469 decisions corrected by the best variant, 433 remove a false alarm on a
correct program and only 3 detect a failure the base had missed; of its 73
regressions, 60 are failures that the fine-tune clears. Macro-F1 improves at
most from 0.379 to 0.547 and is below the base for one variant. Runtime recall
does not improve (0.139-0.329) and two variants stop emitting `syntax`
altogether. The training design changes the size of the trade: the
weighted-loss variant keeps syntax recall (0.706), the class-balanced variants
lose it. No rationale-only ablation exists, so no gain is attributed to teacher
rationales.

## Files

| Path | Content |
|---|---|
| `provenance/RQ2-data-identity.md` | inputs, conditions, units, scope |
| `reliability/RQ2-reliability.md` | aggregate and per-class metrics, paired transitions |
| `reliability/RQ2-conditions.csv`, `RQ2-per-class.csv`, `RQ2-transitions.json` | tables |
| `risk/RQ2-alert-risk.md`, `RQ2-alert-risk.csv`, `RQ2-paired-uncertainty.json` | differential risk and task-clustered intervals |
| `cases/RQ2-case-analysis.md`, `RQ2-case-registry.csv`, `RQ2-selection-audit.md` | code-level evidence |
| `validation/RQ2-independent-audit.md` | independent recomputation (separate implementation) |
| `audit_metrics/`, `audit_transitions/`, `audit_statistics/` | post-review audits (S1 to S3) |
| `audit_cases/`, `audit_labels/`, `audit_training/` | post-review audits (S4 to S6) |
| `tables/RQ2-*-validated.csv` | validated tables assembled by `scripts/S7_assemble_tables.py` |
| `synthesis/RQ2-claim-ledger-validated.csv` | validated claim ledger |
| `validation/RQ2-discrepancy-log.csv` | 106 checks and the divergences found |
| `synthesis/RQ2-finding-ledger.csv` | claim ledger for drafting |
| `../rq2_writing/RQ2-draft.md` | the RQ2 section drafted from this dossier |
| `../rq2_writing/RQ2-draft-review.md` | traceability and constraint checks for the draft |

## Validation status

The core numbers were recomputed by an independent implementation before
drafting: all four condition rows, all paired transitions, the mechanism counts
and the McNemar values reproduce exactly (106 checks; see the discrepancy log).
Three presentation defects were corrected in the lead artifacts: McNemar
p-values now carry scientific notation instead of rounding to 0, lost detections
are split out of the catch-all regression category (60/73 for the best
variant), and the 3 rows with the off-vocabulary `range` label in one variant
are documented.

## Reproduce

```bash
/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_core.py
/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_risk.py
/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_audit.py
```

No script writes outside this directory.
