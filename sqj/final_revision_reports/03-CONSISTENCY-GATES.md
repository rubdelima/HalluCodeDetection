# 03 — Consistency gates

## Stage inputs and representations

| Stage | Input | Evidence |
|---|---|---|
| Main corpus storage | Raw response in `dataset_base.json:code` | `A-pipeline-syntax.md` §A.1 |
| Phase 4 detector | Raw stored response, `sample.generated_code` | `src/evaluations/run.py:109` |
| Phase 7 detector | Raw stored response, `sample.base.code` | `src/phase7/run.py:93` |
| Execution oracle | Candidate recovered by extraction and normalization | `src/evaluations/classify.py:66` |
| Phase 7 compilation and Pyright | Normalized candidate via `build_candidate_code` | `src/phase7/feedback.py:47` |
| Archived Phase 5 compilation | Earlier extraction implementation dated 2026-09-20 | `A-pipeline-syntax.md` §§A.1-A.4 |

**Gate result:** PASS. Methods says raw stored response; the oracle evaluates
the recovered candidate; Threats states the representational consequence once.

## Temperature by stage

| Stage | Value |
|---|---|
| Main candidate acquisition (6,193) | 1.0 |
| Teacher rationales | 0.0 |
| Phase 4 detector, all 20 conditions | 0.0 |
| Phase 7 feedback detector | 0.0 |
| Phase 6 generation and review | 0.0 |

**Gate result:** PASS. Setup says candidate acquisition 1.0 and comparison
stages 0.0. No global "all inference 0.0" sentence remains. The separate T=0.0
re-execution corpus is not mentioned and is not used for the reported numbers.

## Compilation and Syntax

- 17 held-out Syntax: 15 grammar, 1 no-usable-code (`Mbpp/249`), 1
  contract-recoverable (`Mbpp/638`).
- Archived Phase 5 signal flags 17/17 with 0 false alerts; produced by the
  earlier extraction implementation.
- Current normalization compiles `Mbpp/638`.
- The manuscript calls it the **archived Phase 5 compilation signal**, not a
  raw-input signal and not independent validation of all Syntax subtypes.

**Gate result:** PASS. The row is labeled "Archived compile vs Syntax" and the
caption states the historical extraction.

## MiMo identity

- Retained Phase 4/7 detection rows: `mimo-v2.6-flash`, 3,729 Phase 4 lines,
  1,243 Phase 7 candidates, RQ1 exact 877/1,243.
- Roster: MiMo V2.6 Flash, 309B total, detection comparator.
- Bibliography: `xiaomimimo2026mimov26flash`, official V2.6 Flash RL model card.
- Hosted revision and hosted Phase-1 baseline used `mimo-v2.5` and are excluded
  from the published revision results.
- No active V2.5 name, number or citation remains.

**Gate result:** PASS.

## Cohorts and units

- RQ1/RQ2: 113 tasks, 1,243 candidates, 900 Correct, 343 failing.
- RQ3 feedback: 24,835 valid detector-candidate pairs of 24,860 attempted;
  1,631 corrected, 1,896 regressed.
- RQ3 revision: Direct 5,962 and Agentic 5,957 evaluable runs over 542 tasks;
  Hosted revision excluded.
- Offline combinations: means over 20 detector conditions, not pooled programs.

**Gate result:** PASS. "Three protocols" and hosted revision claims are gone.

## Statistical procedure

- Specialization and feedback use task-clustered paired procedures.
- Revision reports initial-to-final transitions with task-clustered percentile
  bootstrap intervals over 542 tasks.
- The McNemar/Holm sentence is removed. No p-value or adjusted inference is
  attached to the published revision comparison.

**Gate result:** PASS.

## Journal compliance

| Item | Status |
|---|---|
| Abstract 150-250 words | PASS, 199 words |
| Five structured labels | PASS |
| 4-6 keywords | PASS, six approved |
| No citations in Abstract/Conclusion | PASS |
| Decimal headings, at most three levels | PASS |
| No em dash or `\texttt` in prose | PASS |
| Editable `.tex`/`.bib`/figures | PASS |
| Author metadata | **BLOCKED_AUTHOR_INPUT** |
| Statements and Declarations | **BLOCKED_AUTHOR_INPUT** |
| Data Availability Statement | **BLOCKED_AUTHOR_INPUT** |

## Floats and references

- Tables 1-9 and Figures 1-2 are referenced in prose; no orphan floats.
- No dangling labels, references or citations; 37 bibliography entries, all
  cited and present.
- The archived compilation row and revision table carry their unit/cohort
  qualifications in the captions.

**Gate result:** PASS for scientific consistency; administrative gates remain
blocked.
