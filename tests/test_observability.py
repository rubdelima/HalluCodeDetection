"""Observability contracts: sessions, logging, redaction, state and no-TTY."""

from __future__ import annotations

import logging

import pytest

from hallucode.config.common import RunConfig, UiConfig
from hallucode.observability import events as ev
from hallucode.observability.logging import open_logging
from hallucode.observability.state import RunState, reduce_events, summarise, summary_text
from hallucode.runtime.context import RunSession

TOKEN = "hf_ARTIFICIAL0123456789abcdef"
ALL_KINDS = (
    ev.RUN_STARTED,
    ev.MODEL_LOADING,
    ev.MODEL_READY,
    ev.REQUEST_STARTED,
    ev.REQUEST_RETRY,
    ev.REQUEST_FINISHED,
    ev.TOOLS_FINISHED,
    ev.CYCLE_FINISHED,
    ev.TRAINING_STEP,
    ev.VALIDATION_FINISHED,
    ev.RECORD_SAVED,
    ev.SAMPLE_FAILED,
    ev.CHECKPOINT_SAVED,
    ev.RUN_FINISHED,
    ev.RUN_INTERRUPTED,
)


def test_two_sessions_write_two_files_without_accumulating_handlers(tmp_path):
    first = open_logging(tmp_path / "one.log", run="one")
    first.logger("test").info("hello %s", "one")
    assert len(first.logger("test").logger.handlers) == 1
    first.close()
    assert len(logging.getLogger(first.name).handlers) == 0
    second = open_logging(tmp_path / "two.log", run="two")
    second.logger("test").info("hello %s", "two")
    assert len(second.logger("test").logger.handlers) == 1
    second.close()
    one, two = (tmp_path / "one.log").read_text(), (tmp_path / "two.log").read_text()
    assert "hello one" in one and "hello two" not in one
    assert "hello two" in two and "hello one" not in two


def test_two_run_sessions_create_two_log_files(tmp_path):
    paths = []
    for name in ("alpha", "beta"):
        run_dir = tmp_path / name
        with RunSession(RunConfig(name=name, output_dir=run_dir), UiConfig(no_ui=True)) as session:
            session.emit(ev.RECORD_SAVED, unit="t1", status="ok")
            session.pump()
        paths.append(session.log_path)
    assert len({str(path) for path in paths}) == 2
    assert all(path.exists() for path in paths)
    assert "session finished" in paths[0].read_text()
    assert "session finished" in paths[1].read_text()


def test_token_redaction_covers_messages_and_tracebacks(tmp_path):
    path = tmp_path / "redact.log"
    handle = open_logging(path, run="redact")
    log = handle.logger("test")
    log.info("using HF_TOKEN=%s", TOKEN)
    try:
        raise RuntimeError(f"upstream rejected Bearer {TOKEN}")
    except RuntimeError:
        log.exception("backend call failed")
    handle.close()
    text = path.read_text()
    assert TOKEN not in text
    assert "HF_TOKEN=***" in text
    assert "Traceback" in text and "RuntimeError" in text
    assert text.count("***") >= 2


@pytest.mark.parametrize("no_ui", [True, False])
def test_non_tty_session_never_writes_ansi(tmp_path, capsys, no_ui):
    run = RunConfig(name="notty", output_dir=tmp_path / "run")
    with RunSession(run, UiConfig(no_ui=no_ui)) as session:
        session.emit(ev.RECORD_SAVED, unit="t1", status="ok")
        session.pump()
    output = capsys.readouterr().out
    assert "\x1b" not in output
    assert "saved t1 (ok)" in output
    assert "Run: notty" in output


def _summary_line(kind: str) -> str | None:
    return summarise(ev.event(kind, unit="u1", model="m", cycle=1, step=2, status="ok"))


def test_summarise_is_stable_for_every_event_kind():
    first = [_summary_line(kind) for kind in ALL_KINDS]
    second = [_summary_line(kind) for kind in ALL_KINDS]
    assert first == second
    assert all(line is None or "\x1b" not in line for line in first)
    assert sum(line is not None for line in first) >= 8


def test_reduce_events_covers_every_event_kind():
    state = RunState(activity="smoke")
    for kind in ALL_KINDS:
        payload = {"unit": "u1", "model": "m", "cycle": 1, "step": 1, "status": "ok"}
        if kind == ev.RUN_STARTED:
            payload.update(activity="smoke", total=2, output_dir="/tmp/x")
        state = reduce_events(state, [ev.event(kind, **payload)])
    assert state.activity == "smoke"
    assert state.log_path == "/tmp/x/logs/smoke.log"
    assert state.completed == 1
    assert state.failed == 1
    assert state.retries == 1
    assert state.cycles == 1
    assert state.in_flight == 0
    assert state.total == 2
    assert sum(state.totals.values()) == len(ALL_KINDS)


def test_summary_text_is_deterministic_and_headless_safe():
    state = reduce_events(
        RunState(),
        [
            ev.event(ev.RUN_STARTED, activity="smoke", total=3, output_dir="/tmp/x"),
            ev.event(ev.RECORD_SAVED, unit="a", status="ok"),
            ev.event(ev.RUN_FINISHED, elapsed_s=1.5),
        ],
    )
    text = summary_text(state)
    assert text == summary_text(state)
    assert "\x1b" not in text
    assert "smoke" in text and "1 / 3" in text
    assert "/tmp/x/logs/smoke.log" in text


def test_tables_format_percentages_without_units():
    from hallucode.observability.tables import metric_cells, percent

    assert percent(0.5432) == "54.3"
    assert percent(None) == "-"
    cells = metric_cells("detector", accuracy=0.9, macro_f1=0.55, recalls={"correct": 0.5})
    assert (cells["Acc"], cells["MF1"], cells["CR"], cells["RR"]) == ("90.0", "55.0", "50.0", "-")
