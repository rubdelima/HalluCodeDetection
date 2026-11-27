# RQ3 case analysis

Ten audited cases across the three settings. Every case was checked against the stored code,
reference evidence, per-detector predictions, tool text and raw responses. Evidence files are in
`cases/evidence/`; the registry is `RQ3-case-registry.csv`.

## A. Standalone / feedback cases

### RQ3-S1 — compilation corrects a missed syntax failure
HumanEval/103, `deepseek-v4.1-flash`. Reference `syntax`; before `{correct}`; after `{syntax}`.
The response is a body fragment whose indentation breaks at line 16; the compiler text reports
`IndentationError: unindent does not match any outer indentation level`. The detector accepted the
program without the feedback and rejected it with the feedback. Observed mechanism: the stored raw
response is not valid standalone Python and the compiler says so.

### RQ3-S2 — a correct runtime diagnosis survives without any Pyright warning
Mbpp/160, `devstral-small-2:24b`. Reference `{functional, runtime}`; before `{runtime}`; after
`{functional, runtime}`; compile and Pyright report no problem. The model changes the label set but
keeps the runtime diagnosis. Counterexample to "no warning means the model drops runtime". Partially
harmful for exact agreement, useful for failure detection.

### RQ3-S3 — Pyright uniquely contributes a runtime detection
HumanEval/130, `gemma3:4b`. Reference `{functional, runtime}`; before `{functional}`; after
`{runtime}`. Pyright reports a mapped runtime diagnostic; the model adopts it. The tool added a
runtime alert the model had missed, but the model still misses functional and loses the functional
label it had. This is the clearest unique-tool detection in the cohort.

### RQ3-S4 — a misleading static diagnostic causes a regression
HumanEval/1, `gemma4:31b`. Reference `{correct}`; before `{correct}`; after `{runtime}`. Pyright
reports `reportUndefinedVariable: "List" is not defined`, because the stored candidate uses `List`
without the import that the oracle supplies in its prompt. The model turns a false static warning
into a runtime accusation. Observed: the warning exists; the reference passes the suite.

### RQ3-S5 — correct compile evidence removes over-labelling
HumanEval/99, `glm-4.7-flash:latest`. Reference `{syntax}`; before `{functional, runtime, syntax}`;
after `{syntax}`. The compiler reports the indentation failure; the model keeps the syntax label and
drops the unsupported functional and runtime labels. Exact agreement improves although the failure
itself was already flagged before.

### RQ3-S6 — a regression with no tool signal at all
HumanEval/108, `google/gemma-3-4b-it`. Reference `{correct}`; before `{correct}`; after
`{functional}`; compile and Pyright are clean. No static evidence explains the change. This bounds
the claim that feedback effects are mediated by diagnostic content.

### RQ3-S10 — clean to both static tools, failing the tests
HumanEval/109, `google/gemma-4-E2B-it`. Reference `{functional}`; before and after `{functional}`;
compile and Pyright clean. The defect is only visible to the suite. Static analysis cannot be a
functional oracle, and a clean static report is not a correctness proof.

## B. Revision cases

### RQ3-R1 — revision fixes a runtime failure
HumanEval/0, `gpt-oss:20b`, direct protocol, 2 cycles. Initial `{runtime}` (missing
`from typing import List`, so `List` is undefined at call time); final `{correct}` with the import
added and the function body unchanged in logic. Observed mechanism from the two stored versions.

### RQ3-R2 — revision introduces a syntax failure
Mbpp/585, `muse-glimmer:30b`, direct protocol. Initial `{correct}`; final `{syntax}` with
`SyntaxError: '{' was never closed (line 2)` and a failed compile. Revision can regress a program
that was already right.

### RQ3-R3 — revision fixes the static diagnostic and keeps a functional defect
HumanEval/100, `ornith-1.5:35b`, direct protocol. Initial `{syntax}`, final `{functional}`; final
compile and Pyright are clean. The model fixes the reported static problem, passes both tools, and
still fails the tests. This is the strongest evidence that the protocol can trade a visible static
failure for an invisible functional one.

## Recommendation for the paper

Use five cases, one per function: S1 or S5 (compiler corrects a syntax judgment), S4 (a false static
warning causes harm), S3 (unique Pyright contribution), R3 (static clean, functional failure), and
R2 or R1 (revision regression or correction). S2 and S10 are the counterexamples: keep S2 if the
narrative claims models drop runtime without warnings, and S10 if the narrative claims static
analysis is sufficient. S6 shows that not every feedback effect has a tool cause.
