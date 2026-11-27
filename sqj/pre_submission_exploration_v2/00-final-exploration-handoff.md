# 00 — Final exploration handoff

## 1. Executive evidence summary (max 250 words)

The current 18-page manuscript's quantitative core is reproducible: RQ1/RQ2/RQ3 numbers match the
validated dossiers, including 900/1,243 correct, 24,835 valid feedback pairs, and 5,962/5,957/1,084
evaluable revision runs. Four description defects remain. The detector actually read raw stored
responses, so `02_methodology.tex:107` is wrong and `08_threats_to_validity.tex:19` is right. The
reported corpus was generated at temperature 1.0 while detector judgments used 0.0; the sentence
"All inference used 0.0" is overbroad. The 17/17 compilation row is a recorded pre-fix normalized
signal, not a raw-text signal. The methods sentence on McNemar/Holm for revision does not match the
reported initial-to-final bootstrap; the stored McNemar table compares Phase 6 final to Phase 1
original for two hosted models. MiMo identity is split: detection uses `mimo-v2.6-flash`, but the
hosted revision cohort and Phase-1 baseline use `mimo-v2.5`, and the roster/citation still say V2.5.
The mandatory Statements and Declarations, data-availability statement, affiliation and e-mail are
absent. No manuscript file was changed and no inference, test or submission was performed. Verdict:
evidence is sufficient for a later writing pass, with author decisions and administrative items
queued.

## 2. Author decisions preserved

| Decision | Status | Verification |
|---|---|---|
| AD-1 normalization as compatibility mechanism | AUTHOR_DECIDED | implementation confirms extraction-only parsing; no logic repair found in the current parser |
| AD-2 comparative evaluations at 0.0 | AUTHOR_DECIDED | true for detector/judge/feedback/revision; false for candidate generation (1.0); stage distinction still to be written |
| AD-3 only MiMo V2.6 Flash in the manuscript | AUTHOR_DECIDED | detection rows confirm V2.6; hosted revision/baseline rows are V2.5 and must not be relabeled |
| AD-4 outcomes frozen | AUTHOR_DECIDED | no inference, relabeling or new test executed |

## 3. B1 — Representation and Syntax/compilation findings

- Raw response field: `dataset_base.json:code`, assigned from `handler.generate_code` without
  normalization (`build.py:222-232`, `base.py:99-105`).
- Phase 4 detector: raw (`run.py:109`). Phase 7 detector: raw (`phase7/run.py:93`). Oracle:
  normalized (`classify.py:66`). Phase 7 tools: normalized (`feedback.py:47`). Phase 5 file:
  pre-fix normalized signal from 2026-09-20 (`static_analysis/run.py:69`; version evidence in
  `phase5/`, `phase5_raw_original/`, `phase1_temp0/ollama/phase5/`).
- 17 Syntax candidates: 15 grammar, 1 no-usable-code (Mbpp/249), 1 contract-recoverable
  (Mbpp/638); all 17 have raw compile failure; current normalized compilation passes only Mbpp/638.
- 17/17 row: recorded signal, correct numerically; not independent validation of grammar detection;
  not a raw-input signal.
- Two MiMo cells: extraction-version drift, 2 of 24,835 pairs; no retained claim depends on them.
- Ledger: `A-syntax-record-ledger.csv`; details: `A-pipeline-syntax.md`.

## 4. B2 — Temperature by experiment stage

| Stage | Value | Evidence |
|---|---|---|
| Main corpus generation (6,193) | 1.0 | `dataset_base.json`; `config.yaml:134-139` comment; `SYNC_2026-11-24.md` |
| Hosted Phase-1 baseline generation | 1.0 | `config_phase1_opencode_baselines.yaml:17` |
| T=0.0 re-execution (6,193 + 1,126) | 0.0 | `config_phase1_temp0_*.yaml`; files 2026-11-24 |
| Teacher rationales | 0.0 | `dataset_building.judge_temperature` |
| Phase 4 detector (all 20) | 0.0 | `evaluation.model_temperature`; default 0.0 |
| Phase 7 feedback detector | 0.0 | `phase7.model_temperature` |
| Phase 6 generation and review | 0.0 | `phase6.generation_temperature`, `review_temperature` |

The reported Phase 4/7 results join `dataset_base.json` (T=1.0 corpus) by SHA; the T=0.0 corpus is
not their source. Per-row temperature is `NOT_RECORDED`; inference is from config/defaults.

## 5. B3 — MiMo V2.6 Flash identity and obsolete-name inventory

- Detection rows: `model_id=mimo-v2.6-flash`, 3,729 per detector (Phase 4) and 1,243 (Phase 7).
- Hosted revision and Phase-1 baseline: `mimo-v2.5`, 563 rows each.
- Obsolete manuscript locations: `03_experimental_setup.tex:62,83` and `refs.bib:298-303`
  (`C-obsolete-identifier-locations.csv`).
- Parameter count: manuscript 310B; official card 309B total / 15B activated → unverified.
- Endpoint status: `ENDPOINT_CONFIRMED_BY_RESULT_ROW`, not alias-level HTTP proof.
- Hidden cohort: hosted revision runs are V2.5; naming them V2.6 would be false.

## 6. Statistical outputs: found, missing or mismatched

- Revision McNemar/Holm: output exists only for Phase 6 final vs Phase 1 original (2 hosted models,
  563 tasks) — `CONFLICTING_OUTPUT` relative to the reported initial-to-final cohorts.
- Feedback permutation/Holm exists for 2 hosted models × 16 metrics — different cohort.
- Specialization and RQ1 pairwise tests exist; RQ2 CI reported in the manuscript matches.
- Stored statistics inputs are stale for `evaluation_results.jsonl` and hosted Phase 7 (hash
  mismatch); they cannot be cited for current judgments without regeneration, which this phase
  forbids.
- Reported RQ3 revision CIs (bootstrap, 542 tasks) are consistent with the validated RQ3 dossier.

## 7. SQJ requirements and author-owned declarations

- Required: abstract 150–250 (199 ✓), 4–6 keywords (6 ✓), decimal headings (✓), statements and
  declarations (missing), data availability (missing), editable source (present), corresponding
  e-mail/affiliation (placeholders), ORCID (absent), AI use documented in Methods (present).
- Single-blind review; `iicol` and page limit are `NOT_SPECIFIED` by the retrieved guidelines.
- Author queue: affiliation/e-mail/ORCID, competing interests, funding, contributions, data
  availability, ethics/consent, editorial AI disclosure, deadline confirmation, layout/page target.
- Access date 2026-11-25; exact passages in `E-sqj-compliance.md`.

## 8. Other factual conflicts affecting the current 18-page paper

X1 normalized vs raw (`02:107`), X2 global 0.0 (`03:5,71`), X3 MiMo V2.5 vs V2.6
(`03:62,83` vs `04:80`), X4 "raw-input" compile wording (`06:20`), X5 McNemar/Holm scope
(`02:164` vs `06:145-155`), X6 metadata placeholders, X7 declarations absent, X8 310B. All are in
`04-cross-section-factual-conflicts.md`; no number changes.

## 9. Evidence-backed issues to hand to the later writer

| File | Anchor | Issue | Evidence |
|---|---|---|---|
| `sections/02_methodology.tex` | 107 | detector input called normalized | `run.py:109`, `phase7/run.py:93` |
| `sections/03_experimental_setup.tex` | 5, 71 | global 0.0 claim | corpus T=1.0; judgments T=0.0 |
| `sections/03_experimental_setup.tex` | 62, 83 | MiMo V2.5 and 310B | V2.6 rows; official card 309B |
| `sections/06_results_rq3.tex` | 20 | "raw-input" compile signal | Phase 5 pre-fix artifact |
| `sections/02_methodology.tex` | 156–166 | McNemar/Holm for revision | stored table different cohort |
| `main.tex` | 41–42, 72–75 | metadata and declarations | placeholders; scaffold only |
| `refs.bib` | 298–303 | V2.5 entry | V2.6 card/report |

No replacement text is provided; these are facts and anchors for the writing phase.

## 10. Unresolved questions and access limitations

See `03-unresolved-author-questions.md`. Scientific: hosted revision cohort attribution; MiMo
parameter count; revision statistics wording. Administrative: all declarations and author metadata.
Access: no HTTP alias log; no per-request temperature; journal text via proxy; no submission portal
inspection.

## 11. Read-only and no-new-inference certification

No model inference, generation, fine-tuning, benchmark execution, compiler/Pyright rerun,
statistical test, `.tex`/`.bib`/figure/data edit, PDF rebuild or submission occurred. New files were
written only in `sqj/pre_submission_exploration_v2/`. Activity detail: `05-read-only-activity-log.md`.

## 12. Exploration completion verdict

**`EVIDENCE_COMPLETE_WITH_AUTHOR_QUESTIONS`.** Scientific facts needed for the writing pass are
traced to code, frozen outputs and hashes; remaining items are author decisions and mandatory
administrative declarations. This verdict authorizes human review only; it does not authorize
manuscript edits, submission or a "ready-to-publish" statement.
