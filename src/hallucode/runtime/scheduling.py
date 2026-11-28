"""Bounded, ordered and cancellation-aware execution of per-item workers."""

from __future__ import annotations

import threading
from collections.abc import Callable, Iterable
from concurrent.futures import Future, ThreadPoolExecutor, as_completed
from typing import Any

from hallucode.observability import events as ev


def _unit(item: object) -> Any:
    return item if isinstance(item, (str, int, float)) else str(item)


def _emit(on_event: Callable[..., None] | None, kind: str, **data: Any) -> None:
    if on_event is not None:
        on_event(kind, **data)


def run_bounded[T, R](
    items: Iterable[T],
    worker: Callable[[T], R],
    concurrency: int = 1,
    on_event: Callable[..., None] | None = None,
    cancel: threading.Event | None = None,
) -> list[tuple[T, R | Exception]]:
    """Run ``worker`` over ``items`` with at most ``concurrency`` in flight.

    Results are ``(item, value_or_exception)`` in input order, including only
    submitted items. One failing item never stops the others. When ``cancel``
    is set, no new item is submitted and finished results are preserved.
    ``on_event`` is called only from the calling thread as
    ``on_event(kind, **data)``; it is never called from worker threads.
    """
    if concurrency < 1:
        raise ValueError("concurrency must be >= 1")
    results: dict[int, tuple[Any, Any]] = {}
    pending: dict[Future, tuple[int, Any]] = {}
    iterator = iter(enumerate(items))

    def submit_next(executor: ThreadPoolExecutor) -> bool:
        if cancel is not None and cancel.is_set():
            return False
        for index, item in iterator:
            pending[executor.submit(worker, item)] = (index, item)
            _emit(on_event, ev.REQUEST_STARTED, unit=_unit(item), index=index)
            return True
        return False

    with ThreadPoolExecutor(max_workers=concurrency, thread_name_prefix="bounded") as executor:
        for _ in range(concurrency):
            if not submit_next(executor):
                break
        while pending:
            future = next(as_completed(tuple(pending)))
            index, item = pending.pop(future)
            try:
                value: Any = future.result()
            except Exception as error:  # noqa: BLE001 - item isolation is the contract
                results[index] = (item, error)
                _emit(on_event, ev.SAMPLE_FAILED, unit=_unit(item), error_type=type(error).__name__)
            else:
                results[index] = (item, value)
                _emit(on_event, ev.REQUEST_FINISHED, unit=_unit(item), index=index)
            submit_next(executor)
    return [results[position] for position in sorted(results)]
