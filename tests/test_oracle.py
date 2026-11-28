"""Oracle, adaptation, resume and rationale-fallback tests (no network, no models)."""

from __future__ import annotations

import json

import pytest

from hallucode.config.load import RootConfig
from hallucode.domain.candidates import FUNCTIONAL, RUNTIME, Candidate, CandidateRecord, ReferenceOutcome
from hallucode.domain.tasks import BODY, FULL, OracleTask, TaskSpec
from hallucode.oracle.candidate import adapt_to_signature, build_candidate, recover_code
from hallucode.oracle.matching import allclose, match
from hallucode.oracle.runner import OracleInfrastructureError, evaluate
from hallucode.oracle.worker import decode, encode


class _Session:
    """Minimal object compatible with the session's `.emit/.pump/.logger` use."""

    def __init__(self):
        self.events = []

    def emit(self, kind, **data):
        self.events.append((kind, data))

    def pump(self):
        pass

    def logger(self, name):
        return self

    def info(self, *args):
        pass

    def error(self, *args):
        pass


def _task(**overrides) -> TaskSpec:
    values = dict(task_id="HumanEval/0", benchmark="humaneval", entry_point="add",
                  prompt='def add(a, b):\n    """Return the sum."""\n',
                  signature="def add(a, b):", completion_mode=BODY)
    return TaskSpec(**{**values, **overrides})


def _oracle_task(**overrides) -> OracleTask:
    values = dict(spec=_task(), test_code="def check(candidate):\n    assert candidate(1, 2) == 3\n",
                  base_input=((1, 2),), plus_input=((0, 0), (3, 4)), atol=0.0,
                  canonical_solution='def add(a, b):\n    """Return the sum."""\n    return a + b\n')
    return OracleTask(**{**values, **overrides})


def test_adaptation_handles_recovery_empty_body_indentation_full_functions_and_repeats():
    response = "Here is my solution:\n```python\ndef add(a, b):\n    return a + b\n```\nDone."
    assert recover_code(response).startswith("def add(a, b):") and "Here is" not in recover_code(response)
    assert recover_code("   ") == ""
    task = _task()
    empty = adapt_to_signature(task, "   ")
    assert empty.endswith("    pass") and empty.startswith('def add(a, b):\n    """Return the sum."""')
    indented = adapt_to_signature(task, "    result = a + b\n    return result")
    assert indented.endswith("    result = a + b\n    return result")
    # Idempotent: adapted sources are not wrapped twice.
    assert adapt_to_signature(task, indented) == indented
    complete = "def add(a, b):\n    return a + b\n"
    assert adapt_to_signature(task, complete) == complete.strip("\n")
    full = _task(task_id="Mbpp/2", benchmark="mbpp", prompt="Write double(x).",
                 entry_point="double", signature="def double(x):", completion_mode=FULL)
    once = adapt_to_signature(full, "return 2 * x")
    assert once == "def double(x):\n    return 2 * x" and adapt_to_signature(full, once) == once
    bare = _task(task_id="Mbpp/3", benchmark="mbpp", prompt="Write double(x).",
                 entry_point="double", signature="", completion_mode=FULL)
    assert adapt_to_signature(bare, complete.replace("add", "double")) == complete.replace("add", "double").strip("\n")


def test_matching_helpers_keep_tolerances_and_mbpp_rules():
    assert allclose([1.0, 2.0], [1.0000001, 2.0], atol=1e-6) and not allclose([1.0], [1.1], atol=1e-6)
    # Float fallback tolerance only applies when atol == 0 and the expected value is float.
    assert match(2.0000005, 2.0, (), atol=0.0, entry_point="f", benchmark="humaneval")
    assert not match(2.01, 2.0, (), atol=0.0, entry_point="f", benchmark="humaneval")
    assert match(2.01, 2.0, (), atol=0.02, entry_point="f", benchmark="humaneval")
    assert match(None, 7, (), atol=0.0, entry_point="are_equivalent", benchmark="mbpp")
    assert match(0, 7, (), atol=0.0, entry_point="sum_div", benchmark="mbpp")
    assert match(2.0, 2.0, ([1.0, 1.0], 1.0), atol=0.0, entry_point="find_zero", benchmark="humaneval")


def test_worker_codec_preserves_tuples_lists_sets_and_special_floats():
    value = {"base": [((1, 2), 3), [4, 5]], "plus": (float("nan"), float("inf")), 7: {8, 9}}
    encoded = encode(value)
    assert "__dict__" in encoded and "__list__" in encoded["__dict__"][0][1]
    assert json.loads(json.dumps(encoded)) == encoded
    restored = decode(encoded)
    assert restored["base"][0] == ((1, 2), 3) and isinstance(restored["base"][1], list)
    assert isinstance(restored["plus"], tuple) and restored["plus"][1] == float("inf")
    assert restored["plus"][0] != restored["plus"][0] and restored[7] == {8, 9}


@pytest.mark.parametrize(
    "response, labels, stage",
    [
        ("def add(a, b):\n    return a + b\n", {"correct"}, None),
        ("I think this works:\n```python\n    return a - b\n```\n", {"functional"}, "base"),
        ("def add(a, b):\n    return a / 0\n", {"runtime"}, "runtime"),
        ("def add(a, b)\n    return a + b\n", {"syntax"}, "syntax"),
    ],
)
def test_real_subprocess_oracle_states(response, labels, stage):
    task = _oracle_task()
    outcome = evaluate(task, build_candidate(task.spec, response), timeout_seconds=5.0)
    assert set(outcome.labels) == labels and outcome.failure_stage == stage
    assert (outcome.base_passed and outcome.plus_passed) is (labels == {"correct"})


def test_timeout_and_broken_canonical_solution_are_distinct_states():
    task = _oracle_task()
    source = build_candidate(task.spec, "def add(a, b):\n    while True:\n        pass\n")
    outcome = evaluate(task, source, timeout_seconds=1.0)
    assert outcome.labels == {RUNTIME}
    assert (outcome.exception_type, outcome.failure_stage) == ("Timeout", "runtime")
    broken = _oracle_task(canonical_solution="def add(:\n")
    with pytest.raises(OracleInfrastructureError):
        evaluate(broken, build_candidate(broken.spec, "return a + b"), timeout_seconds=5.0)


def test_generation_persists_rows_and_resume_skips_completed_keys(tmp_path):
    from hallucode.generation.run import run_generation
    from hallucode.providers.protocol import EmptyBackend

    tasks = {
        "HumanEval/0": _oracle_task(),
        "HumanEval/1": _oracle_task(
            spec=_task(task_id="HumanEval/1", entry_point="mul", signature="def mul(a):",
                       prompt='def mul(a):\n    """Double a."""\n'),
            test_code="", base_input=((2,),), plus_input=((3,),),
            canonical_solution='def mul(a):\n    """Double a."""\n    return 2 * a\n'),
    }
    responses = ["def add(a, b):\n    return a + b\n", "def mul(a):\n    return 2 * a\n"]
    made = []

    def factory(model):
        backend = EmptyBackend(list(responses))
        made.append(backend)
        return backend

    output = tmp_path / "results.jsonl"
    kwargs = dict(backend_factory=factory, output_path=output)
    first = run_generation(RootConfig(), tasks, ["empty"], _Session(), **kwargs)
    rows = [json.loads(line) for line in output.read_text().splitlines() if line.strip()]
    assert first == {"rows": 2, "skipped": 0, "failures": 0, "correct": 2, "models": ["empty"]}
    assert [row["status"] for row in rows] == ["ok", "ok"]
    assert [sorted(row["reference"]["labels"]) for row in rows] == [["correct"], ["correct"]]
    assert all(row["response"] and row["adapted_code"] for row in rows)
    second = run_generation(RootConfig(), tasks, ["empty"], _Session(), **kwargs)
    assert second["rows"] == 0 and second["skipped"] == 2
    assert len(made) == 2 and made[1].requests == []
    assert len(output.read_text().splitlines()) == 2


def test_rationale_fallback_attaches_primary_label(tmp_path):
    from hallucode.providers.protocol import EmptyBackend
    from hallucode.rationales.run import run_rationales

    candidate = Candidate("humaneval:0:m", "HumanEval/0", "humaneval", "m", "return a + b")
    record = CandidateRecord(candidate, candidate.response, ReferenceOutcome(frozenset({FUNCTIONAL})))
    output = tmp_path / "rationales.jsonl"
    counts = run_rationales(
        RootConfig(), [record], {"HumanEval/0": _task()}, ["teacher"], _Session(),
        backend_factory=lambda teacher: EmptyBackend(["This looks fine, no JSON here."]),
        output_path=output,
    )
    row = json.loads(output.read_text().splitlines()[0])
    assert counts["fallbacks"] == 1
    assert (row["status"], row["fallback"]) == ("parse_error", True)
    assert row["labels"] == ["functional"] and row["reference_labels"] == ["functional"]
    assert row["raw_response"].startswith("This looks fine")


def test_rationale_resume_skips_completed_candidate_teacher(tmp_path):
    from hallucode.providers.protocol import EmptyBackend
    from hallucode.rationales.run import run_rationales

    candidate = Candidate("humaneval:0:m", "HumanEval/0", "humaneval", "m", "return a + b")
    record = CandidateRecord(candidate, candidate.response, ReferenceOutcome(frozenset({"correct"})))
    payload = json.dumps({"levels": [{"level": "correct", "explanation": "adds"}]})
    made = []

    def factory(teacher):
        backend = EmptyBackend([payload, payload])
        made.append(backend)
        return backend

    output = tmp_path / "rationales.jsonl"
    args = (RootConfig(), [record], {"HumanEval/0": _task()}, ["teacher"], _Session())
    first = run_rationales(*args, backend_factory=factory, output_path=output)
    second = run_rationales(*args, backend_factory=factory, output_path=output)
    row = json.loads(output.read_text().splitlines()[0])
    assert (first["rows"], second["rows"], second["skipped"]) == (1, 0, 1)
    assert (row["status"], row["fallback"], row["labels"]) == ("ok", False, ["correct"])
    assert len(made) == 2 and made[1].requests == []
