# FACT CHECK BLOCKERS

These issues were preserved, not harmonized by guesswork. They require source evidence or author input before submission.

| ID | Issue | Locations | Status |
|---|---|---|---|
| B1 | Methods says compilation is deterministic for the **normalized source**; Threats says the detector read **raw generations** and the oracle scored normalized code; RQ3 says the **recorded raw-input** compile signal. These may be different stages, but the text does not distinguish them. | `sections/02_methodology.tex:146`; `sections/08_threats_to_validity.tex:19`; `sections/06_results_rq3.tex:20` | **OPEN** |
| B2 | Setup states inference temperature 0.0 throughout; the detection corpus was generated at 1.0. The manuscript does not say which stage used which value. | `sections/03_experimental_setup.tex:71` and the header comment at line 5 | **OPEN** |
| B3 | Hosted MiMo appears as V2.5 in the model roster and as V2.6 Flash in RQ1. This may be version drift or a naming mismatch. | `sections/03_experimental_setup.tex:62,83`; `sections/04_results_rq1.tex:80,142` | **OPEN** |
| B4 | Author metadata are placeholders: corresponding e-mail and affiliation. | `main.tex:41-42` | **OPEN** |
| B5 | Statements and Declarations are not included; the input is commented out. The 18-page count excludes them. | `main.tex:75`; `sections/10_statements_declarations.tex` | **OPEN** |
| B6 | The two-cell MiMo pipeline anomaly was cut from RQ3; the evidence remains only in `V02-pipeline-differences.csv`. No prose claim depends on it. | `analysis/rq3_evidence_investigation/final_verification/tables/V02-pipeline-differences.csv` | **DEFERRED** |
| B7 | The RQ3 feedback figure carries a font-descriptor warning in `pdffonts` but renders correctly. Not a factual claim. | `sqj/figures/rq3-feedback-transitions.pdf` | **NOTE** |

## What was not changed

- No numeric value, denominator, confidence interval, model name, label definition, table cell or citation was altered to resolve a blocker.
- No causal attribution was added for specialization, static feedback or revision.
- No supplement was invented; removed displays were not described as moved.
- The two-column `iicol` class option was already present at task start and was not changed here; the page-count comparison is not like-for-like with the single-column baseline.
