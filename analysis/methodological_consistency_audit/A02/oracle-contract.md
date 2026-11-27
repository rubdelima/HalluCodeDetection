# A02 — Reference oracle contract

## Implementation path

`src/dataset/build.py:222-234` → `run_evalplus_tests(code, example, tests_timeout)` →
`src/evaluations/classify.py:66-82` (`_build_candidate_code`: extraction + signature/body
adaptation) → in-process harness (classify.py:300-410) → `levels` stored in `dataset_base.json`.

## Label semantics as implemented

| Outcome | Condition in classify.py | Top-level label |
|---|---|---|
| compilation failure of the normalized candidate | `except SyntaxError` (line 326) | `syntax` only; execution skipped |
| process timeout | per launched execution process (line 341) | `runtime` |
| stderr / exception | line 353-365 | `runtime` |
| test assertion mismatch | functional evidences (line 391) | `functional` |
| no error | line 393 | `correct` |

Runtime and Functional can co-occur. `correct` is exclusive. The 30-second limit applies to each
launched execution process, not to each test case (classify.py:316-345; manuscript setup §4.2).

## Contract mismatch

The four-label classifier has **no explicit delivery-contract branch**. A response that cannot be
recovered as compiling code receives `syntax` through the compile failure. A response that violates
the delivery contract but is recovered as compiling code is classified by execution (runtime /
functional / correct) by the current code. The "contract mismatch" subtype exists in the analysis
taxonomy (`src/dataset/taxonomy.py`) and in the historical labeling, not as a current classifier
rule. This explains why the frozen label for Mbpp/638 (syntax) is not reproducible with the current
extractor, which recovers compilable code for it.

`02_methodology.tex:61-66` says a contract violation receives the Syntax parent label "even when the
parser recovers valid Python" and that "Syntax prevents execution-based classification". Those two
statements describe the historical labeling pipeline, not the current classifier: the current
classifier executes recovered code. The labels were not changed; the description is inconsistent
with the code that would produce them today.

## Timeouts and missing inputs

- 17 of the 79 held-out Runtime positives are timeout-based; no failing input is stored for them.
- The timeout subtype cannot be inspected or reproduced; it is an observed execution outcome.
- Removing it changes the Runtime estimand to 62, not merely noise.

## Oracle fidelity

- EvalPlus release: HumanEval+ 164 tasks and MBPP+ 378 tasks in the current cache (542 total).
- The local `_match` implements special cases only for `are_equivalent`, `sum_div` (MBPP) and
  `find_zero` (HumanEval); it has **no set-equality branch**.
- The RQ1 A07 note claims the official oracle lists `intersection_array` (Mbpp/249) in a set-equality
  list; the evalplus source available in the uv cache (`evalplus/eval/_special_oracle.py`) contains
  only the not-None tasks and `_poly`, with no set-equality constant. The claim cannot be reproduced
  from the available package; status `UNVERIFIED_RISK`.
- The stored functional evidence for Mbpp/249 is an order-only difference; if official semantics are
  set-based, that mismatch would not exist. No re-execution is permitted in this audit.

## Frozen-label reproducibility

`sqj/revisao/a4_03_format_failures.json` records 20 corpus rows (2 test) whose labels depend on the
pre-fix extraction (format/fence handling). The current extractor would classify them differently.
The archived labels are therefore **not fully reproducible with the current code**, by design of the
freeze; this is a provenance limitation, not a reason to relabel.
