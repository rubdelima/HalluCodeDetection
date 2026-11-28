"""Deterministic tests for the individual revision protocol."""

from __future__ import annotations

from hallucode.config.load import RootConfig
from hallucode.domain.candidates import CandidateSource, ReferenceOutcome
from hallucode.domain.diagnostics import StaticFeedback
from hallucode.domain.revisions import EXHAUSTED, REVISE, SUBMIT
from hallucode.domain.tasks import OracleTask, TaskSpec
from hallucode.providers.protocol import (
    BackendError,
    ChatRequest,
    ChatResponse,
    EmptyBackend,
    Message,
)
from hallucode.revision.engine import RevisionServices
from hallucode.revision.run import run_revision
from hallucode.revision.single import run_single
from hallucode.storage.jsonl import read_jsonl

CODE_A = "def add(a, b):\n    return a + b"
CODE_B = "def add(a, b):\n    return b + a"


class Session:
    def __init__(self, path):
        self.output_dir, self.events = path, []

    def emit(self, kind, **data):
        self.events.append((kind, data))

    def pump(self):
        pass


class FlakyBackend(EmptyBackend):
    def generate(self, request):
        self.requests.append(request)
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return ChatResponse(text=item, backend="flaky", model="gen")


def make_task(task_id="HumanEval/0", prompt="Write add."):
    spec = TaskSpec(task_id=task_id, benchmark="humaneval", prompt=prompt,
                    entry_point="add", signature="def add(a, b):")
    return OracleTask(spec=spec, test_code="assert add(1, 2) == 3", canonical_solution="SECRET")


def make_feedback(text="compile: clean"):
    return StaticFeedback(text=text, compiled=True, results=())


def build_source(task, response):
    return CandidateSource(candidate_id="cand", task_id=task.task_id,
                           entry_point=task.entry_point, code=response.strip())


def generation_turn(task):
    return (Message("system", "generation-system"), Message("user", f"task|{task.prompt}"))


def review_turn(task, code, feedback, *, role):
    return (Message("system", f"review-system-{role}"),
            Message("user", f"review-{role}|{code}|{feedback.text}"))


def forbidden_revision(*args, **kwargs):
    raise AssertionError("single protocol must not write a replacement")


def scripted(table):
    return lambda text: table.get(text, ("failed", None))


def services(backend, parser, *, max_rounds=3, feedback_calls=None):
    def complete(messages, temperature):
        request = ChatRequest.of(messages, temperature=temperature)
        return backend.generate(request).text

    def feedback(source):
        if feedback_calls is not None:
            feedback_calls.append(source.code)
        return make_feedback()

    return RevisionServices(generator="gen", complete=complete, generate_builder=generation_turn,
                            review_builder=review_turn, revision_builder=forbidden_revision,
                            parse_review=parser, source_builder=build_source,
                            feedback_builder=feedback, max_rounds=max_rounds,
                            generation_temperature=0.2, review_temperature=0.0)


def run_api(tmp_path, backend, tasks, parser, *, max_rounds=3, oracle=None):
    if oracle is None:
        oracle = lambda task, source, timeout: ReferenceOutcome(labels=frozenset({"correct"}))
    config = RootConfig()
    config = config.model_copy(update={
        "revision": config.revision.model_copy(update={"max_rounds": max_rounds}),
        "resources": config.resources.model_copy(
            update={"retry_attempts": 3, "retry_backoff_seconds": 0.0})})
    return run_revision(config, ("gen",), Session(tmp_path), protocol="single", tasks=tasks,
                        backend_factory=lambda model_id: backend, source_builder=build_source,
                        feedback_builder=lambda source: make_feedback(),
                        generation_builder=generation_turn, review_builder=review_turn,
                        parse_review=parser, oracle=oracle)


def test_submit_first_round_keeps_current_candidate():
    backend = EmptyBackend([CODE_A, "SUBMIT"])
    state = run_single(make_task().spec, services(backend, scripted({"SUBMIT": (SUBMIT, "OTHER")})))
    assert state.decision == SUBMIT and state.cycles == 1
    assert state.initial_code == state.current_code == CODE_A
    assert state.rounds[0].decision == SUBMIT and state.rounds[0].candidate_after is None
    assert len(backend.requests) == 2
    assert all("SECRET" not in request.text() for request in backend.requests)


def test_revise_then_submit_replaces_candidate():
    backend = EmptyBackend([CODE_A, "R1", "R2"])
    parser = scripted({"R1": (REVISE, CODE_B), "R2": (SUBMIT, None)})
    state = run_single(make_task().spec, services(backend, parser))
    assert state.decision == SUBMIT and state.cycles == 2
    assert state.initial_code == CODE_A and state.current_code == CODE_B
    assert len(backend.requests) == 3
    assert state.rounds[0].candidate_after == CODE_B
    assert state.rounds[1].candidate_after is None


def test_empty_replacement_never_erases_candidate():
    backend = EmptyBackend([CODE_A, "EMPTY", "OK"])
    parser = scripted({"EMPTY": (REVISE, ""), "OK": (SUBMIT, None)})
    state = run_single(make_task().spec, services(backend, parser))
    assert state.current_code == CODE_A and state.cycles == 2
    assert state.rounds[0].decision == REVISE
    assert state.rounds[0].candidate_after is None
    assert state.decision == SUBMIT


def test_last_round_runs_tools_without_review_call():
    backend = EmptyBackend([CODE_A, "R1"])
    calls: list[str] = []
    parser = scripted({"R1": (REVISE, CODE_B)})
    state = run_single(make_task().spec,
                       services(backend, parser, max_rounds=2, feedback_calls=calls))
    assert len(backend.requests) == 2 and calls == [CODE_A, CODE_B]
    assert state.current_code == CODE_B and state.cycles == 2
    assert state.decision == EXHAUSTED and state.rounds[-1].decision == EXHAUSTED


def test_parse_failure_continues_and_persists_status():
    backend = EmptyBackend([CODE_A, "BROKEN", "OK"])
    parser = scripted({"BROKEN": ("failed", CODE_B), "OK": (SUBMIT, None)})
    state = run_single(make_task().spec, services(backend, parser))
    assert state.status == "parse_error"
    assert state.current_code == CODE_B and state.decision == SUBMIT and state.cycles == 2


def test_transport_retry_is_not_an_extra_round(tmp_path):
    backend = FlakyBackend([CODE_A, BackendError("flaky", transient=True), "OK"])
    summary = run_api(tmp_path, backend, [make_task()], scripted({"OK": (SUBMIT, None)}))
    rows = list(read_jsonl(tmp_path / "results.jsonl"))
    assert summary["rows"] == 1 and summary["oracle_calls"] == 1
    assert len(backend.requests) == 3
    assert rows[0]["cycles"] == 1 and rows[0]["decision"] == SUBMIT


def test_resume_skips_completed_and_round_trips(tmp_path):
    task = make_task()
    backend = EmptyBackend([CODE_A, "OK"])
    parser = scripted({"OK": (SUBMIT, None)})
    run_api(tmp_path, backend, [task], parser)
    rows = list(read_jsonl(tmp_path / "results.jsonl"))
    assert len(rows) == 1
    row = rows[0]
    assert (row["task_id"], row["generator"], row["protocol"], row["generation_index"]) == (
        "HumanEval/0", "gen", "single", 0)
    assert isinstance(row["cycles"], int) and row["cycles"] == 1
    assert row["initial_code"] == row["final_code"] == CODE_A
    assert row["status"] == "ok" and row["labels"] == ["correct"]
    assert set(row["rounds"][0]) == {"number", "code_analyzed", "feedback", "decision",
                                     "rationale", "candidate_after"}
    second = EmptyBackend([])
    summary = run_api(tmp_path, second, [task], parser)
    assert summary["skipped"] == 1 and summary["rows"] == 0 and second.requests == []
    assert len(list(read_jsonl(tmp_path / "results.jsonl"))) == 1
