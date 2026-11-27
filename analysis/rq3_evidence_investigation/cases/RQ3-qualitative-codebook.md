# RQ3 qualitative codebook

Categories were assigned after reading the code and the recorded evidence; they are hypotheses
unless the code and the oracle trace establish them.

| Code | Meaning | Cases | Status |
|---|---|---|---|
| TOP-LEVEL-FRAGMENT | the response is a function body or fragment, not a valid module; the oracle repairs it by prepending the signature, the compiler on raw text does not | S1, S5 | observed |
| MISSING-IMPORT-IN-CONTEXT | code relies on a name the oracle supplies in the prompt, so a static checker flags it while execution passes | S4 | observed in the stored warning and the passing reference |
| MAPPED-RUNTIME-DIAGNOSTIC | Pyright rule mapped by the study to runtime; the model adopts or rejects it | S3, S4 | observed |
| OVER-LABELLING | several error labels predicted for one candidate, some unsupported | S5 | observed |
| REGRESSION-WITHOUT-SIGNAL | label changes although both static tools report clean | S6 | observed |
| FUNCTIONAL-ONLY-DEFECT | program passes compile and Pyright and fails the tests | S10, R3 final | observed |
| IMPORT-FIX | revision adds a missing import and removes a runtime failure | R1 | observed from the two code versions |
| REVISION-SYNTAX-BREAK | revision introduces a grammar error | R2 | observed (`'{' was never closed`) |
| STATIC-FIX-FUNCTIONAL-KEEP | revision clears the static diagnostic without fixing behaviour | R3 | observed |
| EVIDENCE-ADOPTION | model output changes in the direction of the supplied diagnostic | S1, S3, S5 | observed (labels only) |
| EVIDENCE-RESISTANCE | model keeps its judgment despite a diagnostic | S2 | observed (labels only) |

Do not convert these labels into frequencies: they are assigned to ten selected cases, not to the
corpus. The aggregate tables remain the source for rates.
