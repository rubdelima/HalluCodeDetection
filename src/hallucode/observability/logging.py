"""Per-session file logging: queue listener, adapter context and redaction.

Workers submit records to a queue; a listener thread owns the only disk
handler, so logging never blocks an inference/tool thread. Every session gets
its own logger, handler and file, and ``close`` removes all of them.
"""

from __future__ import annotations

import itertools
import logging
import logging.handlers
import queue
import re
import traceback
from pathlib import Path

_FORMAT = "%(asctime)s %(levelname)-7s %(run)s %(component)s %(threadName)s | %(message)s"
_COUNTER = itertools.count(1)

_BEARER = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/\-]{8,}=*")
_AUTH = re.compile(r"(?i)\b(Authorization\s*[:=]\s*)(?!Bearer\b)[^\s,;]+")
_ENV = re.compile(
    r"\b((?:[A-Z][A-Z0-9_]*)?(?:KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL)[A-Z0-9_]*"
    r"|[a-z][a-z0-9_]*(?:key|token|secret)[a-z0-9_]*)"
    r"(\s*[\"']?\s*[=:]\s*[\"']?)([^\s\"',;)\]}]+)"
)
_KNOWN = re.compile(r"\b(?:sk|hf|ghp|gho|ghs|xox[baprs])[-_][A-Za-z0-9_\-]{8,}\b")


def redact(text: str) -> str:
    """Mask secret values while keeping the surrounding operational context."""
    if not text:
        return text
    text = _BEARER.sub("Bearer ***", text)
    text = _AUTH.sub(lambda match: match.group(1) + "***", text)
    text = _ENV.sub(lambda match: match.group(1) + match.group(2) + "***", text)
    return _KNOWN.sub("***", text)


class SecretFilter(logging.Filter):
    """Scrub messages, arguments and pre-rendered tracebacks in place."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact(record.msg)
        if isinstance(record.args, tuple):
            record.args = tuple(redact(arg) if isinstance(arg, str) else arg for arg in record.args)
        elif isinstance(record.args, dict):
            record.args = {
                key: redact(value) if isinstance(value, str) else value
                for key, value in record.args.items()
            }
        if record.exc_info and not record.exc_text:
            record.exc_text = redact("".join(traceback.format_exception(*record.exc_info)))
        return True


class RedactingFormatter(logging.Formatter):
    """Final safety net so messages, stacks and tracebacks are always masked."""

    def format(self, record: logging.LogRecord) -> str:
        return redact(super().format(record))


def _level(value: str | int) -> int:
    if isinstance(value, int):
        return value
    return logging.getLevelNamesMapping().get(str(value).upper(), logging.INFO)


def _formatter() -> RedactingFormatter:
    defaults = {"run": "", "component": "-"}
    return RedactingFormatter(_FORMAT, datefmt="%Y-%m-%dT%H:%M:%S", defaults=defaults)


class LogHandle:
    """One session logger plus the listener that drains it to disk."""

    def __init__(self, name: str, run: str, log_path: Path, logger: logging.Logger,
                 queue_handler: logging.Handler, listener: logging.handlers.QueueListener,
                 file_handler: logging.FileHandler):
        self.name = name
        self.run = run
        self.log_path = log_path
        self._logger = logger
        self._queue_handler = queue_handler
        self._listener = listener
        self._file_handler = file_handler
        self._closed = False

    def logger(self, name: str = "hallucode") -> logging.LoggerAdapter:
        """Adapter carrying the session run name and the component context."""
        return logging.LoggerAdapter(self._logger, {"run": self.run, "component": name})

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._listener.stop()
        self._file_handler.flush()
        self._file_handler.close()
        self._queue_handler.close()
        self._logger.removeHandler(self._queue_handler)
        logging.Logger.manager.loggerDict.pop(self.name, None)


def open_logging(log_path: Path | str, level: str | int = "INFO", run: str = "") -> LogHandle:
    """Open the per-session log file and start its queue listener."""
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    name = f"hallucode.session.{next(_COUNTER)}"
    logger = logging.getLogger(name)
    logger.handlers.clear()
    logger.propagate = False
    logger.setLevel(_level(level))
    file_handler = logging.FileHandler(path, mode="a", encoding="utf-8")
    file_handler.setLevel(_level(level))
    file_handler.setFormatter(_formatter())
    file_handler.addFilter(SecretFilter())
    records: queue.Queue = queue.Queue(-1)
    queue_handler = logging.handlers.QueueHandler(records)
    logger.addHandler(queue_handler)
    listener = logging.handlers.QueueListener(records, file_handler, respect_handler_level=True)
    listener.start()
    return LogHandle(name, run, path, logger, queue_handler, listener, file_handler)
