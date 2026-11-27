# Manuscript-ready prose

Static compilation and Pyright inspect the candidate text, not the execution outcomes the detectors are asked to predict, and the two tools do not see the same failure signals. On the 1,243 held-out candidates, compilation reproduced the recorded raw-input compile signal on all 17 composite Syntax candidates and raised no false positive among the remaining 1,226 candidates. That separation is narrower than it appears: the 17 candidates combine 15 grammar failures, one candidate with no usable code, and one contract-recoverable candidate whose normalized code compiles. Compilation therefore tracked the compile signal recorded for raw input, not output-contract violations in general, and the three subtypes are too few and too dependent on operational definitions to support a rate.

Pyright covers Runtime failures sparsely and noisily. It raised a runtime diagnostic on 7 of 79 Runtime candidates (recall 0.089) and on 20 of 1,164 candidates without a Runtime label (precision 0.259, false-positive rate 0.017). The seven detections come from the 62 exception cases; none of the 17 timeouts was flagged. A static checker can recognize a class of possible failure in the code it reads, whereas the Runtime label also records events that only execution reveals, so the low recall measures the mapping from a static diagnostic to an execution-derived label rather than the checker's internal soundness.

The complementarity question is whether combining the two sources with detector predictions recovers failures that either source misses. Across the 20 detector conditions, the detectors alone averaged 243.85 true positives and 308.15 false positives (recall 0.712, precision 0.483), while the tools alone averaged 26.00 true positives and 14.00 false positives (recall 0.076, precision 0.650) and covered 26 of the 343 failing candidates. A fixed union raised mean true positives to 247.30 and mean false positives to 314.45: one recall percentage point, from 0.712 to 0.722, with about 6.3 additional false alerts per detector, and precision fell to 0.479. A fixed conjunction moved the other way, to 22.55 mean true positives and 7.70 mean false positives (recall 0.066, precision 0.756), so its precision advantage was bought by discarding most failures.

Independent coverage is therefore not automatically additive. These are retrospective rules over fixed predictions, averaged across detector conditions rather than pooled over distinct programs, and they do not describe a deployed validator. The same asymmetry holds outside the test cohort: on the 4,950 non-test candidates, compilation produced 73 true and 2 false positives, while Pyright produced 38 true positives, 115 false alerts, and 291 false negatives. Different coverage constrains what a simple multi-signal rule can achieve; it does not by itself deliver complementary detection.

## Claim-to-evidence trace

| Claim | Source file and row | Numerator / denominator | Unit |
|---|---|---|---|
| Compilation reproduces the recorded raw-input compile signal on every held-out composite Syntax candidate | `final_verification/tables/V03-tool-scopes.csv`, row `scope=test, tool=compile` | TP 17 / support 17; FP 0 / negatives 1,226 | candidate × tool |
| The Syntax label is composite rather than grammatical only | `final_verification/RQ3-final-validated-evidence.md`, Section 2, lines 37 to 43 | 15 grammar + 1 no usable code + 1 contract-recoverable = 17 | candidate |
| Pyright detects few Runtime candidates | `final_verification/tables/V03-tool-scopes.csv`, row `scope=test, tool=pyright` | TP 7 / support 79; exceptions 7 / 62; timeouts 0 / 17 | candidate × tool |
| Pyright false alerts dominate its alerts | same row | FP 20 / negatives 1,164; precision 7 / 27 = 0.259 | candidate × tool |
| Tools alone cover a small share of failing candidates | `final_verification/tables/V03-combination-aggregates.csv`, row `tool_only`; evidence Section 3 | mean TP 26.00 / 343 failing candidates = 0.076; mean FP 14.00 | detector-condition mean (n = 20) |
| The union adds one recall point and more false alerts | same file, rows `slm_only` and `or` | recall 0.712 to 0.722; false positives 308.15 to 314.45 (+6.3) | detector-condition mean (n = 20) |
| The conjunction reduces recall while raising precision | same file, row `and` | mean TP 22.55 / 343 = 0.066; precision 0.756; mean FP 7.70 | detector-condition mean (n = 20) |
| The asymmetry persists off the test cohort | `final_verification/tables/V03-tool-scopes.csv`, rows `scope=non_test` | compile 73 TP / 2 FP; Pyright 38 TP / 115 FP / 291 FN | 4,950 non-test candidates |

## Caveats and counterexamples

- Compilation's 17 of 17 is pipeline-specific. The one contract-recoverable candidate compiles after normalization, so the count documents the signal the pipeline recorded, not a compiler's ability to detect contract violations. Reporting a grammar-versus-contract rate would exceed what 17 cases and shifting definitions can support.
- Pyright's Runtime performance is measured on 79 execution-derived positives. Seven of 62 exceptions are detected and none of the 17 timeouts; no failing timeout input is preserved, so the timeout result cannot be attributed to a code property that Pyright could have inspected.
- A Pyright runtime diagnostic matches a class of potential failure, not the particular exception the benchmark observed. The seven true alerts should not be read as diagnoses of the failures that occurred.
- All 20 false alerts fall on candidates without a Runtime reference. They are false relative to execution under the benchmark oracle; a warning can still be defensible for the snippet in isolation, as the `List` warning on a benchmark-passing candidate shows.
- The combination counts are means over 20 detector conditions, not distinct programs pooled across models. Precision values are means of per-detector precision, not the ratio of the mean true-positive and mean false-positive counts, so they should not be recomputed from those means. The tool-only row is identical for every detector because the tools never see the model prediction, so the union and conjunction differences are driven by the detector side alone.
- The conjunction is a genuine counterexample to the claim that static tools add nothing: at precision 0.756 with 7.70 mean false positives it offers a high-precision option, but at recall 0.066 it leaves most failing candidates unvalidated.
- These rules are retrospective, and the corpus is Python benchmark code; neither result extends to repository-level or continuous-integration validation.

## Proposed visual (optional)

One-column, two-panel figure. Panel A places the four fixed rules in a precision-recall plane: mean precision on the vertical axis, mean recall on the horizontal axis, marker area proportional to mean true positives, with `slm_only` at (0.712, 0.483), `or` at (0.722, 0.479), `tool_only` at (0.076, 0.650), and `and` at (0.066, 0.756). Panel B shows what each tool can detect by label: compilation 17 true and 0 false alerts for Syntax, Pyright 7 true and 20 false alerts for Runtime, with a short note that 17 timeout cases produced no detection. Caption: precision and recall of four fixed combinations over 20 detector conditions on 1,243 held-out candidates; unit is one candidate per detector condition. The union moves almost horizontally, which is the claim the figure must carry.

## Cross-review questions

1. Does the prose lead with the finding in each paragraph, or does the middle paragraph still read as a metrics inventory?
2. Is the phrase "tracked the compile signal recorded for raw input" sufficient to block the reading that compilation is a syntax oracle, or should the no-usable-code and contract-recoverable cases be named by task in the prose rather than only in this trace?
3. The evidence allows the derived comparison of added true alerts against added false alerts (mean true positives 243.85 to 247.30 against false positives 308.15 to 314.45). Should that composition be stated explicitly, or is it too close to new arithmetic for prose?
4. Should the non-test contrast (73 of 2 and 38 of 115 and 291) stay in the manuscript prose, or is it better confined to a supplement so the test cohort remains the single population?
5. Does citing the `List` false-alert case here duplicate W03's use of S4, and should the counterexample instead be left to the conditional-reliability section?
6. Is "one recall percentage point" clear at first reading, or should it be spelled out as 1.0 percentage point with both proportions adjacent?
