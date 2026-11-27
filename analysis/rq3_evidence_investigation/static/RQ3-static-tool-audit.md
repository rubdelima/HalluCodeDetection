# RQ3 standalone static-tool validity

Sources: `RQ3-tool-metrics.csv`, `RQ3-diagnostic-mapping.csv`, `RQ3-diagnostic-exceptions.csv`,
`RQ3-subtype-static.csv`; script `scripts/E02_static.py`.

## 1. Held-out cohort (1,243 candidates)

| Tool | Target label | TP | FP | FN | TN | Precision | Recall | FPR | NPV | Status errors |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| compile | syntax | 17 | 0 | 0 | 1,226 | 1.000 | 1.000 | 0.000 | 1.000 | 0 |
| pyright | runtime | 7 | 20 | 72 | 1,144 | 0.259 | 0.089 | 0.017 | 0.941 | 0 |
| ruff | runtime | 3 | 11 | 76 | 1,153 | 0.214 | 0.038 | 0.009 | 0.938 | 0 |
| pylint | runtime | 6 | 11 | 73 | 1,153 | 0.353 | 0.076 | 0.009 | 0.940 | 0 |
| semgrep | runtime | 0 | 0 | 79 | 1,164 | undef | 0.000 | 0.000 | 0.936 | 0 |
| crosshair | runtime | 0 | 0 | 79 | 1,164 | undef | 0.000 | 0.000 | 0.936 | 10 |

Compilation catches every one of the 17 reference `syntax` candidates; Pyright catches 7 of 79
reference `runtime` candidates and raises 20 runtime alerts on candidates that are not reference
runtime.

## 2. Whole-corpus context (6,193 candidates)

| Tool | TP | FP | FN | TN | Precision | Recall | Status errors |
|---|---:|---:|---:|---:|---:|---:|---:|
| compile | 73 | 2 | 0 | 4,875 | 0.973 | 1.000 | 0 |
| pyright | 38 | 115 | 291 | 4,506 | 0.248 | 0.116 | 0 |

## 3. Why compile's 100% recall needs a caveat

The reference `syntax` label is broader than Python grammar. Of the 17 held-out syntax candidates,
16 fail to compile after the oracle's normalization and 1 compiles because the raw response merely
violated the output contract (Markdown fences or preamble). Compilation runs on the raw response, so
it also flags the contract case; the taxonomy audit in the RQ2 work splits the same 17 as 14 grammar
and 3 contract-recoverable under a slightly different boundary. The boundary is definition-sensitive
(one to three candidates), so the safe statement is: **compilation detects the grammar subset
perfectly and additionally flags some contract violations; it is not evidence of complete
Syntax-label detection.**

## 4. Pyright and Runtime subtypes

| Stratum | Support | Detected by Pyright | Recall |
|---|---:|---:|---:|
| runtime exception | 62 | 7 | 0.113 |
| runtime timeout | 17 | 0 | 0.000 |

Pyright cannot see timeouts. The 7 detected exceptions are its only true runtime positives; the 20
false alerts are the bulk of its precision problem. No mapped Pyright diagnostic must not be read as
runtime safety.

## 5. Tool execution status

81 of 37,158 Phase 5 tool rows failed to execute, all CrossHair (71 corpus, 10 test). They are
recorded separately and are not counted as "no diagnostic". Compilation and Pyright executed for
every candidate. Diagnostic mapping samples and versions are in `RQ3-diagnostic-mapping.csv`.
