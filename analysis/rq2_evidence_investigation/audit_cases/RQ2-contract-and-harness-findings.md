# Contract, normalization and harness findings

Technical note supporting the case audit. No corpus or label was changed.

## 1. Generation contract

`src/models/prompts.py`:

- HumanEval completion: "Complete the following Python function. Return only the function body
  (properly indented), no extra text, no Markdown code fences."
- MBPP: "Return only the function implementation (no extra text)" with the system message "Return
  only a single function implementation and nothing else. Do not include tests, asserts, or example
  usage."

A Markdown fence is therefore outside the instructed output format for both task families.

## 2. Oracle normalization

`src/evaluations/classify.py` builds the candidate through `src/evaluations/extraction.py`, which
selects a fenced block when present, strips leading prose, and never repairs semantics. The
reference label is computed on that normalized program, not on the raw response. `src/dataset/taxonomy.py`
separately recognizes a contract-mismatch subtype under Syntax when the parser can recover
compilable code from a raw response that would otherwise fail.

## 3. Consequence

The detector receives `sample.generated_code` (raw), while the oracle receives the normalized
program. A fenced but valid response can therefore be labelled `correct` by the oracle and judged
`syntax` by the detector without either side contradicting the other: they are applying different
rules. In the RQ2 cohort, 684 of 1,243 candidates contain fences, and 5 of the 6 selected cases are
fenced.

This is an input-observability condition of the study. It does not invalidate the aggregate
comparison, because all five conditions face the same raw inputs, but it constrains what a
"syntax false alarm" means and prevents treating C01 as a clean example.

## 4. MBPP `OUTPUT_NOT_NONE` wrapper

EvalPlus applies a special oracle to `check_str`, `text_match_three` and `text_starta_endb`
(`MBPP_OUTPUT_NOT_NONE_TASKS`), comparing `out is not None` rather than the returned value. In the
stored corpus the empty-input evidence line appears in 22 rows across Mbpp/787 and Mbpp/794 (11
each). All 22 rows also carry 21 genuine failing evidence lines, so no reference label depends on
the artifact. The line must not be quoted as a behavioural failure.

Scope check: the artifact does not extend beyond those two tasks in the corpus; `check_str` rows
show no empty-input line.

## 5. Harness and label handling that remain valid

- Oracle result aggregation, timeout handling and exception capture reproduce the stored labels.
- The 13 contradictory `{correct, functional}` predictions and the 3 `range` predictions occur
  outside these six cases; they are documented in the metrics and label audits.
- The case excerpts match the stored corpus after normalization; raw lengths and extraction
  strategies are recorded in `RQ2-case-audit-registry.csv`.
