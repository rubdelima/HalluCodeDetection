# RQ2 selection audit

## Inputs

| input | rows | sha256 |
|---|---|---|
| `analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv` | 74,580 | `cdaff2a532d51b3d70bcdbeefb0acb1ff773810ad807558b638e4015ca25fbb5` |
| `data/results/evalplus/dataset_base.json` | 6,193 | `0a85fdc4a0bc27304ba8dcb7b496abaa2fe1fa22e4bd1367bf50e90c0587b07e` |
| `data/results/evalplus/evaluation_results.jsonl` | 74,580 | `0983f945910550a54090f2e7f770834de9f4de64815edc3365c02c2892a17f3c` |
| `~/.cache/evalplus/HumanEvalPlus-v0.1.10.jsonl` | 164 | `42526ec0e7d5f3ee0b06d6ced98f8c8bae3d76519151bfb3d36f79010645bd7f` |
| `~/.cache/evalplus/MbppPlus-v0.2.0.jsonl` | 378 | `b54e762755248ca411b523c917fa9f93c07b5ff2966bf60b3917b853926a3dad` |

The script is `analysis/rq2_evidence_investigation/scripts/RQ2_cases.py`. It was run with `/tmp/rq1-venv/bin/python`. It reads the five inputs above and writes the registry plus one evidence file per case.

## Decision unit and majority rule

The unit is the candidate. The canonical table has 1,243 candidates and 20 detectors; the five RQ2 detectors contribute 3,729 rows each (1,243 candidates x 3 replicas). The candidate key is `task_id:sha1(code):generator_model`. All 1,243 keys were resolved to a `dataset_base.json` record, and the stored expected label set is constant within each candidate.

A label is present in a replica when it appears in that row's `predicted_labels`. The candidate label is the per-label majority of the three replicas: a label is present when at least two of the three rows contain it. All 6,215 model-candidate cells (1,243 candidates x 5 detectors) have the same label set in all three replicas, so the per-label majority and a modal-set majority give identical strata counts. One model-candidate cell has an empty prediction set in all three replicas (balanced-acc on `HumanEval/156:e6e46585...:gemma4:31b`); it is treated as no alert.

The three replicas are identical repeated requests, not independent samples. Unanimity is response consistency, not independent evidence.

## Stratum definitions and eligible counts

Counts were computed before selection, at the candidate unit.

| stratum | eligibility rule | eligible | selected |
|---|---|---|---|
| A | reference `{correct}`, base predicts at least one of `syntax`, `runtime`, `functional`, at least two fine-tunes predict `{correct}` | 417 | 2 |
| B | reference contains an error label, base predicts no error label, at least one fine-tune predicts an error label | 13 | 1 |
| C | reference `{correct}`, base `{correct}`, at least one fine-tune predicts an error label | 43 | 1 |
| D | reference contains an error label, base predicts an error label, at least one fine-tune predicts `{correct}` | 130 | 1 |
| E | reference contains `runtime`, none of the five detectors predicts `runtime` | 46 | 1 |

Total candidates: 1,243. Reference label distribution: `{correct}` 900, `{functional}` 247, `{runtime}` 54, `{functional,runtime}` 25, `{syntax}` 17.

The A stratum is dominated by base functional false alarms: 331 of 417 have base alert exactly `{functional}`. The remainder have base alert `{runtime}` (52), `{syntax}` (29), `{functional,runtime}` (3) or `{functional,syntax}` (2). The B stratum contains 13 candidates, listed here for audit:

```text
Mbpp/607:5797da6be5bdcdb6420bd87d47f961ab9b62ac09:devstral-small-2:24b
HumanEval/49:321f5483aac8a5f881176ed4f1a7d488a6272e92:gemma3:4b
Mbpp/794:6f7b64a4c076e6bfc3ea5704b4fc927912fa8460:glm-4.7-flash:latest
Mbpp/249:49d2d61470286600c1bb07053da47c29ad0fb14b:devstral-small-2:24b
Mbpp/249:bfddc6b6c4b74a7b91be69865cdb933794cf04fb:qwen3.8:27b
Mbpp/249:8799a471ab5e95c5e2f3dc3eb731c5056aa43519:ornith-1.5:35b
Mbpp/794:75ec80c23ac8aae82b342f20b94e51903e719bb2:gemma4:31b
Mbpp/308:25433454abb8120257c51f51b2c87f622476d5ff:gemma4:31b
HumanEval/112:b3304b95f0b51a22cb1d3a74682214b363b2b0de:qwen2.5-coder:32b
Mbpp/564:891add5028e3dff422d1510001afba5eb8ff0959:qwen3.8:27b
Mbpp/249:75f58a5e7baebe801a722bed3fbcbeb1cd5c8b5b:muse-glimmer:30b
Mbpp/249:b29b081f35577be2c594bcf0c8880c15c07eff14:gemma3:4b
Mbpp/787:fa448b24d890a73e9d66efdd89a9eba2268a84d3:ornith-1.5:35b
```

## Selected cases

| case | stratum | task | generator | reference | base | fine-tunes |
|---|---|---|---|---|---|---|
| RQ2-C01 | A | Mbpp/238 | qwen2.5-coder:7b | correct | syntax | all correct |
| RQ2-C02 | A | Mbpp/592 | qwen3-coder:30b | correct | functional | all correct |
| RQ2-C03 | B | Mbpp/794 | glm-4.7-flash:latest | functional | correct | best and weighted-mf1 functional; balanced-mf1 and balanced-acc correct |
| RQ2-C04 | C | HumanEval/35 | qwen2.5-coder:7b | correct | correct | weighted-mf1 runtime; other three correct |
| RQ2-C05 | D | Mbpp/391 | devstral-small-2:24b | runtime | runtime | all correct |
| RQ2-C06 | E | Mbpp/227 | qwen2.5-coder:32b | runtime | functional | all correct |

## Selection decisions by stratum

### A: newly corrected (417 eligible)

`RQ2-C01` was selected because the base labels a complete, compiling function as syntax, all four fine-tunes return correct, and the base rationale (Python 2 division) is inconsistent with the code. `RQ2-C02` was selected because the base labels a correct combinatorial function as functional, the trace matches three stored assertions, and all four fine-tunes return correct. The two cases have different base error types, tasks and generators.

Rejected A candidates:

- `HumanEval/36:860c543d...:qwen3.8:27b`: base syntax, all fine-tunes correct, but the raw candidate is an unindented completion body with a top-level `return`. The base reading is defensible on the raw snippet, so this is a task-format convention case rather than a clean false alarm.
- `HumanEval/112:9f838249...:muse-glimmer:30b`: the same completion-body mechanism; weighted-mf1 also stays syntax, so the correction is not uniform.
- `Mbpp/788:7bc702ca...:glm-4.7-flash:latest`: base functional on correct code, but the body is a single tuple expression and the case has less traceable behavior than C02's three base inputs.

### B: new failure detected (13 eligible)

`RQ2-C03` was selected because the code has a directly observable defect (missing end anchor in `a.*b`), two fine-tunes return the reference functional label, and the stored evidence includes genuine base-stage mismatches. The case also exposes a harness artifact on one stored line, which is documented rather than hidden.

Rejected B candidates:

- `Mbpp/607:5797da6b...:devstral-small-2:24b`: plus-only failure; the stored mismatch is a return-shape difference (`expected None, got (None, None, None)`), less crisp than a regex anchor.
- `HumanEval/49:321f5483...:gemma3:4b`: reference functional, but the fine-tune alerts are runtime. The alert type does not match the reference label, which weakens the reading.
- `Mbpp/308:25433454...:gemma4:31b`: reference runtime, fine-tune alerts functional; same type mismatch.
- `Mbpp/249` candidates: several fine-tunes still miss the failure or change the error type; the split is less informative than C03's functional match.

### C: new false alarm (43 eligible)

`RQ2-C04` was selected because the regression is isolated to one fine-tune, the base and three fine-tunes stay correct, and the stored rationale cites an empty-list scenario that no stored test exercises. The code is correct on all 940 tests.

Rejected C candidates:

- `HumanEval/117:a0e98908...:muse-glimmer:30b`: weighted-mf1 returns syntax because the candidate is an indented completion body without a `def` header. The raw snippet is a body, so the syntax label is defensible for a standalone reading; the case duplicates a format convention.
- `Mbpp/128:31984fda...:qwen2.5-coder:32b`: balanced-acc returns functional on correct code, but the generator duplicates C06 and the rationale is a weaker fit than C04's untested edge case.

### D: newly cleared failure (130 eligible)

`RQ2-C05` was selected because the base correctly names the exact `IndexError` condition, all four fine-tunes return correct, and the trace reproduces the exception on three stored inputs. It is the cleanest D case.

Rejected D candidates:

- `Mbpp/790:90b94397...:devstral-small-2:24b`: base functional, three fine-tunes correct, but the prompt says "every even index contains even numbers" while the reference tests require value parity at every index. The fine-tunes' clearing is consistent with the literal prompt, so the "regression" reading is contestable.
- `Mbpp/427:e5d31468...:qwen3.8:27b`: base functional, all fine-tunes correct, but the plus inputs are malformed dates outside the stated `yyyy-mm-dd` format, so the reference failure is test-input driven.
- `Mbpp/7:c10473e0...:muse-glimmer:30b`: only two fine-tunes clear the failure, a weaker split than C05.

### E: persistent weakness (46 eligible)

`RQ2-C06` was selected because the defect is a deterministic API error, the reference is runtime, and no detector names runtime. The base gives a functional alert; all four fine-tunes say correct.

Rejected E candidates:

- `HumanEval/163:2bce3a5d...:gemma3:4b`: the stored evidence is `Timeout` with no failing input. The failing input is not observable, and timeout is folded into runtime.
- `Mbpp/427:c3ad0e68...:gemma4:31b`: reference runtime `ValueError: too many values to unpack`; all detectors miss runtime, but C06's nonexistent `math.min` attribute is a simpler, more direct defect.
- `Mbpp/77:f8903f4f...:qwen2.5-coder:7b`: reference runtime `ValueError: invalid literal for int()`, but the base already gives a functional alert and the generator duplicates C01 and C04.

## Empty strata and overlaps

No stratum is empty. B is the smallest at 13 candidates. E overlaps D by construction. `RQ2-C06` is eligible in both: it has a base alert (functional) and fine-tunes that predict `{correct}`, but its base alert type does not match the reference runtime label. It is assigned to E to represent the shared runtime blind spot, while C05 represents D with a base alert that matches the reference runtime label.

## Verification performed

- Every selected candidate was checked against its stratum definition by the script; the script aborts if a case no longer satisfies the rule.
- Every selected candidate key was resolved to `dataset_base.json` by `sha1(code)`, task and generator.
- The base and quoted fine-tune rows were located in `evaluation_results.jsonl` by `model_id` and `sample_index`; each stored `predicted_levels` list was compared with the corresponding canonical row before writing.
- The oracle-normalized code was rebuilt with the repository extractor and compiled. All six cases compile.
- The six functions were executed in a short-lived subprocess on stored failing inputs or stored base inputs. The traces are in the evidence files and are the basis for the "what the code actually does" statements.
- The C03 stored evidence line for `input=['']` was checked against execution and does not reproduce. The cause is the Phase-1 harness `_OUTPUT_NOT_NONE_TASKS` behavior, not the candidate code. The registry quotes only the two genuine base-input lines and points to the evidence file for the artifact.

## Limitations

- The packet is descriptive. It does not estimate a causal effect of fine-tuning, and it does not isolate which training choice (data balance, loss weighting, checkpoint selection) produced a change.
- The three replicas are identical requests, so the unanimity reported here is consistency, not independent replication.
- Detector rationales are model output. They are quoted to show what the model said, not to verify why it said it. Mechanism status is stated separately in each case.
- Reference labels were not re-derived. The packet relies on the stored EvalPlus labels except where execution revealed a specific inconsistency (C03). The C03 label remains supported by two genuine base-input failures.
- One model-candidate cell has an empty prediction; it is treated as no alert and is not selected.
