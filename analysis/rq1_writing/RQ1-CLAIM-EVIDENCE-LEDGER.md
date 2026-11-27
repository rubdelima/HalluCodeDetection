# RQ1 CLAIM-EVIDENCE LEDGER

**Owner:** W07 (integration). **Date:** 2026-11-24.
**Manuscript location:** `sqj/sections/04_results_rq1.tex` (subsection `sec:rq1`).
**Unit of analysis:** the candidate. Three identical requests per candidate and
detector are collapsed per label: a label is kept when at least two of the three
replicas carry it. Primary roster: 14 general-purpose SLMs (11 local Ollama
configurations plus 3 Hugging Face Gemma base checkpoints). The 2 hosted models
are comparators and never enter a 14-SLM count. The 4 fine-tuned detectors are
outside RQ1.

**Verification.** Every count below is recomputed from the frozen canonical
records by `analysis/rq1_writing/plots/make_rq1_figures.py` (which aborts on any
drift) and `analysis/rq1_writing/plots/check_rq1_claims.py`. Source paths are
relative to `analysis/rq1_evidence_investigation/`.

| # | Claim in the manuscript | Numerator | Denominator | Source (file, column, filter) | Unit | Case |
|---|---|---:|---:|---|---|---|
| L1 | The cohort is 113 tasks and 1,243 candidates, three replicas each | 1,243 | 3,729 requests per detector | `provenance/canonical_rq1_candidates.csv`, `candidate_key`; `provenance/canonical_rq1_rows.csv`, `rationale_index` | candidate / request | na |
| L2 | 900 candidates carry exactly Correct and 343 carry a failure | 900 / 343 | 1,243 | `provenance/canonical_rq1_candidates.csv`, `reference_labels`, `is_reference_correct` | candidate | na |
| L3 | Class marginals: Functional 272, Runtime 79, Syntax 17, Runtime plus Functional 25; 17 Runtime positives are timeouts | 272 / 79 / 17 / 25 / 17 | 1,243 / 1,243 / 1,243 / 1,243 / 79 | same file, `reference_labels`; timeout subtype in `taxonomy/A02-subtype-counts.csv` | candidate | na |
| L4 | A rule returning only Correct reaches 72.41% exact-set and macro-F1 0.2100 with zero alerts | 900 | 1,243 | exact-set from `provenance/canonical_rq1_candidates.csv`; macro-F1 derived: Correct F1 = 2*1*0.7241/(1+0.7241) = 0.8399, other three labels 0, divided by four = 0.2100 | candidate | na |
| L5 | 11 of 14 SLMs and 12 of 16 general conditions fall below that floor | 11 / 12 | 14 / 16 | `reliability/A04-detector-overall.csv`, `exact_match_accuracy` < 900/1,243 | condition | na |
| L6 | The three SLMs above the floor, and the best SLM margin over it | 905 / 942 / 991; margin 991-900 = 91 | 1,243 | same file, `exact_match_n` | candidate | na |
| L7 | Exact-set rank and alert quality disagree | gemma3:4b 410 exact with 301 / 343 alerts; muse-glimmer:30b 991 exact with 202 / 343 alerts | 1,243 / 343 | `reliability/A04-detector-overall.csv`, `exact_match_n`, `anyfail_tp` | candidate | na |
| L8 | Runtime is the class the roster misses: nobody names it for 32 of 79 positives, and no SLM names it for all | 32 at k=0, 47 partial, 0 at k=14 | 79 | computed k-histogram, `provenance/canonical_rq1_rows.csv`; printed to `analysis/rq1_writing/plots/out/rq1-consensus-k.csv` | candidate | na |
| L9 | Functional runs the other way | 4 at k=0, 225 partial, 43 at k=14 | 272 | same | candidate | na |
| L10 | Runtime recall is low for every SLM, Functional recall is not | median 12, range 2 to 26 for Runtime; median 178, range 110 to 237 for Functional | 79 / 272 | `reliability/A04-detector-per-class.csv`, `unit = candidate_majority`, `raw_is_fenced = all` | candidate-detector | na |
| L11 | Most Runtime misses are renamings, not silences | 147 Runtime, 435 Functional, 152 only Correct, 22 other | 756 (54 candidates x 14 SLMs) | computed cut over `reference_labels = {runtime}`; printed to `plots/out/rq1-runtime-only-cut.csv` | candidate-detector | C02 |
| L12 | Pooled any-failure alerting is unsupported more often than supported | TP 3,455, FP 5,031, TN 7,569, FN 1,347; precision 40.71%, recall 71.95%, FPR 39.93% | 8,486 alerts; 4,802 failing judgments; 12,600 correct judgments | `reliability/A04-detector-overall.csv`, `anyfail_*` summed over the 14 SLM rows | candidate-detector | na |
| L13 | Two failure modes are merged by a pooled miss count | 1,347 with no error label (1,344 only Correct, 3 empty); 656 naming an error outside the reference set | 4,802 | `provenance/canonical_rq1_rows.csv`, `predicted_labels` majority vs `expected_labels`, `check_rq1_claims.py` | candidate-detector | na |
| L14 | No SLM combines high alert recall with few false alarms | Gemma 4 E4B IT 319/875 precision at 556/900 false alarms; Muse Glimmer 30B 202/270 at 68/900; GPT-OSS 20B 216/327 at 111/900 | 8,486 alerts; 900 | `reliability/A04-detector-overall.csv`; figure `fig:rq1-tradeoff` | candidate-detector | na |
| L15 | The hosted comparators sit inside the same band | DeepSeek V4.1 Flash 191/279 precision, 191/343 recall, 88/900 false alarms, 948/1,243 exact; MiMo V2.6 Flash 232/428, 232/343, 196/900, 877/1,243 | as given | same file, `detector_role = hosted` | candidate-detector | na |
| L16 | Shared failure runs in both directions, and unanimity is wrong for 18 candidates | 56 of 1,243 reproduced by no SLM (24 Runtime-only, 17 Runtime plus Functional, 14 Correct, 1 Syntax); 4 failing candidates returned as only Correct by all 14; 14 correct candidates labelled as failing by all 14; 4 + 14 = 18 wrong unanimous verdicts | 1,243 / 343 / 900 | computed in `check_rq1_claims.py` | candidate | C03, C04 |
| L17 | A compile failure splits the roster on a deterministic defect | 7 Syntax, 4 Functional, 3 Correct | 14 | `cases/A07-case-registry.csv`, `n16_groups`, `detector_predictions_by_model` | SLM | C01 |
| L18 | A Runtime failure is renamed rather than noticed by type | 9 Functional, 4 Correct, 1 no majority; no SLM names Runtime | 14 | same | SLM | C02 |
| L19 | Unanimity can be a clearance | 14 only Correct, against 109 of 115 failing tests | 14 | same | SLM | C03 |
| L20 | Unanimity can be a false alarm | 14 Functional, against 951 of 951 passing tests | 14 | same | SLM | C04 |
| L21 | A generator can clear its own failure while peers flag it | generator only Correct; 8 Functional; 3 Functional plus Runtime; 1 Runtime; 1 Syntax | 14 | same | SLM | C06 |
| L22 | The counterexample: a functional mismatch flagged by all | 14 Functional, 2 adding Runtime, against 715 of 1,008 failing tests | 14 | same | SLM | C07 |
| L23 | Self-judgment is not better than peer judgment | 218 of 343 flagged (63.56%), 161 of 343 exact (46.94%), 125 of 343 with no alert (36.44%); peers 68.8%; difference -5.19 pp (CI -9.34 to -1.07) | 343 own failures, 11 pairs | `self_detection/A08-self-detection.csv`, `self_anyfail_cand_num`; `verification/A09-confidence-intervals.csv` | candidate | C06 |

## Limitations that bound these claims

1. Correct means passing the stored EvalPlus tests, not the absence of
   unobserved faults. Every claim is about labels of tested behaviour.
2. The 14 detectors judge 1,243 programs, not 17,402 independent programs.
   Pooled counts are candidate-detector judgments and are described as such.
3. The task (113) is the clustering unit. No interval is computed over
   candidates as if independent; the only interval in the section is the
   task-clustered bootstrap for self-detection.
4. Syntax has 17 positives. The section reports it as a label-level result and
   explicitly refuses a grammar-diagnosis claim.
5. The 17 timeouts are a measurement boundary with no stored failing input; the
   exception-only recomputation changes the estimand and is labelled as such.
6. Cases were selected by pre-declared outcome stratum, not at random. They
   illustrate mechanisms and do not estimate their frequency.
7. Self-detection compares pools of different difficulty, and the prompt never
   named the generating model, so the records describe emitted labels only.
8. The two hosted comparators differ from the SLM block in provider, precision
   control and scale. They are reported as comparators, never pooled.
