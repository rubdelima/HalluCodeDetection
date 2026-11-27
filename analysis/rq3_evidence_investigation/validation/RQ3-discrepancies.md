# RQ3 discrepancy register

| ID | Area | Primary | Audit | Status |
|---|---|---|---|---|
| D1 | Feedback alert recall bootstrap | first audit run (`RQ3-statistical-results-E10a-superseded.csv`) | corrected recomputation (`RQ3-statistical-results.csv`) | corrected; primary never used the wrong values |
| D2 | Phase 4 grouping | `candidate_key` (1,243) | `(task, sha)` groups (1,116) | explained; max exact-delta difference 0.0008; primary retained |
| D3 | Compile signal, Phase 5 vs Phase 7 | Phase 5 raw-text compile | Phase 7 normalized `compile_ok` | 2 candidates differ (Mbpp/638, Mbpp/249); documented, 40 conditional cells affected |
| D4 | Revision coverage | 5,962 evaluated direct runs | 231 not evaluable (21 MBPP tasks absent from the cached release) | explained; reported as NOT_EVALUABLE |
| D5 | Phase 7 errors | 6 error rows, 6 empty predictions | counted separately | explained; not treated as negatives |
| D6 | Tool execution failures | 81 CrossHair status errors | same count on recount | consistent |
| D7 | Case S2 exact agreement | before `{runtime}` vs reference `{functional, runtime}` | after `{functional, runtime}` | exact match is false in both arms; case is a detection counterexample, not an improvement |
| D8 | Case R3 "static fixed" | final compile and Pyright clean | verified from stored final tool feedback | consistent |
| D9 | Static syntax subtype boundary | 16 grammar / 1 contract (this dossier) | 14/3 in the RQ2 audit | definition-sensitive; both reported, no rate claimed for the boundary |
| D10 | Delta arithmetic | corrected 472, regressed 255, net +217 of 5,962 | recomputed from transitions | consistent |

No discrepancy changes the direction of any reported finding. Items D1 and D2 are computational;
D3, D9 are definitional; D4 to D6 are coverage.
