"""Deterministic tests for the Developer/Analyzer revision protocol."""

from __future__ import annotations

from hallucode.config.load import RootConfig
from hallucode.domain.candidates import CandidateSource, ReferenceOutcome
from hallucode.domain.diagnostics import StaticFeedback
from hallucode.domain.revisions import EXHAUSTED, REVISE, SUBMIT
from hallucode.domain.tasks import OracleTask, TaskSpec
from hallucode.providers.protocol import ChatRequest, EmptyBackend, Message
from hallucode.revision.dual import run_dual
from hallucode.revision.engine import RevisionServices
from hallucode.revision.run import run_revision
from hallucode.storage.jsonl import read_jsonl

CODE_A = "def add(a, b):\n    return a + b"
CODE_B = "def add(a, b):\n    return b + a"
ANALYZER_CODE = "def add(a, b):\n    return 'analyzer'"


class Session:
    def __init__(self, path):
        self.output_dir, self.events = path, []

    def emit(self, kind, **data):
        self.events.append((kind, data))

    def pump(self):
        pass


class SpyBackend(EmptyBackend):
    def __init__(self, responses):
        super().__init__(responses)
        self.oracle_calls: list[str] = []

    def generate(self, request):
        assert self.oracle_calls == [], "oracle ran before the final candidate was frozen"
        return super().generate(request)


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
    assert isinstance(task, TaskSpec) and not hasattr(task, "test_code")
    return (Message("system", "generation-system"), Message("user", f"task|{task.prompt}"))


def review_turn(task, code, feedback, *, role):
    return (Message("system", f"review-system-{role}"),
            Message("user", f"review-{role}|{code}|{feedback.text}"))


def revision_turn(task, previous_code, review_text, feedback, *, role):
    return (Message("system", f"revision-system-{role}"),
            Message("user", f"revision-{role}|{previous_code}|{review_text}|{feedback.text}"))


def scripted(table):
    return lambda text: table.get(text, ("failed", None))


def services(backend, parser, *, max_rounds=3, max_history_chars=None):
    def complete(messages, temperature):
        return backend.generate(ChatRequest.of(messages, temperature=temperature)).text

    return RevisionServices(generator="gen", complete=complete, generate_builder=generation_turn,
                            review_builder=review_turn, revision_builder=revision_turn,
                            parse_review=parser, source_builder=build_source,
                            feedback_builder=lambda source: make_feedback(),
                            max_rounds=max_rounds, generation_temperature=0.2,
                            review_temperature=0.0, max_history_chars=max_history_chars)


def run_api(tmp_path, backend, tasks, parser, *, max_rounds=3, oracle=None):
    if oracle is None:
        oracle = lambda task, source, timeout: ReferenceOutcome(labels=frozenset({"correct"}))
    config = RootConfig()
    config = config.model_copy(update={
        "revision": config.revision.model_copy(update={"max_rounds": max_rounds}),
        "resources": config.resources.model_copy(
            update={"retry_attempts": 3, "retry_backoff_seconds": 0.0})})
    return run_revision(config, ("gen",), Session(tmp_path), protocol="dual", tasks=tasks,
                        backend_factory=lambda model_id: backend, source_builder=build_source,
                        feedback_builder=lambda source: make_feedback(),
                        generation_builder=generation_turn, review_builder=review_turn,
                        revision_builder=revision_turn, parse_review=parser, oracle=oracle)


def test_analyse_revise_analyse_submit_keeps_two_histories():
    backend = EmptyBackend([CODE_A, "A1", CODE_B, "A2"])
    parser = scripted({"A1": (REVISE, ANALYZER_CODE), "A2": (SUBMIT, None)})
    state = run_dual(make_task().spec, services(backend, parser))
    assert state.decision == SUBMIT and state.cycles == 2
    assert state.current_code == CODE_B and ANALYZER_CODE not in state.current_code
    dev1, ana1, dev2, ana2 = [request.messages for request in backend.requests]
    assert [(m.role, m.content) for m in dev1] == [
        ("system", "generation-system"), ("user", "task|Write add.")]
    assert [(m.role, m.content) for m in ana1] == [
        ("system", "review-system-analyzer"),
        ("user", f"review-analyzer|{CODE_A}|compile: clean")]
    assert [m.role for m in dev2] == ["system", "user", "assistant", "user"]
    assert dev2[2].content == CODE_A
    assert state.rounds[0].candidate_after == CODE_B
    assert dev2[3].content == f"revision-developer|{CODE_A}|A1|compile: clean"
    assert [m.role for m in ana2] == ["system", "user", "assistant", "user"]
    assert ana2[2].content == "A1"
    assert ana2[3].content == f"review-analyzer|{CODE_B}|compile: clean"
    assert sum("A1" in m.content for m in dev2) == 1
    assert all(m.content != "A1" for m in dev2)


def test_last_round_analyzer_decides_without_developer_call():
    backend = EmptyBackend([CODE_A, "A1", CODE_B, "A2"])
    parser = scripted({"A1": (REVISE, None), "A2": (REVISE, ANALYZER_CODE)})
    state = run_dual(make_task().spec, services(backend, parser, max_rounds=2))
    assert len(backend.requests) == 4
    assert state.decision == EXHAUSTED and state.cycles == 2
    assert state.current_code == CODE_B
    assert state.rounds[-1].decision == REVISE
    assert state.rounds[-1].candidate_after is None
    assert backend.requests[3].messages[-1].content.startswith("review-analyzer|")


def test_histories_are_reset_for_each_task(tmp_path):
    second = OracleTask(spec=TaskSpec(task_id="HumanEval/1", benchmark="humaneval",
                                      prompt="Write second.", entry_point="add2",
                                      signature="def add2(a):"), test_code="")
    backend = EmptyBackend([CODE_A, "S1", CODE_B, "S2"])
    parser = scripted({"S1": (SUBMIT, None), "S2": (SUBMIT, None)})
    summary = run_api(tmp_path, backend, [make_task(), second], parser)
    assert summary["rows"] == 2 and len(backend.requests) == 4
    assert [(m.role, m.content) for m in backend.requests[2].messages] == [
        ("system", "generation-system"), ("user", "task|Write second.")]
    assert CODE_A not in backend.requests[2].text()


def test_history_budget_fails_explicitly():
    backend = EmptyBackend([])
    state = run_dual(make_task().spec, services(backend, scripted({}), max_history_chars=5))
    assert state.status == "fail"
    assert "history budget exceeded" in state.error
    assert backend.requests == []


def test_one_oracle_call_after_freeze_and_resume(tmp_path):
    calls: list[str] = []

    def oracle(task, source, timeout):
        calls.append(task.spec.task_id)
        return ReferenceOutcome(labels=frozenset({"correct"}), base_passed=True, plus_passed=True)

    backend = SpyBackend([CODE_A, "S1"])
    backend.oracle_calls = calls
    summary = run_api(tmp_path, backend, [make_task()], scripted({"S1": (SUBMIT, None)}),
                      oracle=oracle)
    assert summary["oracle_calls"] == 1 and calls == ["HumanEval/0"]
    rows = list(read_jsonl(tmp_path / "results.jsonl"))
    assert rows[0]["cycles"] == 1 and rows[0]["base_passed"] is True
    assert rows[0]["status"] == "ok" and rows[0]["rounds"][0]["decision"] == SUBMIT
    assert all("SECRET" not in request.text() for request in backend.requests)
    second = SpyBackend([])
    second.oracle_calls = calls
    summary = run_api(tmp_path, second, [make_task()], scripted({"S1": (SUBMIT, None)}),
                      oracle=oracle)
    assert summary["skipped"] == 1 and summary["rows"] == 0 and second.requests == []
    assert calls == ["HumanEval/0"]
    assert len(list(read_jsonl(tmp_path / "results.jsonl"))) == 1
