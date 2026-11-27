# RQ3 subtype analysis

Sources: `RQ3-subtype-counts.csv`, `RQ3-subtype-metrics.csv`, `RQ3-multilabel-crosswalk.csv`;
script `scripts/E06_taxonomy.py`.

## 1. Held-out cohort composition (1,243 candidates)

| Reference labels | Subtype | Candidates |
|---|---|---:|
| correct | correct | 900 |
| functional | functional | 247 |
| functional + runtime | functional + runtime exception | 25 |
| runtime | runtime exception | 37 |
| runtime | runtime timeout | 17 |
| syntax | syntax grammar | 16 |
| syntax | syntax contract-recoverable | 1 |

`correct` is exclusive. The runtime+functional overlap is 25 candidates; a detector that flags only
functional still "detects an error" but is not exact-set correct.

## 2. Feedback effect by subtype (mean recall over 20 detectors)

| Subtype | Candidates | Before | After | Delta |
|---|---:|---:|---:|---:|
| syntax grammar | 16 | 0.469 | 0.925 | +0.456 |
| syntax contract | 1 | 0.050 | 0.800 | +0.750 |
| runtime exception | 62 | 0.202 | 0.161 | -0.041 |
| runtime timeout | 17 | 0.094 | 0.012 | -0.082 |
| functional | 272 | 0.659 | 0.730 | +0.071 |

The syntax gain is large and consistent with the compiler text. Runtime does not improve and its
timeout stratum collapses; functional detection rises modestly although no tool predicts functional
behaviour, which is a collateral change. The contract stratum is a single candidate and must not be
quoted as a rate.

## 3. Multilabel interactions

- 25 candidates carry runtime and functional. Feedback shifts some of them between the two labels
  without changing "error detected"; exact-set accounting keeps them as failures.
- The timeout stratum is 17 candidates whose failing input is not stored. Pyright has no chance on
  these, and feedback does not help; the decline is consistent with models dropping a runtime label
  when no diagnostic supports it.
- The compiler can succeed while the parent label is syntax (contract mismatch). Phase 5 compiles
  raw text and Phase 7 compiles normalized text, so the two pipelines disagree on 2 of 1,243
  candidates (Mbpp/638, Mbpp/249). This is a definitional boundary, not a model result.

## 4. Case that limits static analysis for functional behaviour

`RQ3-S10_clean_to_tools_failing_tests` (HumanEval/109, `google/gemma-4-E2B-it`) is labelled
functional and passes both compilation and Pyright; the defect is only visible in the tests. This is
the concrete demonstration that clean static checks do not imply functional correctness. The
counterexample to a dominant pattern is `RQ3-S2_slm_runtime_survives_without_pyright`, where the
detector keeps a correct runtime diagnosis despite no Pyright warning.
