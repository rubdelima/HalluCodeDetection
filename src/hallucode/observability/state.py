"""Event reduction and plain-text summaries for the panel and no-TTY mode.

Pure: it never touches Rich, the console or the log file.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from pathlib import Path

from hallucode.observability import events as ev

_TOTALS = ("total", "total_planned", "planned", "n_total")
_UNITS = ("unit", "task_id", "candidate_id", "trial", "key", "sample")


@dataclass(frozen=True)
class RunState:
    """Everything the renderers need, derived only from observed events."""

    activity: str = ""
    model: str | None = None
    completed: int = 0
    failed: int = 0
    in_flight: int = 0
    retries: int = 0
    cycles: int = 0
    current: str | None = None
    message: str | None = None
    total: int = 0
    totals: dict[str, int] = field(default_factory=dict)
    log_path: str | None = None
    elapsed_s: float = 0.0
    status: str = "running"
    started_at: float | None = None

    @property
    def rate(self) -> float | None:
        """Completed units per second, only when the counts support it."""
        if self.elapsed_s <= 0 or self.completed <= 0:
            return None
        return self.completed / self.elapsed_s


def reduce_events(state: RunState | None, events: Iterable[ev.Event]) -> RunState:
    """Fold ``events`` into ``state`` (or a fresh state when ``None``)."""
    current = state if state is not None else RunState()
    for item in events:
        current = _apply(current, item)
    return current


def _first(data: dict, names: tuple[str, ...]) -> object | None:
    matches = [data[name] for name in names if data.get(name) not in (None, "")]
    return matches[0] if matches else None


def _int(value: object | None) -> int | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        return value
    return int(value) if isinstance(value, str) and value.strip().isdigit() else None


def _num(value: object | None) -> float | None:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def _text(value: object | None) -> str | None:
    return (str(value).strip() or None) if value is not None else None


def _apply(state: RunState, item: ev.Event) -> RunState:
    data = item.data or {}
    started = state.started_at if state.started_at is not None else item.minted
    elapsed = _num(data.get("elapsed_s"))
    bucket = str(data.get("kind") or data.get("status") or item.kind)
    totals = dict(state.totals)
    totals[bucket] = totals.get(bucket, 0) + 1
    elapsed_s = elapsed if elapsed is not None else round(item.minted - started, 3)
    changes: dict = {"totals": totals, "started_at": started, "elapsed_s": elapsed_s}
    kind = item.kind
    if kind == ev.RUN_STARTED:
        activity = _text(data.get("activity")) or state.activity
        total = _int(_first(data, _TOTALS))
        changes["activity"] = activity
        output_dir = data.get("output_dir")
        if data.get("log_path") or output_dir:
            suffix = Path("logs") / f"{activity or 'run'}.log"
            changes["log_path"] = _text(data.get("log_path")) or str(Path(str(output_dir)) / suffix)
        changes["message"] = "started"
        changes["total"] = total if total is not None else state.total
    elif kind == ev.MODEL_LOADING:
        model = _text(data.get("model") or data.get("model_id") or data.get("backend"))
        changes["model"] = changes["current"] = model or state.current or state.model
        changes["message"] = f"loading {model}" if model else "loading model"
    elif kind == ev.MODEL_READY:
        model = _text(data.get("model") or data.get("model_id"))
        changes["model"] = model or state.model
        changes["message"] = f"model ready: {model}" if model else "model ready"
    elif kind == ev.REQUEST_STARTED:
        changes["in_flight"] = state.in_flight + 1
        changes["current"] = _text(_first(data, _UNITS)) or state.current
        changes["model"] = _text(data.get("model") or data.get("model_id")) or state.model
    elif kind == ev.REQUEST_RETRY:
        attempt = _int(data.get("attempt"))
        delay = _num(data.get("delay_s", data.get("delay", data.get("backoff_seconds"))))
        reason = _text(data.get("reason") or data.get("error")) or "transient error"
        changes["retries"] = state.retries + 1
        changes["message"] = (f"retry {attempt}" if attempt else "retry")
        if delay is not None:
            changes["message"] += f" after {delay:.1f}s"
        changes["message"] += f": {reason}"
    elif kind == ev.REQUEST_FINISHED:
        changes["in_flight"] = max(0, state.in_flight - 1)
    elif kind == ev.TOOLS_FINISHED:
        parts = [part for part in (_text(data.get("tool")), _text(data.get("status"))) if part]
        changes["message"] = "tool " + ", ".join(parts) if parts else "tools finished"
    elif kind == ev.CYCLE_FINISHED:
        cycle = _int(data.get("cycle"))
        decision = _text(data.get("decision"))
        changes["cycles"] = max(state.cycles + (0 if cycle else 1), cycle or 0)
        message = f"cycle {cycle or state.cycles + 1}"
        changes["message"] = message + (f": {decision}" if decision else "")
    elif kind == ev.TRAINING_STEP:
        step = _int(data.get("step") or data.get("optimizer_step"))
        loss, lr = _num(data.get("loss")), _num(data.get("lr", data.get("learning_rate")))
        parts = [f"step {step}" if step is not None else "training"]
        if loss is not None:
            parts.append(f"loss {loss:.4f}")
        if lr is not None:
            parts.append(f"lr {lr:.2e}")
        changes["current"] = changes["message"] = " ".join(parts)
    elif kind == ev.VALIDATION_FINISHED:
        count, metrics = _int(data.get("count") or data.get("n")), data.get("metrics")
        pairs = [f"{k}={metrics[k]}" for k in sorted(metrics)] if isinstance(metrics, dict) else []
        label = f"validation {count}" if count is not None else "validation finished"
        changes["message"] = label + (f": {', '.join(pairs)}" if pairs else "")
    elif kind == ev.RECORD_SAVED:
        status = _text(data.get("status"))
        changes["completed"] = state.completed + 1
        changes["message"] = "saved" + (f" ({status})" if status else "")
    elif kind == ev.SAMPLE_FAILED:
        unit = _text(_first(data, _UNITS))
        error = _text(data.get("error_type") or data.get("error")) or "failure"
        changes["failed"] = state.failed + 1
        changes["message"] = f"failed {unit}: {error}" if unit else f"failed: {error}"
    elif kind == ev.CHECKPOINT_SAVED:
        path = _text(data.get("path") or data.get("adapter_path"))
        changes["message"] = f"checkpoint {path}" if path else "checkpoint saved"
    elif kind in (ev.RUN_FINISHED, ev.RUN_INTERRUPTED):
        changes["in_flight"] = 0
        changes["current"] = None
        changes["status"] = "finished" if kind == ev.RUN_FINISHED else "interrupted"
        changes["message"] = changes["status"]
    return replace(state, **changes)


def summarise(event_item: ev.Event) -> str | None:
    """One deterministic plain line for non-TTY output, or ``None``."""
    data = event_item.data or {}
    kind = event_item.kind
    if kind in (ev.REQUEST_STARTED, ev.REQUEST_FINISHED):
        return None
    if kind == ev.RUN_STARTED:
        total = _int(_first(data, _TOTALS))
        line = f"run {_text(data.get('activity')) or 'run'} started"
        return line + (f" (total {total})" if total is not None else "")
    if kind == ev.RUN_FINISHED:
        return "run finished"
    if kind == ev.RUN_INTERRUPTED:
        return "run interrupted"
    if kind == ev.RECORD_SAVED:
        unit, status = _text(_first(data, _UNITS)), _text(data.get("status"))
        return "saved" + (f" {unit}" if unit else "") + (f" ({status})" if status else "")
    return _apply(RunState(), event_item).message


def summary_text(state: RunState) -> str:
    """Final multi-line summary; deterministic for a given state."""
    total = f" / {state.total}" if state.total else ""
    lines = [
        f"Run: {state.activity or 'run'} [{state.status}]",
        f"  completed : {state.completed}{total}",
        f"  in flight : {state.in_flight}",
        f"  failures  : {state.failed}",
        f"  retries   : {state.retries}",
        f"  cycles    : {state.cycles}",
    ]
    if state.model:
        lines.append(f"  model     : {state.model}")
    lines.append(f"  elapsed   : {state.elapsed_s:.1f} s")
    if state.log_path:
        lines.append(f"  log       : {state.log_path}")
    if state.totals:
        totals = ", ".join(f"{key}={state.totals[key]}" for key in sorted(state.totals))
        lines.append(f"  totals    : {totals}")
    return "\n".join(lines)
