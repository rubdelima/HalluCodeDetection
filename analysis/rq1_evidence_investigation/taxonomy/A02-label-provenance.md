# A02 — Label provenance: what each field can and cannot support

Companion to `A02-oracle-audit.md`. Every claim below was read from the
persisted artifacts and from the source lines named. Fields that do not exist
are marked `NOT OBSERVABLE FROM AVAILABLE RECORDS` with the missing file.

## 1. Field-by-field provenance chain

| field (in `dataset_base.json` / `evaluation_results.jsonl`) | written by | value is derived from | observable in the records? |
|---|---|---|---|
| `code` | `src/dataset/build.py:232` | provider response, stored verbatim (fences and prose included) | yes; 3,433/6,193 corpus rows contain a fence |
| `levels[].level_name` | `src/evaluations/classify.py:387-393` | `compile()` and the harness result | yes |
| `levels[].evidences` | `classify.py:217-233, 328, 341, 351, 365` | exception strings with `input=`, functional strings with `input/expected/got`, `"Timeout"`, or the verbatim `SyntaxError` | yes, text-truncated to 200 chars per value and capped at 20 strings per stage |
| `tc_ok` / `tc_fail` | `classify.py:382-383` | passed tests across both stages | yes; `0` / total for syntax and timeout |
| `base_passed` / `plus_passed` | `classify.py:384-385` | all tests of that stage passed | yes; `None` for syntax (set to `False`) and for timeout and harness failure (`None`) |
| `exception_type` | `classify.py:397, 400, 403, 406` | `type(exc).__name__` of the first runtime exception, `"SyntaxError"`/`"IndentationError"`, `"Timeout"`, or `None` | yes |
| `failure_stage` | `classify.py:396-406` | `syntax` / `runtime` / `base` / `plus` / `None` | yes |
| `expected_levels` | `src/evaluations/run.py:105` | `sorted(set(sample.levels))` from the dataset record | yes |
| `predicted_levels` | `run.py:112-114` | parsed `levels` of the detector JSON, lower-cased | yes |
| `correct` | `run.py:121` | exact-set equality, empty prediction is `False` | yes; 3 historical rows disagree with a current recomputation |

Stage distribution over `CORPUS_ALL` (N=6,193):

| `failure_stage` | rows |
|---|---|
| `None` | 4,488 |
| `base` | 739 |
| `plus` | 470 |
| `runtime` | 406 |
| `syntax` | 90 |

Most frequent `exception_type` values (N=6,193):

| `exception_type` | rows |
|---|---|
| `None` | 5,705 |
| `IndentationError` | 75 |
| `TypeError` | 74 |
| `KeyError` | 69 |
| `Timeout` | 65 |
| `ValueError` | 62 |
| `IndexError` | 57 |
| `NameError` | 23 |
| `SyntaxError` | 19 |
| `ZeroDivisionError` | 17 |
| `AttributeError` | 8 |
| `ModuleNotFoundError` | 7 |

## 2. The join from cohort row to program

`sample_index` indexes the held-out split, which is not persisted as a file.
It was reconstructed by replaying `select_records` → `apply_sampling` →
`grouped_split` from `src/dataset/judge_dataset.py` with the values in
`config_phase3_balanced.yaml` (`load_size: 1.0`, `correct_size: 1.0`,
`validation_size: 0.15`, `test_size: 0.2`, `random_seed: 42`). The replay
reproduces all 3,729 persisted `expected_levels` exactly and
the same 113 test tasks as Phase 5's `is_test` flag, so the
join is verified rather than assumed. Consequence: the cohort is
1,243 distinct programs × 3
rationale rows; a "row" is a rationale record, not a new candidate.

`data/results/evalplus/judge/dataset_judge.jsonl` contains
18,579 rows = 6,193 programs × 3 teachers, one
record per teacher per program. The test split contains
3,729 of those records.

## 3. What the labels do **not** record

* **Which input timed out.** Timeout rows store `"Timeout"` and nothing else:
  65 corpus rows, 17 cohort candidates. Missing:
  per-test evidence in `data/results/evalplus/dataset_base.json`.
* **The parser version that produced each label.** `src/evaluations/extraction.py`
  documents that an older extractor handled only whole-response fences; the
  file itself is not versioned per row and `dataset_base.json` stores no
  commit or timestamp. Whether a given syntax label came from the old or the
  new parser is `NOT OBSERVABLE FROM AVAILABLE RECORDS` (missing: per-row
  build metadata; `data/results/evalplus/build.log` has no per-row parser
  record).
* **The entry point and `is_completion` flag used per row.** The Syntax probe
  reconstructs only what can be inferred (module vs function-body mode);
  `EvalPlusExample.prompt`, `function_signature`, `entry_point` are not in
  `dataset_base.json` and were not loaded here (they require the EvalPlus
  package). Missing: `data/results/evalplus/examples.json` (does not exist).
* **The provenance of the two transport failures** (`Mbpp/471`, `Mbpp/626`,
  both `gpt-oss:20b`). Their evidence is `Model error: error parsing tool
  call: ...`, a string produced by no current source file, and their `code` is
  empty. Missing: the generator handler version and the raw provider payload;
  `data/results/evalplus/build.log` does not contain the string.
* **Per-row configuration.** `tests_timeout` is read from `config.yaml`
  (`30`); the value actually used at build time is not stored per row. The
  reconstructed evidence (`"Timeout"`, `base_passed=None`) is consistent with
  30 s but does not prove it.
* **Test totals per stage.** `tc_fail` is the total minus the passes, but the
  per-stage totals (`base_total`, `plus_total`) are computed inside the
  harness and not persisted; only their sum survives.

## 4. Was the reference altered by the level-format migration?

`scripts/migrate_levels.py` rewrote the single `level` object into the current
`levels` list and split runtime evidence into runtime/functional by string
prefix. A partial pre-migration snapshot survives as
`data/results/evalplus/dataset_base.json.bak2` (5,630 rows, single-`level` schema,
SHA-256 `15ba42e3923aa9f44fdcb2fa4c327b5ae04d3e4d3a4ce45b0f5a04458370022a`). It overlaps 5,630 of the
6,193 current rows.

* Primary label changed in **0** of
  5,630 overlapping rows. The migration did not re-judge any
  outcome it touched.
* 100 rows of the overlap carry two labels after the
  migration; those combinations come from splitting the old evidence list, not
  from a new execution.
* Evidence was synthesized for the rows where the old record had an
  `exception_type` but no per-test string: `scripts/migrate_levels.py:46-50`
  writes `"<ExceptionType> raised during execution"` (12
  runtime rows in the current corpus carry exactly this shape). For those rows
  the failing input is `NOT OBSERVABLE FROM AVAILABLE RECORDS`.
* The 563 rows absent from the snapshot
  were written after it; their labels cannot be compared to a pre-migration
  version.

## 5. Fields that were checked and found consistent

* No row has an empty `levels` list (6,193 corpus rows).
* `correct` rows: 4,486 corpus rows,
  all with `base_passed = True`, `plus_passed = True`, `tc_fail = 0`, no
  evidence strings, and no co-occurring error label.
* `syntax` rows: all 90 carry a
  `SyntaxError: ...` evidence string, `tc_ok = 0`, both stage flags `False`,
  and `failure_stage = "syntax"`.
* `functional` rows: all carry at least one `input=..., expected ..., got ...`
  string; 3 hit the 40-string ceiling.
* `runtime` rows: all carry at least one evidence string; exception names
  include `IndentationError`, `TypeError`, `KeyError`, `Timeout`, `ValueError`.

## 6. Reproduction

```bash
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A02_oracle_audit.py
```

The script recomputes every table, asserts the corpus count (6,193), the judge
count (18,579), the cohort size (3,729), the candidate count (1,243) and the
113 test tasks, and fails loudly if the join no longer
verifies. It reads only the frozen inputs listed by SHA-256 in
`A02-oracle-audit.md` §10.
