# A02 — Coverage and split

## Verified counts

| Quantity | Observed | Agreement |
|---|---|---|
| Dataset rows | 6,193 | = 11 models × 563 tasks |
| Distinct tasks | 563 | yes |
| Duplicate `(task, model)` | 0 | yes |
| Judge rationales | 18,579 | = 6,193 × 3 |
| Split rows | 12,078 / 2,772 / 3,729 | yes |
| Split tasks | 366 / 84 / 113 | yes |
| Held-out unique candidates | 1,243 | 113 × 11 |
| Reference Correct | 900 | 72.41% |
| Reference failing | 343 | 27.59% |
| Syntax | 17 | parent count |
| Runtime | 79 | includes 17 timeouts and 25 functional+runtime |
| Functional | 272 | includes the 25 overlap |

## Label sets (whole corpus and test)

| Label set | Corpus | Test |
|---|---:|---:|
| correct | 4,486 | 900 |
| functional | 1,209 | 247 |
| runtime | 296 | 37 |
| functional+runtime | 112 | 25 |
| syntax | 90 | 17 |

The test Syntax 17 decompose as 15 grammar failures, 1 no-usable-code (Mbpp/249), and 1
contract-recoverable (Mbpp/638) under the current extractor. The RQ2 audit's 14/3 uses a broader
contract/format definition; the parent count is stable, the split is criterion-dependent.

## Cache drift (new finding)

The current EvalPlus cache contains **542 tasks** (HumanEval 164 + MBPP 378). The dataset contains
563; the 21 absent tasks are:

```
Mbpp/83, 115, 117, 143, 164, 229, 249, 295, 396, 400, 407, 431, 438, 442, 461,
574, 582, 595, 640, 746, 783
```

The archived Phase 7 results contain 18 rows for `mbpp:249:gemma4:31b`, i.e. the task **was
available when Phase 7 ran**. The cache has since changed. Consequences:

1. The 231/236/42 "missing task" rows are a **current reanalysis limitation**, not missing runs.
2. The Phase 6 final labels exist for all 6,193/6,193/1,126 runs (except 6 empty agentic codes).
3. The paired initial-to-final analysis covers 542 tasks; the experiment itself covered 563.
4. `A01/metric-provenance.csv` and the manuscript's "21 MBPP tasks are absent from the cached
   release" are accurate for the reanalysis but should not be read as experiment coverage.

## Split integrity

- The split is task-disjoint: test task IDs do not appear in train/validation.
- 1,243 candidates come from 113 test tasks; 3,729 judgment slots are 3 repeated detector calls per
  candidate, with duplicate code hashes merged only for the split dump (1,116 unique code hashes).
- No candidate crosses splits.

## Format failures

`a4_03_format_failures.json`: 20 corpus rows (2 test) depend on the pre-fix extraction. These are
frozen labels; the current extractor would change them. They are not evidence of a new error count.
