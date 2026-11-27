# A01 — Trajectory evidence (stored records only)

All excerpts come from the archived JSONL rows; no prompt was sent and no code was executed. Code
hashes are SHA-1 prefixes of the stored strings. The full machine extract is
`A01/trajectory-excerpts.json`.

## Direct protocol (single-agent review; `interaction_mode` default `direct`)

| Run | Kind | Rounds | Decisions | Final | Reference |
|---|---|---|---|---|---|
| `gpt-oss:20b` / HumanEval/118 | early stop | 2 | revise, submit | `7feb868e8a1a` | correct |
| `gemma3:4b` / Mbpp/141 | cap | 5 | revise, revise, revise, revise, null | `0ac550fbcf72` | correct |

Early-stop excerpt: round 1 code is 220 characters and fails compilation (`compile_ok=False`); the
review assessment says "The candidate code had indentation errors and was missing a function
definition." The reviewer returns revised code; round 2 is 530 characters, compiles, and the decision
is `submit`. Diff begins:

```diff
-vowels = set('AEIOUaeiou')
+def get_closest_vowel(word: str) -> str:
+    '''Return the closest vowel ...'''
```

Cap excerpt: all five rounds compile and pass Pyright; the reviewer keeps returning `revise` with
assessments such as "The current solution does not correctly implement the pancake sort algorithm."
At round 5 the loop breaks **before** review: the stored decision is `null`. The run is not a
model-chosen stop; it is the cap. The final code nevertheless receives `correct`.

## Agentic protocol (developer/analyzer split)

| Run | Kind | Rounds | Decisions | Final | Reference |
|---|---|---|---|---|---|
| `gpt-oss:20b` / HumanEval/153 | early stop | 2 | revise, submit | `21f5cc9831c3` | correct |
| `gpt-oss:20b` / HumanEval/132 | cap | 5 | revise ×5 | `9b98708984fb` | functional |

At the cap the analyzer records `revise` on round 5, but the loop breaks because `round == max_rounds`
and no developer revision is executed. The stored decision therefore overstates the model's control:
it wanted another round and could not have one. The final program fails on plus tests (bracket
strings), an unresolved functional defect.

## Hosted cohort (same direct code path, API models)

| Run | Kind | Rounds | Decisions | Final | Reference |
|---|---|---|---|---|---|
| `mimo-v2.5` / HumanEval/132 | early stop | 2 | revise, submit | `c7edd41677a4` | (stored) |
| `mimo-v2.5` / Mbpp/440 | cap | 5 | revise ×4, null | `29f623f204d3` | (stored) |

The cap run's second-round diff removes the Markdown fence added in round 1:

```diff
-```python
 import re
 ...
-```
```

The tools reported `compile_ok=True` in both rounds, so the fence did not block the historical
tool wrapper; this is consistent with normalization before compilation. The stored decision pattern
is the direct-mode signature (no decision at the cap), confirming that the hosted cohort ran the
direct code path.

## Regression case (derived initial label)

One regression example is the first row of `RQ3-revision-effects.csv` with transition
`correct_to_failing` (direct protocol; exact model/task in that file). The initial label is correct
and the final label is functional. The initial label is not stored in the Phase 6 row; it was
produced by re-executing the stored round-1 code with the current harness in the RQ3 workstream. That
asymmetry is reported in `findings.md`.
