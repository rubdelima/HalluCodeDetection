"""The detector service is shared by the plain and feedback conditions."""

from __future__ import annotations

import json
from pathlib import Path

from hallucode.config.experiments import ToolsConfig
from hallucode.detection.run import DetectionService, run_detection, summarise
from hallucode.domain.candidates import CORRECT, Candidate, ReferenceOutcome
from hallucode.domain.judgments import STATUS_BACKEND_ERROR, STATUS_EMPTY_RESPONSE, STATUS_OK
from hallucode.domain.tasks import BODY, TaskSpec
from hallucode.oracle.candidate import build_candidate
from hallucode.providers.protocol import BackendError, EmptyBackend
from hallucode.tools.feedback import build_feedback


class SessionStub:
    def __init__(self):
        self.events = []

    def emit(self, kind, **data):
        self.events.append((kind, data))

    def pump(self):
        return None


def task() -> TaskSpec:
    return TaskSpec(task_id="HumanEval/0", benchmark="humaneval", prompt="def add(a, b):\n",
                    entry_point="add", signature="def add(a, b):", completion_mode=BODY)


def candidate(index: int = 0) -> Candidate:
    return Candidate(candidate_id=f"humaneval:{index}:model-a", task_id="HumanEval/0", benchmark="humaneval",
                     generator="model-a", response="def add(a, b):\n    return a + b\n", response_index=0)


REFERENCE = ReferenceOutcome(labels=frozenset({CORRECT}), base_passed=True, plus_passed=True)
FUNCTIONAL_REFERENCE = ReferenceOutcome(labels=frozenset({"functional"}), base_passed=True, plus_passed=False)


def answer(level: str | None) -> str:
    levels = [] if level is None else [{"level": level, "explanation": "because"}]
    return json.dumps({"levels": levels})


def test_plain_and_feedback_share_one_service_and_one_request_shape():
    plain_backend = EmptyBackend([answer("runtime")])
    service = DetectionService(backend=plain_backend, detector_id="det")
    prediction = service.predict(task(), candidate(0))
    assert prediction.status == STATUS_OK
    assert prediction.labels == frozenset({"runtime"})
    assert prediction.condition == "plain"
    assert "[compile]" not in plain_backend.requests[0].text()

    feedback = build_feedback(build_candidate(task(), candidate().response), ToolsConfig())
    assisted_backend = EmptyBackend([answer(None)])
    assisted = DetectionService(backend=assisted_backend, detector_id="det")
    assisted_prediction = assisted.predict(task(), candidate(0), feedback)
    assert assisted_prediction.condition == "static_feedback"
    assert assisted_prediction.labels == frozenset({CORRECT})
    assert "[compile]" in assisted_backend.requests[0].text()


def test_backend_failure_and_empty_response_are_distinct_statuses():
    class Failing(EmptyBackend):
        def generate(self, request):
            raise BackendError("model not found", transient=False, kind="model_not_found")

    failing = DetectionService(backend=Failing([]), detector_id="det", attempts=1)
    assert failing.predict(task(), candidate(0)).status == STATUS_BACKEND_ERROR
    silent = DetectionService(backend=EmptyBackend([""]), detector_id="det")
    assert silent.predict(task(), candidate(0)).status == STATUS_EMPTY_RESPONSE


def test_resume_does_not_repeat_completed_rows_and_summary_reads_the_file(tmp_path: Path):
    output = tmp_path / "results.jsonl"
    items = [(candidate(0), task(), REFERENCE), (candidate(1), task(), FUNCTIONAL_REFERENCE)]
    first_backend = EmptyBackend([answer("correct"), answer("functional")])
    counts = run_detection(DetectionService(backend=first_backend, detector_id="det"), items, SessionStub(),
                           output_path=output, responses_per_candidate=1)
    assert counts["rows"] == 2
    second_backend = EmptyBackend([])
    counts = run_detection(DetectionService(backend=second_backend, detector_id="det"), items, SessionStub(),
                           output_path=output, responses_per_candidate=1)
    assert counts["rows"] == 0 and counts["skipped"] == 2
    assert second_backend.requests == []
    summary = summarise(output, "det")
    assert summary["rows"] == 2 and summary["scored"] == 2
    assert summary["exact_set_accuracy"] == 1.0
    assert summary["recalls"]["functional"] == 1.0
