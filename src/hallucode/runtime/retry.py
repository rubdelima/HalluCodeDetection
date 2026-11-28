"""Shared finite retry policy for transient backend failures."""

from __future__ import annotations

import time
from collections.abc import Callable

from hallucode.providers.protocol import BackendError

RetryHook = Callable[[BackendError, int, float], None]


def call_with_retry[T](
    fn: Callable[[], T],
    *,
    attempts: int,
    backoff_seconds: float,
    on_retry: RetryHook | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> T:
    """Call ``fn``, retrying only :class:`BackendError` with ``transient=True``.

    Permanent backend errors (bad auth, unknown model) and every non-backend
    exception propagate immediately. At most ``attempts`` calls happen and the
    delay grows exponentially; ``sleep`` is injectable so tests never wait.
    ``on_retry(error, attempt, delay)`` runs before each planned retry.
    """
    if attempts < 1:
        raise ValueError("attempts must be >= 1")
    for attempt in range(1, attempts + 1):
        try:
            return fn()
        except BackendError as error:
            if not getattr(error, "transient", False) or attempt >= attempts:
                raise
            delay = float(backoff_seconds) * (2 ** (attempt - 1))
            if on_retry is not None:
                on_retry(error, attempt, delay)
            sleep(delay)
    raise AssertionError("retry loop exited without returning or raising")
