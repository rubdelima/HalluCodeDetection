"""CLI composition for the static-analysis batch."""

from __future__ import annotations

from pathlib import Path

from hallucode.storage.jsonl import write_json_atomic
from hallucode.storage.resume import require_compatible
from hallucode.tools.run import run_static


def _stamp(config) -> dict:
    return {
        "command": "static",
        "tools": list(config.static.tools),
        "split": config.static.split,
        "pyright_python_version": config.static.pyright_python_version,
    }


def run(config, options, session) -> int:
    from hallucode.datasets.records import (
        load_candidate_records,
        load_public_tasks,
        load_task_splits,
        select_split,
    )

    tasks = load_public_tasks(config.data)
    records = select_split(load_candidate_records(config.data), load_task_splits(config.data), config.static.split)
    limit = config.static.limit if options.limit is None else options.limit
    if limit:
        records = records[:limit]
    if not records:
        raise RuntimeError("no candidate selected for static analysis")
    output = Path(session.output_dir) / "results.jsonl"
    state_path = Path(session.output_dir) / "run_state.json"
    stamp = _stamp(config)
    if state_path.exists() and not config.run.overwrite:
        import json

        require_compatible(json.loads(state_path.read_text()), stamp, where="static resume")
    write_json_atomic(state_path, stamp)
    items = [(record.candidate, tasks[record.candidate.task_id]) for record in records]
    counts = run_static(config.static, items, session, output_path=output,
                        resume=not config.run.overwrite)
    session.emit("validation_finished", scored=counts["rows"], skipped=counts["skipped"])
    return 0
