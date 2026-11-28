"""CLI composition for the single and dual revision protocols."""

from __future__ import annotations

import sys


def _load_tasks(config, task_limit: int | None):
    from hallucode.datasets.benchmarks import load_benchmarks
    from hallucode.datasets.records import load_public_tasks

    names = tuple(config.revision.benchmarks)
    specs = [spec for spec in load_public_tasks(config.data).values() if spec.benchmark in names]
    if task_limit:
        specs = specs[:task_limit]
    oracle_tasks = load_benchmarks(names, tuple(spec.task_id for spec in specs))
    return [oracle_tasks[spec.task_id] for spec in specs if spec.task_id in oracle_tasks]


def run(config, options, session) -> int:
    """Compose `config.revision`, select tasks and freeze one oracle call per candidate."""
    from hallucode.oracle.runner import evaluate
    from hallucode.revision.run import run_revision

    try:
        task_limit = options.limit or config.revision.task_limit
        tasks = _load_tasks(config, task_limit)
        if not tasks:
            raise RuntimeError("no revision task selected; check revision.benchmarks and data files")
        summary = run_revision(
            config,
            options.models,
            session,
            protocol=config.revision.protocol,
            task_limit=task_limit,
            oracle=evaluate,
            tasks=tasks,
            resume=not config.run.overwrite,
        )
        session.emit("run_finished", rows=summary["rows"], skipped=summary["skipped"],
                     failed=summary["failed"], output=summary["output"])
        session.pump()
        return 0
    except Exception as exc:  # noqa: BLE001 - CLI contract: operational failure is exit 1
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        session.emit("sample_failed", kind=type(exc).__name__, error=str(exc)[:500])
        session.pump()
        return 1
