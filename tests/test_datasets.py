"""Hand-computed cases for the task split, balancing and the frozen joins.

The split expectations are literal traces of the documented greedy objective:
task order is ``random.Random(seed).shuffle`` followed by a stable
size-descending sort, then each task goes to the split minimising squared error
on the primary-label histogram plus the record count, with ``min`` keeping
``train`` before ``validation`` before ``test`` on an exact tie.
"""

from __future__ import annotations

import json

import pytest

from hallucode.config.data import BalanceConfig, DataConfig, SplitConfig
from hallucode.datasets.balance import balance_train, primary_label
from hallucode.datasets.records import (
    load_candidate_records,
    load_public_tasks,
    load_rationales,
    load_task_splits,
    select_split,
)
from hallucode.datasets.split import apply_sampling, grouped_split, split_tasks
from hallucode.datasets.views import (
    expanded_view,
    per_teacher_views,
    sample_index_map,
    unique_candidates,
)
from hallucode.domain.candidates import (
    CORRECT,
    FUNCTIONAL,
    RUNTIME,
    SYNTAX,
    Candidate,
    CandidateRecord,
    ReferenceOutcome,
)


def _row(task_id: str, level: str, **extra) -> dict:
    return {"task_id": task_id, "level": level, **extra}


def test_grouped_split_hand_computed_uniform_tasks():
    # shuffle(seed=42) of t0..t4 is [t3, t1, t2, t4, t0]; every group has size 1.
    # t3: train 3.308 < test 4.0 < validation 4.333; t1: train 2.231 < test 2.308.
    # t2: test 1.231 < validation 1.564 < train 1.769; t4: validation 0.564 < train 0.769.
    # t0: only train is still under its task target.
    split = grouped_split([_row(f"t{i}", "correct") for i in range(5)], SplitConfig())
    assert split == {"t3": "train", "t1": "train", "t2": "test", "t4": "validation", "t0": "train"}


def test_grouped_split_hand_computed_mixed_labels():
    records = []
    for task, level in (("u0", CORRECT), ("u1", FUNCTIONAL), ("u2", RUNTIME), ("u3", SYNTAX)):
        records.extend(_row(task, level) for _ in range(4))
    # 4 tasks of 4 rows: n_test=1, n_validation=1, n_train=2; one class per split.
    assert grouped_split(records, SplitConfig()) == {
        "u2": "train", "u1": "train", "u3": "test", "u0": "validation",
    }


def test_grouped_split_visits_largest_groups_first():
    records = (
        [_row("big", CORRECT)] * 3 + [_row("mid1", FUNCTIONAL)] * 2
        + [_row("mid2", RUNTIME)] * 2 + [_row("small", SYNTAX)]
    )
    split = grouped_split(records, SplitConfig())
    assert split["big"] == "train"
    assert sorted(split.values()) == ["test", "train", "train", "validation"]


def test_split_tasks_reproduces_563_task_counts():
    task_ids = [f"HumanEval/{index}" for index in range(563)]
    split = split_tasks(task_ids)
    counts = {name: sum(value == name for value in split.values()) for name in ("train", "validation", "test")}
    assert counts == {"train": 366, "validation": 84, "test": 113}
    assert set(split) == set(task_ids)


def test_apply_sampling_is_a_permutation_and_can_drop_correct_rows():
    records = [_row("a", FUNCTIONAL), _row("b", CORRECT), _row("c", RUNTIME), _row("d", CORRECT)]
    sampled = apply_sampling(records)
    assert len(sampled) == 4 and {id(item) for item in sampled} == {id(item) for item in records}
    assert {item["task_id"] for item in apply_sampling(records, correct_size=0.0)} == {"a", "c"}
    assert apply_sampling(records, load_size=0.5) == apply_sampling(records, load_size=0.5)


def _labelled(level: str, split: str, index: int) -> dict:
    return {"id": f"{level}-{index}", "levels": [level], "split": split}


def test_balance_train_hand_computed():
    records = (
        [_labelled(RUNTIME, "train", i) for i in range(2)]
        + [_labelled(FUNCTIONAL, "train", i) for i in range(6)]
        + [_labelled(CORRECT, "train", i) for i in range(8)]
        + [_labelled(SYNTAX, "train", i) for i in range(2)]
        + [_labelled(CORRECT, "validation", 99)]
    )
    balanced = balance_train(records, BalanceConfig(enabled=True, ratios=(1, 3, 3), exclude_syntax=True))
    # scale = min(2//1, 6//3, 8//3) = 2 -> 2 runtime, 6 functional, 6 correct = 14 rows.
    assert len(balanced) == 14 and len({row["id"] for row in balanced}) == 14
    assert [row for row in balanced if row["id"] == "correct-99"] == []
    labels = [primary_label(row["levels"]) for row in balanced]
    assert (labels.count(RUNTIME), labels.count(FUNCTIONAL), labels.count(CORRECT)) == (2, 6, 6)
    assert labels.count(SYNTAX) == 0


def test_balance_disabled_and_infeasible():
    records = [_labelled(CORRECT, "train", 0)]
    assert balance_train(records, BalanceConfig(enabled=False)) == records
    with pytest.raises(ValueError):
        balance_train(records, BalanceConfig(enabled=True, ratios=(1, 3, 3), exclude_syntax=True))


def test_balance_reads_candidate_records_and_ignores_other_splits():
    def record(index: int, labels: set[str], split: str) -> CandidateRecord:
        candidate = Candidate(f"humaneval:{index}:m", f"HumanEval/{index}", "humaneval", "m", "code")
        return CandidateRecord(candidate, "code", ReferenceOutcome(frozenset(labels)), {"split": split})

    records = [
        record(0, {RUNTIME}, "train"), record(1, {RUNTIME, FUNCTIONAL}, "train"),
        record(2, {SYNTAX}, "train"), record(3, {FUNCTIONAL}, "train"),
        record(4, {CORRECT}, "train"), record(5, {CORRECT}, "test"),
    ]
    balanced = balance_train(records, BalanceConfig(enabled=True, ratios=(1, 1, 1)), seed=7)
    chosen = {item.candidate.candidate_id for item in balanced}
    assert len(chosen) == 3 and "humaneval:5:m" not in chosen and "humaneval:2:m" not in chosen
    assert {primary_label(item.reference.labels) for item in balanced} == {RUNTIME, FUNCTIONAL, CORRECT}
    assert primary_label(records[1].reference.labels) == RUNTIME


def _write_frozen(tmp_path) -> DataConfig:
    tasks = [{"task_id": "HumanEval/0", "benchmark": "humaneval", "prompt": "def add(a, b):",
              "entry_point": "add", "signature": "def add(a, b):", "completion_mode": "body"}]
    base = [
        {"benchmark": "humaneval", "benchmark_id": 0, "task_id": "HumanEval/0", "model": "m1",
         "code": "return a + b", "levels": [{"level_name": "correct", "evidences": []}],
         "base_passed": True, "plus_passed": True, "tc_ok": 2, "tc_fail": 0},
        {"benchmark": "humaneval", "benchmark_id": 0, "task_id": "HumanEval/0", "model": "m2",
         "code": "return a - b", "levels": [{"level_name": "functional"}],
         "base_passed": False, "plus_passed": False, "tc_ok": 0, "tc_fail": 2, "failure_stage": "base"},
    ]
    judge = [
        {"benchmark": "humaneval", "benchmark_id": 0, "response_model": "m1", "judge_model": "t1",
         "explanations": [{"level": "correct", "explanation": "adds"}]},
        {"benchmark": "humaneval", "benchmark_id": 0, "response_model": "m2", "judge_model": "t1",
         "explanations": [{"level": "functional", "explanation": "subtracts"}]},
    ]
    paths = {}
    for name, payload in (("tasks", tasks), ("candidates", base), ("rationales", judge)):
        path = tmp_path / f"{name}.jsonl"
        path.write_text("\n".join(json.dumps(row) for row in payload) + "\n", encoding="utf-8")
        paths[name] = path
    (tmp_path / "splits.json").write_text(json.dumps({"HumanEval/0": "test"}), encoding="utf-8")
    return DataConfig(tasks_file=paths["tasks"], candidates_file=paths["candidates"],
                      rationales_file=paths["rationales"], splits_file=tmp_path / "splits.json")


def test_records_join_order_identity_and_split(tmp_path):
    data = _write_frozen(tmp_path)
    tasks, records, splits = load_public_tasks(data), load_candidate_records(data), load_task_splits(data)
    assert list(tasks) == ["HumanEval/0"]
    assert [row.candidate.candidate_id for row in records] == ["humaneval:0:m1", "humaneval:0:m2"]
    assert [sorted(row.reference.labels) for row in records] == [["correct"], ["functional"]]
    assert splits == {"HumanEval/0": "test"}
    assert len(select_split(records, splits, "test")) == 2
    assert select_split(records, splits, "train") == []
    assert select_split(records, splits, "all") == records


def test_views_unique_per_teacher_and_legacy_indices(tmp_path):
    data = _write_frozen(tmp_path)
    records, rationales = load_candidate_records(data), load_rationales(data)
    assert len(unique_candidates(records)) == 2
    duplicate = [rationales[0], rationales[0], rationales[1]]
    views = per_teacher_views(records, duplicate)
    assert [view.candidate.candidate_id for view in views["t1"]] == ["humaneval:0:m1", "humaneval:0:m2"]
    assert len(expanded_view(records, duplicate)) == 3
    assert sample_index_map(records, load_task_splits(data), "test") == {0: "humaneval:0:m1", 1: "humaneval:0:m2"}


def test_benchmarks_expose_public_view_and_oracle_data():
    pytest.importorskip("evalplus")
    from hallucode.datasets.benchmarks import load_benchmarks, public_tasks

    tasks = load_benchmarks(["humaneval", "mbpp"], ["HumanEval/0", "Mbpp/2"])
    assert tasks["HumanEval/0"].spec.completion_mode == "body"
    assert tasks["Mbpp/2"].spec.completion_mode == "full"
    assert tasks["HumanEval/0"].test_code and tasks["Mbpp/2"].test_code
    assert tasks["HumanEval/0"].canonical_solution and tasks["HumanEval/0"].base_input
    public = public_tasks(tasks)
    assert "test_code" not in public["HumanEval/0"].public_view()
    assert public["HumanEval/0"].signature.startswith("def ")
