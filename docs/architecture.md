# Architecture

```text
cli -> application -> activity command (run/generation, detection, tools, training, revision)
activity -> domain + storage + runtime + providers + prompts + parsing + tools/oracle
providers/tools -> external libraries and shared types
training -> datasets + hf_loading + metrics
analysis -> readers + metrics            (never training or LLM services)
observability -> events/state            (never scientific executors)
domain/config -> light types             (no GPU, no Rich, no network)
```

`domain/` holds frozen value types; `config/` holds the strict YAML schema;
`storage/` owns JSONL durability and resume; `runtime/` owns the session,
bounded scheduling and retry; `observability/` turns small events into state,
one Rich panel and log files. Scientific services receive their dependencies as
arguments, so a backend or oracle can be replaced by a test double without
touching globals.

## Identity and contracts

| Type | Contains | Never carries |
|---|---|---|
| `TaskSpec` | task id, benchmark, prompt, entry point, signature, completion mode | tests, canonical solution, expected values |
| `OracleTask` | `TaskSpec` + test code, inputs, tolerances | — (never passed to a provider) |
| `Candidate` | id, task, generator, delivered response, response index | labels |
| `CandidateSource` | recovered/adapted code for tools and the oracle | — |
| `ReferenceOutcome` | four labels, base/plus success, counts, exception/stage | — (never in detection/revision prompts) |
| `Prediction` | detector, candidate, response index, labels, status, raw text | ground truth |
| `ToolResult` / `StaticFeedback` | tool, status, findings, duration, rendered text | inferred Correct |
| `RevisionRound` / `RevisionResult` | cycle, code, feedback, decision, final code | execution results during the loop |

Labels are `correct`, `functional`, `runtime`, `syntax`. `functional` and
`runtime` can co-occur; `correct` is exclusive of any error and means "passed
the available tests". The historical `syntax` class also contains delivery and
format failures and `runtime` contains timeouts; the frozen data keeps that
convention, and it is not silently relabelled.

Candidate identity is logical, never positional: a generation row is keyed by
task + generator + response index, a rationale by candidate + teacher, a
prediction by candidate + detector + response index + condition, a tool result
by candidate + tool, a trial by study + concrete parameters. The legacy
`sample_index` exists only for reading the frozen files and is translated once
by `storage/legacy.py`.

## Parsing policy

`{"levels": []}` is an explicit "no error" answer and normalises to
`correct`. Empty text, missing JSON and a missing `levels` key are **different**
statuses (`empty_response`, `parse_error`) and keep the raw response. Unknown
labels produce `invalid_labels` and also keep the raw text. A teacher rationale
may fall back to its primary label; the fallback is recorded, never presented as
valid JSON from the model. An aggregated empty set after per-label voting is a
legitimate outcome and is not normalised to `correct`.

## Detection

One service (`detection/run.py`) serves both conditions: `feedback=None` is the
plain condition, a `StaticFeedback` is the assisted one. The request builder
accepts only the public task, the delivered response and optional feedback.
Ground truth is attached after the prediction, for metrics only.

## Detection vs. revision

Feedback detection never repairs code: compile + Pyright then one judgement.
Revision is a small state machine with two protocols; it never sees tests during
the loop, and the oracle runs once, after the final candidate is frozen.

## Persistence, resume and failure

- JSONL per activity, one writer, flush policy explicit, close in `finally`.
- An invalid line in the middle of a file is an error naming path and line. A
  trailing partial line produced by the current run is quarantined to
  `<file>.corrupt.jsonl` before the next append; frozen inputs are never edited.
- Resume reads the latest version per logical key, so a retried row replaces the
  earlier one without double counting. Only `status == "ok"` counts as complete.
- The run compares the effective parameters with `run_state.json` and refuses
  to resume into an incompatible configuration.
- Errors are separated: `backend_error`, `parse_error`, `invalid_labels`,
  `empty_response`, `infra_error` (tools/oracle) and `not_run` (skipped tool).
  A provider timeout is not a scientific prediction; a skipped Pyright is not a
  clean result.
- Ctrl+C stops submitting, persists finished rows, closes writers/backends/logs
  and returns `130`.

## Observability

One `RunSession` per command owns the output directory, the log file, the event
queue and the renderer. Activities and workers emit typed events
(`request_started`, `tools_finished`, `cycle_finished`, `training_step`,
`record_saved`, `sample_failed`, `validation_finished`, ...). A single Rich
`Live` renders the derived state on the main thread; with `--no-ui` or without a
TTY the same events become plain lines and the same files are written. Logs use
`QueueHandler`/`QueueListener`, are per session, and redact secrets.

## Completion and exit codes

`0` success, `1` operational failure, `2` invalid configuration/input, `130`
interruption. `run.strict: true` turns sample failures into exit code `1`. No
command reports success when zero models were selected, every trial failed or
no sample was scored.
