"""One observable session per command: files, logs, events and cleanup."""

from __future__ import annotations

import json
import signal
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Self

from hallucode.config.common import RunConfig, UiConfig
from hallucode.observability.events import EventQueue, event


class Interrupted(RuntimeError):
    """Ctrl+C turned into a value the command can persist before exiting."""


class RunSession:
    """Owns the output directory, the log file, the event queue and the renderer."""

    def __init__(self, run: RunConfig, ui: UiConfig, *, resolved_config: dict | None = None):
        self.run = run
        self.ui = ui
        self.output_dir = Path(run.output_dir)
        self.events = EventQueue()
        self.log_path = self.output_dir / "logs" / f"{run.name}.log"
        self.state: Any = None
        self._dashboard: Any = None
        self._log_handle: Any = None
        self._started = time.monotonic()
        self._print_every = 25
        self._seen = 0
        self._resolved_config = resolved_config or {}
        self.interrupted = False

    # -- lifecycle ---------------------------------------------------------
    def __enter__(self) -> Self:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        from hallucode.observability.logging import open_logging

        self._log_handle = open_logging(self.log_path, level=self.ui.log_level, run=self.run.name)
        from hallucode.observability.state import RunState

        self.state = RunState(activity=self.run.name)
        if self._resolved_config:
            self.write_resolved_config()
        self.emit(
            "run_started",
            activity=self.run.name,
            output_dir=str(self.output_dir),
            log_path=str(self.log_path),
        )
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        try:
            self.finish("run_interrupted" if (exc_type is Interrupted or self.interrupted) else "run_finished")
        finally:
            if self._dashboard is not None:
                self._dashboard.close()
            if self._log_handle is not None:
                self._log_handle.close()
            self.events.close()

    @contextmanager
    def catching_interrupt(self) -> Iterator[None]:
        """Map SIGINT to Interrupted so completed rows are persisted first."""
        previous = signal.getsignal(signal.SIGINT)

        def handler(signum, frame):  # pragma: no cover - signal path
            self.interrupted = True
            raise Interrupted("interrupted by user")

        signal.signal(signal.SIGINT, handler)
        try:
            yield
        finally:
            signal.signal(signal.SIGINT, previous)

    # -- output ------------------------------------------------------------
    def write_resolved_config(self) -> None:
        target = self.output_dir / "config.yaml"
        target.write_text(json.dumps(self._resolved_config, indent=2, default=str) + "\n", encoding="utf-8")

    def logger(self, name: str = "hallucode"):
        if self._log_handle is None:
            import logging

            return logging.getLogger(name)
        return self._log_handle.logger(name)

    def emit(self, event_kind: str, **data) -> None:
        item = event(event_kind, **data)
        self.events.emit(item)
        logger = self.logger()
        logger.debug("%s %s", event_kind, data)
        self._seen += 1
        if self._seen % self._print_every == 0 or event_kind.startswith("run_"):
            self.pump()

    def pump(self) -> None:
        """Drain pending events into state and the single renderer (main thread)."""
        batches = self.events.drain()
        if not batches:
            return
        from hallucode.observability.state import reduce_events

        self.state = reduce_events(self.state, batches)
        if self._render_enabled():
            if self._dashboard is None:
                from hallucode.observability.dashboard import Dashboard

                self._dashboard = Dashboard(refresh_per_second=self.ui.refresh_per_second)
                self._dashboard.open()
            self._dashboard.render(self.state)
        else:
            self._print_lines(batches)

    def _render_enabled(self) -> bool:
        return not self.ui.no_ui and sys.stdout.isatty()

    def _print_lines(self, batches) -> None:
        from hallucode.observability.state import summarise

        for item in batches:
            line = summarise(item)
            if line:
                print(line, flush=True)

    def elapsed(self) -> float:
        return time.monotonic() - self._started

    def finish(self, kind: str) -> None:
        self.emit(kind, elapsed_s=round(self.elapsed(), 3))
        if self._render_enabled() and self._dashboard is not None:
            self._dashboard.close()
            self._dashboard = None
        from hallucode.observability.state import summary_text

        print(summary_text(self.state), flush=True)
        logger = self.logger()
        logger.info("session finished: %s", kind)
