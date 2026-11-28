"""Bounded scheduler and finite retry policy contracts."""

from __future__ import annotations

import threading
import time

import pytest

from hallucode.providers.protocol import BackendError
from hallucode.runtime.retry import call_with_retry
from hallucode.runtime.scheduling import run_bounded


def test_run_bounded_caps_in_flight_and_preserves_input_order():
    lock = threading.Lock()
    active = peak = 0

    def worker(item: int) -> int:
        nonlocal active, peak
        with lock:
            active += 1
            peak = max(peak, active)
        time.sleep(0.01)
        with lock:
            active -= 1
        return item * 2

    results = run_bounded(range(24), worker, concurrency=4)
    assert [value for _, value in results] == [item * 2 for item in range(24)]
    assert peak <= 4
    assert peak >= 2


def test_run_bounded_isolates_a_raising_item():
    def worker(item: int) -> int:
        if item == 3:
            raise ValueError("boom")
        return item

    results = run_bounded(range(5), worker, concurrency=2)
    assert [item for item, _ in results] == list(range(5))
    assert isinstance(results[3][1], ValueError)
    assert results[3][1].args == ("boom",)
    assert [value for _, value in results[:3]] == [0, 1, 2]
    assert results[4][1] == 4


def test_run_bounded_stops_submitting_when_cancelled():
    cancel = threading.Event()
    cancel.set()
    calls: list[int] = []

    def worker(item: int) -> int:
        calls.append(item)
        return item

    assert run_bounded(range(100), worker, concurrency=3, cancel=cancel) == []
    assert calls == []


def test_run_bounded_emits_events_from_the_calling_thread():
    seen: list[tuple[str, dict, str]] = []

    def sink(kind: str, **data) -> None:
        seen.append((kind, data, threading.current_thread().name))

    run_bounded(range(3), lambda item: item, concurrency=2, on_event=sink)
    kinds = [kind for kind, _, _ in seen]
    assert kinds.count("request_started") == 3
    assert kinds.count("request_finished") == 3
    assert {thread for _, _, thread in seen} == {threading.current_thread().name}


def test_retry_retries_only_transient_backend_errors():
    calls: list[int] = []

    def flaky() -> str:
        calls.append(1)
        if len(calls) < 3:
            raise BackendError("temporary", transient=True)
        return "ok"

    delays: list[float] = []
    hooks: list[tuple[str, int, float]] = []
    result = call_with_retry(
        flaky,
        attempts=5,
        backoff_seconds=0.1,
        on_retry=lambda error, attempt, delay: hooks.append((str(error), attempt, delay)),
        sleep=delays.append,
    )
    assert result == "ok"
    assert len(calls) == 3
    assert delays == [0.1, 0.2]
    assert [attempt for _, attempt, _ in hooks] == [1, 2]


def test_retry_exhaustion_raises_after_finite_attempts():
    calls: list[int] = []

    def always() -> str:
        calls.append(1)
        raise BackendError("down", transient=True)

    with pytest.raises(BackendError):
        call_with_retry(always, attempts=3, backoff_seconds=0.5, sleep=lambda _: None)
    assert len(calls) == 3


def test_permanent_backend_error_is_not_retried():
    calls: list[int] = []

    def permanent() -> str:
        calls.append(1)
        raise BackendError("bad key", transient=False)

    with pytest.raises(BackendError):
        call_with_retry(permanent, attempts=3, backoff_seconds=0.1, sleep=lambda _: None)
    assert len(calls) == 1


def test_non_backend_exception_is_not_retried():
    calls: list[int] = []

    def broken() -> str:
        calls.append(1)
        raise RuntimeError("bug")

    with pytest.raises(RuntimeError):
        call_with_retry(broken, attempts=3, backoff_seconds=0.1, sleep=lambda _: None)
    assert len(calls) == 1


def test_retry_rejects_zero_attempts():
    with pytest.raises(ValueError):
        call_with_retry(lambda: "never", attempts=0, backoff_seconds=0.0)
