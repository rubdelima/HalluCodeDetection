"""Single Rich Live dashboard rendered exclusively from ``RunState``.

The dashboard owns no data: it never recomputes metrics, reads the keyboard or
writes to the console outside Rich. One ``Live`` instance is created by
``open`` on the main thread, updated by ``render`` and stopped by ``close``.
"""

from __future__ import annotations

from typing import Any

from hallucode.observability.state import RunState


def _short(value: str, width: int = 64) -> str:
    """Middle-truncate long paths so they cannot break the panel width."""
    if len(value) <= width:
        return value
    head = (width - 3) // 2
    return value[:head] + "..." + value[-(width - 3 - head):]


class Dashboard:
    """One live panel; callers must create it on the thread that owns stdout."""

    def __init__(self, refresh_per_second: float = 8.0):
        if refresh_per_second <= 0:
            raise ValueError("refresh_per_second must be positive")
        self.refresh_per_second = float(refresh_per_second)
        self._live: Any = None

    def open(self) -> None:
        if self._live is not None:
            return
        from rich.live import Live

        self._live = Live(self._placeholder(), refresh_per_second=self.refresh_per_second)
        self._live.start()

    def render(self, state: RunState) -> None:
        if self._live is not None:
            self._live.update(self._renderable(state))

    def close(self) -> None:
        live, self._live = self._live, None
        if live is not None:
            live.stop()

    @staticmethod
    def _placeholder() -> Any:
        from rich.text import Text

        return Text("starting...", style="dim")

    @staticmethod
    def _renderable(state: RunState) -> Any:
        from rich.panel import Panel
        from rich.table import Table

        grid = Table.grid(padding=(0, 2))
        grid.add_column(style="bold", no_wrap=True)
        grid.add_column(overflow="fold")
        progress = str(state.completed) + (f" / {state.total}" if state.total else "")
        grid.add_row("activity", state.activity or "run")
        grid.add_row("model", state.model or "not loaded")
        grid.add_row("completed", progress)
        grid.add_row("in flight", str(state.in_flight))
        grid.add_row("failures", str(state.failed))
        grid.add_row("retries", str(state.retries))
        if state.cycles:
            grid.add_row("cycles", str(state.cycles))
        grid.add_row("elapsed", f"{state.elapsed_s:.1f} s")
        grid.add_row("rate", f"{state.rate:.2f}/s" if state.rate is not None else "-")
        grid.add_row("log", _short(state.log_path or "-"))
        if state.current:
            grid.add_row("current", state.current)
        if state.message:
            grid.add_row("message", state.message)
        if state.totals:
            totals = ", ".join(f"{key}={state.totals[key]}" for key in sorted(state.totals))
            grid.add_row("totals", totals)
        return Panel(grid, title=state.activity or "run", title_align="left", border_style="blue")
