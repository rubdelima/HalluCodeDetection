"""Small typed events shared by services, scheduler and the dashboard."""

from __future__ import annotations

import queue
import time
from dataclasses import dataclass, field

RUN_STARTED = "run_started"
MODEL_LOADING = "model_loading"
MODEL_READY = "model_ready"
REQUEST_STARTED = "request_started"
REQUEST_RETRY = "request_retry"
REQUEST_FINISHED = "request_finished"
TOOLS_FINISHED = "tools_finished"
CYCLE_FINISHED = "cycle_finished"
TRAINING_STEP = "training_step"
VALIDATION_FINISHED = "validation_finished"
RECORD_SAVED = "record_saved"
SAMPLE_FAILED = "sample_failed"
CHECKPOINT_SAVED = "checkpoint_saved"
RUN_FINISHED = "run_finished"
RUN_INTERRUPTED = "run_interrupted"


@dataclass(frozen=True)
class Event:
    kind: str
    data: dict = field(default_factory=dict)
    minted: float = field(default_factory=time.monotonic)

    def get(self, name: str, default=None):
        return self.data.get(name, default)


def event(event_kind: str, /, **data) -> Event:
    """Build an event. ``event_kind`` is positional-only so a payload may contain ``kind``."""
    return Event(kind=event_kind, data=data)


class EventQueue:
    """Bounded hand-off between workers/commands and the single renderer."""

    def __init__(self, maxsize: int = 4096):
        self._queue: queue.Queue[Event] = queue.Queue(maxsize=maxsize)
        self.dropped = 0
        self.closed = False

    def emit(self, event_item: Event) -> None:
        if self.closed:
            return
        try:
            self._queue.put_nowait(event_item)
        except queue.Full:
            self.dropped += 1

    def drain(self, limit: int = 256) -> list[Event]:
        items: list[Event] = []
        while len(items) < limit:
            try:
                items.append(self._queue.get_nowait())
            except queue.Empty:
                break
        return items

    def close(self) -> None:
        self.closed = True
