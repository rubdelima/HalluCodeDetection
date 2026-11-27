# Cross-section factual conflicts in the current 18-page paper

Each row is a factual conflict or wording error, not a style preference. No replacement prose is
provided. Line anchors refer to the current files (2026-11-25).

| ID | Conflict | Anchor | Evidence | Status |
|---|---|---|---|---|
| X1 | Methodology says the detector receives "the normalized candidate code"; the Threats section says the detector read raw generations. The code shows both Phase 4 and Phase 7 pass raw stored responses. | `02_methodology.tex:107` vs `08_threats_to_validity.tex:19` | `src/evaluations/run.py:109` (`sample.generated_code`); `src/phase7/run.py:93` (`sample.base.code`); `src/models/base.py:99-105` (no normalization on generation) | **OPEN** (methodology wrong) |
| X2 | Setup says "All inference used a temperature of 0.0"; the reported corpus was generated at 1.0, and hosted Phase-1 baselines used 1.0. | `03_experimental_setup.tex:5,71` | `config.yaml:134-139` comment; `config_phase1_opencode_baselines.yaml:17`; `dataset_base.json` mtime 2026-09-08; T=0.0 re-execution is a separate directory not joined by SHA to Phase 4/7 | **OPEN** (overbroad claim) |
| X3 | Model roster and citation say MiMo V2.5 (310B); the RQ1 table uses MiMo V2.6 Flash. Detection rows use `mimo-v2.6-flash`; hosted revision and Phase-1 baseline use `mimo-v2.5`. | `03_experimental_setup.tex:62,83`; `refs.bib:298-303` vs `04_results_rq1.tex:80,142` | `evaluation_results.jsonl` model_id; `phase7*/`; `phase6/generation_with_tools.jsonl`; `phase1_opencode_baselines/` | **OPEN** (correction required; hosted cohort conflict) |
| X4 | The manuscript says the 17/17 row is a "recorded raw-input compile signal". The recorded Phase 5 file was produced by the 2026-09-20 pre-fix normalizer; the current normalizer compiles the contract candidate. | `06_results_rq3.tex:20` | `phase5/static_analysis_results.jsonl` (Mbpp/638 line-21 SyntaxError); `phase5_raw_original/`; `phase1_temp0/ollama/phase5/` (compiles); `A-pipeline-syntax.md` | **OPEN** (wording; row numeric) |
| X5 | Methods describe exact McNemar + Holm for the revision protocol; the Results report initial-to-final bootstrap intervals, and the stored McNemar/Holm file compares Phase 6 final to Phase 1 original for two hosted models. | `02_methodology.tex:156-166` vs `06_results_rq3.tex:145-155` | `artifacts/statistics/rq4_phase6_generation_comparisons.csv` (2 rows, 563 tasks, `mimo-v2.5`); no McNemar output for 5,962/5,957/1,084 cohorts | **OPEN** (scope mismatch) |
| X6 | Author metadata placeholders. | `main.tex:41-42` | literal `corresponding.author@example.com`, `Department/Institution/City/Country` | **OPEN** (author) |
| X7 | Statements and Declarations absent; data availability mandatory. | `main.tex:72-75`; `sections/10_statements_declarations.tex` | commented input; TODO scaffold only | **OPEN** (author) |
| X8 | Parameter count 310B is not supported by the official V2.6 card (309B total / 15B activated). | `03_experimental_setup.tex:62` | `https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL` (accessed 2026-11-25) | **OPEN** (metadata) |

## Non-conflicts checked

- RQ1/RQ2 baseline: 900/1,243 (72.41%), always-Correct macro-F1 0.210, 575→971 Best exact — match
  the validated RQ1/RQ2 dossiers.
- RQ3 feedback: 24,860 attempted, 24,835 valid, 19 ties, 6 missing; 1,631 corrected, 1,896
  regressed, -1.07 pp; 170/333 and 1/136, 9/83 cells — match the RQ3 final verification.
- RQ3 revision: 5,962/5,957/1,084 evaluable, 542 tasks, 472/255, +3.64 pp (2.55–4.81) — match.
- Abstract 199 words, 6 keywords, decimal headings — compliant.

## Impact summary

X1, X2, X4, X5 are wording/description mismatches with preserved evidence; they do not change any
number. X3 is an identity conflict with a hidden cohort (hosted revision uses V2.5). X6, X7 and the
310B figure are administrative/metadata gaps. No manuscript file was edited.
