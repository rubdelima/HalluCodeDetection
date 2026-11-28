# Working rules for this repository

This is the clean implementation repository. The manuscript (LaTeX, PDF,
bibliography, figures) and the editorial packages live elsewhere and are
deliberately absent. Data and model weights have separate rules.

## Commands

```bash
uv run pytest -m "not integration and not training"
uv run pytest tests/integration/test_static.py --live
uv run ruff check src tests analysis
uv run mypy src/hallucode
```

Exit codes are contractual: `0` success, `1` operational failure, `2` invalid
configuration/input, `130` interruption.

## Hard rules

- Every code file stays at or below **200 physical lines** (`tests/test_structure.py`).
  Split by responsibility; never minify, never hide code in strings or `exec`.
- `--help`, `import hallucode` and the analyses must not import torch,
  transformers, trl, peft, bitsandbytes, optuna or evalplus. Import them inside
  the function that needs them.
- Prompts are pure functions in `src/hallucode/prompts/`; parsing is pure and
  lives in `src/hallucode/parsing/`; transports live in
  `src/hallucode/providers/`. A backend never builds prompts, chooses labels or
  renders UI.
- Never put reference labels, EvalPlus tests, canonical solutions or teacher
  rationales into a detector or revision prompt. Only compile/Pyright feedback
  is allowed in the feedback condition.
- The oracle runs in a subprocess. Never execute candidate code inside the CLI
  process, and never re-run EvalPlus inside an analysis command.
- One Rich `Live` per command, owned by the main thread. `--no-ui` and a
  non-TTY environment must produce plain lines and the same files.
- One writer per result file; resume keys come from logical identities, never
  from timestamps or list positions.

## Data and model protection

- `data/raw/*.tar.gz` are versioned scientific inputs. Do not rewrite them to
  make a metric match; a new collection goes to a new package.
- `data/processed/`, `runs/`, `models/`, `checkpoints/` and `.env` are ignored
  and never committed. Do not add exceptions or `.gitkeep` files there.
- No weight, adapter, merged model, checkpoint, cache or secret may enter git.
  `trained/...` IDs resolve to `local_path` entries that you must obtain
  yourself; nothing is downloaded automatically.
- Retry and retention only act on rows/files created by the current run.
  Never delete model caches, other experiments, or user files.

## Reproducibility

- A new scientific condition (loss, sampling, split, prompt, tool set, protocol)
  needs its own study/output directory. Resume refuses an incompatible
  configuration instead of mixing rows.
- Report the configuration file, resolved model IDs, seed and output directory
  when publishing a run. A zero exit code is not proof that every sample
  completed: check row counts, statuses and coverage.
