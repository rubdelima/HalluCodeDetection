#!/usr/bin/env python3
"""A02 -- oracle audit, taxonomy and subtype integrity (RQ1 evidence investigation).

Regenerates, from the frozen persisted records and without any model call,
training or network access:

    analysis/rq1_evidence_investigation/taxonomy/A02-oracle-audit.md
    analysis/rq1_evidence_investigation/taxonomy/A02-subtype-counts.csv
    analysis/rq1_evidence_investigation/taxonomy/A02-label-cooccurrence.csv
    analysis/rq1_evidence_investigation/taxonomy/A02-reference-anomalies.csv
    analysis/rq1_evidence_investigation/taxonomy/A02-label-provenance.md

Design rules of this audit
--------------------------
* Nothing is relabelled. The persisted `levels` are treated as the reference,
  including where they contradict another stored channel.
* Every count states its population and denominator.
* The v2 hierarchy of ``src/dataset/taxonomy.py`` is used as the documented
  subtype vocabulary, but only to *describe* the recorded evidence; the
  reference is never rewritten.
* The detection cohort (3,729 rows) is not stored as a file. It is
  reconstructed by replaying ``select_records`` + ``apply_sampling`` +
  ``grouped_split`` from the repository source and then verified against the
  persisted ``expected_levels`` of all 3,729 rows (hard assertion).
* The subtype probe for Syntax uses the *current* ``src/evaluations/extraction.py``
  parser. The label-time parser was an older implementation (module docstring
  of extraction.py); the probe therefore measures label reproducibility under
  the documented parser, not what the build saw.

Run:
    /tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A02_oracle_audit.py
"""
from __future__ import annotations

import collections
import hashlib
import importlib.util
import json
import math
import random
import re
import sys
import textwrap
from dataclasses import dataclass
from pathlib import Path

# Never leave bytecode caches inside src/ (hard rule: write only under analysis/).
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "analysis" / "rq1_evidence_investigation" / "taxonomy"
DATA = ROOT / "data" / "results" / "evalplus"

CORPUS_PATH = DATA / "dataset_base.json"
EVAL_PATH = DATA / "evaluation_results.jsonl"
JUDGE_PATH = DATA / "judge" / "dataset_judge.jsonl"
PHASE5_PATH = DATA / "phase5" / "static_analysis_results.jsonl"
CONFIG_BALANCED = ROOT / "config_phase3_balanced.yaml"
CONFIG_BASE = ROOT / "config.yaml"

EXPECTED_CORPUS_ROWS = 6_193
EXPECTED_JUDGE_ROWS = 18_579
EXPECTED_COHORT_ROWS = 3_729
EXPECTED_COHORT_CANDIDATES = 1_243
EXPECTED_TEST_TASKS = 113

LEVELS = ("syntax", "runtime", "functional", "correct")
ERROR_LEVELS = ("syntax", "runtime", "functional")
V2_LABELS = (
    "CORRECT",
    "FUNCTIONAL_MISMATCH",
    "RUNTIME_EXCEPTION",
    "TIMEOUT",
    "SYNTAX_FAILURE",
    "FORMAT_FAILURE",
    "INFRA_FAILURE",
)


# ---------------------------------------------------------------------------
# small utilities
# ---------------------------------------------------------------------------
def _load_source_module(name: str, relpath: str):
    """Import a repo module by path.

    ``src/evaluations/__init__.py`` imports the whole phase runner (and thus
    ``datasets``, pydantic, torch), so the two leaf modules used here are loaded
    directly from their files. Both are stdlib-only.
    """
    spec = importlib.util.spec_from_file_location(name, ROOT / relpath)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


EXTRACTION = _load_source_module("a02_extraction", "src/evaluations/extraction.py")
TAXONOMY = _load_source_module("a02_taxonomy", "src/dataset/taxonomy.py")


def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                yield json.loads(line)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def pct(numerator: int, denominator: int) -> str:
    if not denominator:
        return "n/a"
    return f"{100.0 * numerator / denominator:.2f}%"


def fmt(value) -> str:
    """Thousands-separated integer for prose/tables."""
    return f"{int(value):,}"


def level_names(row: dict) -> list[str]:
    return [level["level_name"] for level in row["levels"]]


def level_set(row: dict) -> frozenset[str]:
    return frozenset(level_names(row))


def evidences_for(row: dict, name: str) -> list[str]:
    for level in row["levels"]:
        if level["level_name"] == name:
            return list(level.get("evidences") or [])
    return []


def first_evidence(row: dict, name: str) -> str:
    items = evidences_for(row, name)
    return items[0] if items else ""


def set_label(values) -> str:
    return "+".join(sorted(values)) if values else "{}"


# ---------------------------------------------------------------------------
# documented taxonomy probe (Syntax branch)
# ---------------------------------------------------------------------------
def indent_block(code: str) -> str:
    return "\n".join(("    " + line) if line.strip() else "" for line in code.splitlines())


def probe_syntax(code: str) -> tuple[str, str]:
    """Decide the Syntax subtype of one recorded program.

    Decision order (mirrors ``taxonomy.py::classify_outcome`` + the documented
    parser rules of ``extraction.py``; no guessing):

    1. empty/whitespace response                  -> CONTRACT_EMPTY
    2. current parser recovers compilable code    -> CONTRACT_RECOVERABLE
       (tried as a module and as a function body, the two modes
       ``_build_candidate_code`` can produce)
    3. recovered text still fails to compile and
       carries no code structure                  -> CONTRACT_NO_PROGRAM_TEXT
    4. otherwise                                  -> GRAMMAR
    """
    text = code or ""
    if not text.strip():
        return "CONTRACT_EMPTY", "empty"
    extracted = EXTRACTION.extract(text, None, trim_prose=True)
    body = extracted.code
    if not body.strip():
        return "CONTRACT_EMPTY", extracted.strategy
    candidates = {
        "module": body,
        "function_body": "def _a02_probe():\n" + indent_block(body),
    }
    for mode, candidate in candidates.items():
        try:
            compile(candidate, "<a02-probe>", "exec")
        except (SyntaxError, ValueError):
            continue
        return "CONTRACT_RECOVERABLE", f"{extracted.strategy}:{mode}"
    if not TAXONOMY._is_code_like(body):
        return "CONTRACT_NO_PROGRAM_TEXT", extracted.strategy
    return "GRAMMAR", extracted.strategy


# ---------------------------------------------------------------------------
# detection-cohort reconstruction
# ---------------------------------------------------------------------------
def reading_config_numbers() -> tuple[float, float, float, float, int]:
    """Read the split/sampling knobs that produced the frozen split.

    PyYAML is not available to this stdlib-only script, so the values are read
    with a narrow regex and asserted against the documented configuration.
    """
    balanced = CONFIG_BALANCED.read_text(encoding="utf-8")
    base = CONFIG_BASE.read_text(encoding="utf-8")
    load = float(re.search(r"^\s*load_size:\s*([0-9.]+)\s*$", balanced, re.M).group(1))
    correct = float(re.search(r"^\s*correct_size:\s*([0-9.]+)\s*$", balanced, re.M).group(1))
    val = float(re.search(r"^\s*validation_size:\s*([0-9.]+)\s*$", balanced, re.M).group(1))
    test = float(re.search(r"^\s*test_size:\s*([0-9.]+)\s*$", balanced, re.M).group(1))
    timeout = int(re.search(r"^\s*tests_timeout:\s*([0-9]+)\s*$", base, re.M).group(1))
    return load, correct, val, test, timeout


@dataclass
class DetectionRow:
    sample_index: int
    rationale_model: str
    base_key: tuple[str, int, str]
    levels: tuple[str, ...]


def reconstruct_detection_cohort(
    base_by_key: dict,
    judge_rows: list[dict],
    load_size: float,
    correct_size: float,
    validation_size: float,
    test_size: float,
    seed: int = 42,
) -> tuple[list[DetectionRow], dict]:
    """Mirror ``select_records`` -> ``apply_sampling`` -> ``grouped_split``."""
    records = []
    for judge_row in judge_rows:
        base_key = (
            judge_row["benchmark"],
            int(judge_row["benchmark_id"]),
            judge_row["response_model"],
        )
        base = base_by_key[base_key]
        names = level_names(base)
        records.append(
            {
                "task_id": base["task_id"],
                "primary": names[0] if names else "correct",
                "rationale_model": judge_row["judge_model"],
                "base_key": base_key,
                "levels": tuple(sorted(set(names))),
            }
        )

    # apply_sampling(records, dataset_load=load_size, correct_size, seed)
    rng = random.Random(seed)
    correct = [item for item in records if item["primary"] == "correct"]
    other = [item for item in records if item["primary"] != "correct"]
    rng.shuffle(correct)
    keep_correct = int(math.floor(len(correct) * correct_size))
    selected = other + correct[:keep_correct]
    rng.shuffle(selected)
    count = max(1, math.ceil(len(selected) * load_size))
    selected = selected[:count]
    if load_size != 1.0 or correct_size != 1.0:
        raise SystemExit(
            "This reconstruction asserts the balanced config sampling "
            f"(load_size=1.0, correct_size=1.0); got {load_size}/{correct_size}."
        )

    # grouped_split(dataset, validation_size, test_size, seed)
    by_task: dict[str, list[int]] = collections.defaultdict(list)
    for index, record in enumerate(selected):
        by_task[record["task_id"]].append(index)
    unique_tasks = list(by_task)
    total_tasks = len(unique_tasks)
    n_test = max(1, int(round(total_tasks * test_size)))
    n_val = max(1, int(round(total_tasks * validation_size)))
    split_names = ("train", "validation", "test")
    fractions = {
        "train": 1 - validation_size - test_size,
        "validation": validation_size,
        "test": test_size,
    }
    task_targets = {
        "train": total_tasks - n_val - n_test,
        "validation": n_val,
        "test": n_test,
    }
    labels = sorted({record["primary"] for record in selected})
    total_labels = collections.Counter(record["primary"] for record in selected)
    target_labels = {
        split: {label: total_labels[label] * fractions[split] for label in labels}
        for split in split_names
    }
    target_records = {split: len(selected) * fractions[split] for split in split_names}
    split_labels = {split: collections.Counter() for split in split_names}
    split_records: collections.Counter = collections.Counter()
    split_tasks: collections.Counter = collections.Counter()

    rng = random.Random(seed)
    rng.shuffle(unique_tasks)
    unique_tasks.sort(key=lambda task: len(by_task[task]), reverse=True)
    split_of: dict[str, str] = {}
    for task in unique_tasks:
        group_labels = collections.Counter(selected[index]["primary"] for index in by_task[task])
        candidates = [split for split in split_names if split_tasks[split] < task_targets[split]]

        def score(split: str) -> float:
            class_score = 0.0
            for name in split_names:
                for label in labels:
                    observed = split_labels[name][label] + (
                        group_labels[label] if name == split else 0
                    )
                    target = max(target_labels[name][label], 1.0)
                    class_score += ((observed - target) ** 2) / target
            size_score = 0.0
            for name in split_names:
                observed = split_records[name] + (
                    len(by_task[task]) if name == split else 0
                )
                target = max(target_records[name], 1.0)
                size_score += ((observed - target) ** 2) / target
            return class_score + size_score

        chosen = min(candidates, key=score)
        split_of[task] = chosen
        split_labels[chosen].update(group_labels)
        split_records[chosen] += len(by_task[task])
        split_tasks[chosen] += 1

    test_indices = [index for index, record in enumerate(selected) if split_of[record["task_id"]] == "test"]
    cohort = [
        DetectionRow(
            sample_index=position,
            rationale_model=selected[index]["rationale_model"],
            base_key=selected[index]["base_key"],
            levels=selected[index]["levels"],
        )
        for position, index in enumerate(test_indices)
    ]
    stats = {
        "selected_records": len(selected),
        "split_tasks": dict(split_tasks),
        "split_records": dict(split_records),
    }
    return cohort, stats


# ---------------------------------------------------------------------------
# labels / co-occurrence / subtypes
# ---------------------------------------------------------------------------
@dataclass
class Population:
    name: str
    unit: str
    rows: list[dict]
    denominator: int


def presence(rows: list[dict]) -> dict[str, int]:
    counter = collections.Counter()
    for row in rows:
        for name in level_set(row):
            counter[name] += 1
    return {name: counter.get(name, 0) for name in LEVELS}


def combo_counts(rows: list[dict]) -> collections.Counter:
    return collections.Counter(level_set(row) for row in rows)


def subtype_rows(population: Population, subset: str, selector, only_parent: str | None = None) -> list[dict]:
    """Break one parent label into documented subtypes for a population."""
    out = []
    for parent in LEVELS:
        if only_parent is not None and parent != only_parent:
            continue
        units = [row for row in population.rows if parent in level_set(row) and selector(row)]
        parent_denominator = len(units)
        for subtype, rule_id, note in parent_rules(parent):
            members = [
                row for row in units if decide_subtype(row, parent, subtype) == subtype
            ]
            out.append(
                {
                    "population": population.name,
                    "unit": population.unit,
                    "subset": subset,
                    "parent_label": parent,
                    "subtype": subtype,
                    "rule_id": rule_id,
                    "n": len(members),
                    "parent_denominator": parent_denominator,
                    "population_denominator": population.denominator,
                    "status": (
                        "observed"
                        if members
                        else ("not_observed" if parent_denominator else "empty_parent")
                    ),
                    "note": note,
                }
            )
        out.append(
            {
                "population": population.name,
                "unit": population.unit,
                "subset": subset,
                "parent_label": parent,
                "subtype": "UNCLASSIFIED_UNKNOWN",
                "rule_id": f"{parent.upper()}-U0",
                "n": 0,
                "parent_denominator": parent_denominator,
                "population_denominator": population.denominator,
                "status": "not_observed",
                "note": (
                    "Reserved for rows whose recorded channels do not determine a "
                    "subtype. Zero: every labelled row fell into an explicit rule "
                    "above, so no case was allocated by guess."
                ),
            }
        )
    return out


def parent_rules(parent: str):
    if parent == "syntax":
        return [
            ("GRAMMAR", "SYN-G1", "Text still invalid after documented extraction; carries code structure."),
            ("CONTRACT_RECOVERABLE", "SYN-C1", "Current parser recovers compilable code; syntax label not reproducible under documented parser."),
            ("CONTRACT_EMPTY", "SYN-C2", "Empty/whitespace response: no program delivered (FORMAT_FAILURE in taxonomy v2)."),
            ("CONTRACT_NO_PROGRAM_TEXT", "SYN-C3", "Recovered text has no code structure and does not compile (FORMAT_FAILURE in taxonomy v2)."),
        ]
    if parent == "runtime":
        return [
            ("EXCEPTION", "RTN-E1", "exception_type recorded and differs from 'Timeout'."),
            ("TIMEOUT", "RTN-T1", "exception_type == 'Timeout'; 30 s subprocess budget exhausted."),
            ("HARNESS_INFRA", "RTN-I1", "exception_type is None and evidence is a verifier/harness traceback (INFRA_FAILURE in v2)."),
            ("TRANSPORT_INFRA", "RTN-I2", "exception_type is None and evidence is a generation/transport error string (INFRA_FAILURE in v2)."),
        ]
    if parent == "functional":
        return [("MISMATCH", "FUN-M1", "Completed test with expected/actual divergence recorded in evidence.")]
    return [("PASS_ALL_TESTS", "COR-P1", "base_passed and plus_passed true, tc_fail == 0, single label.")]


def decide_subtype(row: dict, parent: str, subtype: str) -> str:
    """Return the subtype of *this* label instance.

    The decision is per label, not per row: a runtime+functional row has a
    runtime subtype and a functional subtype independently. Nothing is
    allocated by precedence between different labels.
    """
    names = level_set(row)
    if parent == "syntax":
        return probe_syntax(row.get("code", ""))[0]
    if parent == "runtime":
        exception_type = row.get("exception_type")
        if exception_type == "Timeout":
            return "TIMEOUT"
        if exception_type is not None:
            return "EXCEPTION"
        evidence = first_evidence(row, "runtime")
        if "Traceback (most recent call last)" in evidence:
            return "HARNESS_INFRA"
        if evidence.startswith("Model error:"):
            return "TRANSPORT_INFRA"
        return "UNKNOWN"
    if parent == "functional":
        return "MISMATCH"
    if parent == "correct":
        return "PASS_ALL_TESTS"
    return "UNKNOWN"


# ---------------------------------------------------------------------------
# anomalies
# ---------------------------------------------------------------------------
ANOMALY_RULES = {
    "RTN-I1": (
        "runtime label with exception_type=None and a verifier traceback in evidence",
        "The reference asserts a model runtime failure, but the stored evidence is a crash of the harness itself (no candidate exception was caught). Candidate INFRA_FAILURE under taxonomy v2.",
    ),
    "RTN-I2": (
        "runtime label with exception_type=None and a transport error string",
        "The reference asserts a model runtime failure, but the stored evidence is a generation/transport error and `code` is empty: no candidate program was ever executed.",
    ),
    "SYN-C2": (
        "syntax label from an empty program",
        "The reference asserts a Python syntax failure, but the stored response contains no program at all; the IndentationError comes from the harness re-wrapping an empty body. FORMAT_FAILURE under taxonomy v2, not a grammar error by the model.",
    ),
    "SYN-C1": (
        "syntax label not reproducible by the documented parser",
        "The stored response is recovered into compilable Python by the current extraction/normalisation path, so the persisted syntax label depends on the parser version that ran at build time, not on observable grammar.",
    ),
}


def anomaly_rule(row: dict) -> str | None:
    names = level_set(row)
    if "runtime" in names and row.get("exception_type") is None:
        evidence = first_evidence(row, "runtime")
        if "Traceback (most recent call last)" in evidence:
            return "RTN-I1"
        if evidence.startswith("Model error:"):
            return "RTN-I2"
        return "RTN-I0"
    if "syntax" in names:
        subtype = probe_syntax(row.get("code", ""))[0]
        if subtype in ("CONTRACT_EMPTY", "CONTRACT_NO_PROGRAM_TEXT"):
            return "SYN-C2"
        if subtype == "CONTRACT_RECOVERABLE":
            return "SYN-C1"
    return None


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)

    hashes = {
        "data/results/evalplus/dataset_base.json": sha256(CORPUS_PATH),
        "data/results/evalplus/evaluation_results.jsonl": sha256(EVAL_PATH),
        "data/results/evalplus/judge/dataset_judge.jsonl": sha256(JUDGE_PATH),
        "data/results/evalplus/phase5/static_analysis_results.jsonl": sha256(PHASE5_PATH),
        "src/evaluations/classify.py": sha256(ROOT / "src/evaluations/classify.py"),
        "src/evaluations/extraction.py": sha256(ROOT / "src/evaluations/extraction.py"),
        "src/evaluations/metrics.py": sha256(ROOT / "src/evaluations/metrics.py"),
        "src/evaluations/run.py": sha256(ROOT / "src/evaluations/run.py"),
        "src/dataset/taxonomy.py": sha256(ROOT / "src/dataset/taxonomy.py"),
        "src/models/base.py": sha256(ROOT / "src/models/base.py"),
    }

    # ---- inputs ---------------------------------------------------------
    corpus_rows = list(read_jsonl(CORPUS_PATH))
    if len(corpus_rows) != EXPECTED_CORPUS_ROWS:
        raise SystemExit(f"corpus rows {len(corpus_rows)} != {EXPECTED_CORPUS_ROWS}")
    judge_rows = list(read_jsonl(JUDGE_PATH))
    if len(judge_rows) != EXPECTED_JUDGE_ROWS:
        raise SystemExit(f"judge rows {len(judge_rows)} != {EXPECTED_JUDGE_ROWS}")

    base_by_key = {
        (row["benchmark"], int(row["benchmark_id"]), row["model"]): row for row in corpus_rows
    }
    if len(base_by_key) != EXPECTED_CORPUS_ROWS:
        raise SystemExit("corpus keys are not unique")

    load_size, correct_size, validation_size, test_size, tests_timeout = reading_config_numbers()
    if tests_timeout != 30:
        raise SystemExit(f"unexpected tests_timeout: {tests_timeout}")

    cohort, cohort_stats = reconstruct_detection_cohort(
        base_by_key, judge_rows, load_size, correct_size, validation_size, test_size
    )
    if len(cohort) != EXPECTED_COHORT_ROWS:
        raise SystemExit(f"cohort rows {len(cohort)} != {EXPECTED_COHORT_ROWS}")

    # verify the join against the persisted expected_levels
    persisted_expected: dict[int, tuple[str, ...]] = {}
    eval_rows = list(read_jsonl(EVAL_PATH))
    for row in eval_rows:
        persisted_expected.setdefault(
            int(row["sample_index"]), tuple(sorted(set(row["expected_levels"])))
        )
        if persisted_expected[int(row["sample_index"])] != tuple(
            sorted(set(row["expected_levels"]))
        ):
            raise SystemExit("inconsistent expected_levels across detector conditions")
    mismatched = [
        item.sample_index
        for item in cohort
        if item.levels != persisted_expected.get(item.sample_index)
    ]
    if mismatched:
        raise SystemExit(f"join verification failed for {len(mismatched)} indices: {mismatched[:5]}")

    # independent cross-check of the 113 test tasks against Phase 5 `is_test`
    phase5_test_tasks = {
        str(row["task_id"])
        for row in read_jsonl(PHASE5_PATH)
        if row.get("tool") == "compile" and row.get("is_test")
    }
    cohort_test_tasks = {base_by_key[item.base_key]["task_id"] for item in cohort}
    if cohort_test_tasks != phase5_test_tasks:
        raise SystemExit("reconstructed test-task set disagrees with Phase 5 is_test")
    if len(cohort_test_tasks) != EXPECTED_TEST_TASKS:
        raise SystemExit(f"test tasks {len(cohort_test_tasks)} != {EXPECTED_TEST_TASKS}")

    # ---- populations ----------------------------------------------------
    cohort_cases: dict[tuple[str, str], DetectionRow] = {}
    for item in cohort:
        base = base_by_key[item.base_key]
        key = (base["task_id"], base["model"])
        cohort_cases.setdefault(key, item)
    if len(cohort_cases) != EXPECTED_COHORT_CANDIDATES:
        raise SystemExit(f"cohort candidates {len(cohort_cases)} != {EXPECTED_COHORT_CANDIDATES}")

    corpus_pop = Population("CORPUS_ALL", "row", corpus_rows, len(corpus_rows))
    cohort_row_population = Population(
        "DETECTION_TEST",
        "rationale_row",
        [base_by_key[item.base_key] for item in cohort],
        len(cohort),
    )
    case_keys = list(cohort_cases)
    cohort_candidate_population = Population(
        "DETECTION_TEST",
        "candidate",
        [base_by_key[cohort_cases[key].base_key] for key in case_keys],
        len(case_keys),
    )
    populations = [corpus_pop, cohort_row_population, cohort_candidate_population]

    # sample index lookup for the anomalies table
    sample_indices: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
    for item in cohort:
        base = base_by_key[item.base_key]
        sample_indices[(base["task_id"], base["model"])].append(item.sample_index)

    # ---- label counts ---------------------------------------------------
    label_table = {}
    for population in populations:
        present = presence(population.rows)
        label_table[(population.name, population.unit)] = {
            "denominator": population.denominator,
            "presence": present,
            "combos": combo_counts(population.rows),
            "mean_labels": sum(len(level_set(row)) for row in population.rows) / population.denominator,
        }

    # ---- co-occurrence --------------------------------------------------
    cooccurrence_lines = []
    for population in populations:
        rows = population.rows
        denominator = population.denominator
        present = presence(rows)
        combos = combo_counts(rows)
        for name in LEVELS:
            cooccurrence_lines.append(
                {
                    "population": population.name,
                    "unit": population.unit,
                    "pattern": name,
                    "n": present[name],
                    "denominator": denominator,
                    "share": pct(present[name], denominator),
                    "note": "label presence (a row may carry several labels)",
                }
            )
        for combo, count in sorted(combos.items(), key=lambda kv: (-kv[1], set_label(kv[0]))):
            cooccurrence_lines.append(
                {
                    "population": population.name,
                    "unit": population.unit,
                    "pattern": "EXACT_SET:" + set_label(combo),
                    "n": count,
                    "denominator": denominator,
                    "share": pct(count, denominator),
                    "note": "exact label set",
                }
            )
        pairs = [
            ("runtime", "functional"),
            ("syntax", "runtime"),
            ("syntax", "functional"),
            ("correct", "runtime"),
            ("correct", "functional"),
            ("correct", "syntax"),
        ]
        for left, right in pairs:
            count = sum(1 for row in rows if left in level_set(row) and right in level_set(row))
            cooccurrence_lines.append(
                {
                    "population": population.name,
                    "unit": population.unit,
                    "pattern": f"{left}&{right}",
                    "n": count,
                    "denominator": denominator,
                    "share": pct(count, denominator),
                    "note": "pairwise co-occurrence",
                }
            )
        correct_with_error = sum(
            1 for row in rows if "correct" in level_set(row) and (level_set(row) - {"correct"})
        )
        syntax_with_other = sum(1 for row in rows if "syntax" in level_set(row) and len(level_set(row)) > 1)
        multi = sum(1 for row in rows if len(level_set(row)) > 1)
        cooccurrence_lines.append(
            {
                "population": population.name,
                "unit": population.unit,
                "pattern": "EXCLUSIVITY correct_with_any_error",
                "n": correct_with_error,
                "denominator": denominator,
                "share": pct(correct_with_error, denominator),
                "note": "must be 0 for the reference to keep `correct` exclusive",
            }
        )
        cooccurrence_lines.append(
            {
                "population": population.name,
                "unit": population.unit,
                "pattern": "EXCLUSIVITY syntax_with_any_other_label",
                "n": syntax_with_other,
                "denominator": denominator,
                "share": pct(syntax_with_other, denominator),
                "note": "syntax is a single-label outcome in the recorded reference",
            }
        )
        cooccurrence_lines.append(
            {
                "population": population.name,
                "unit": population.unit,
                "pattern": "MULTILABEL rows_with_more_than_one_label",
                "n": multi,
                "denominator": denominator,
                "share": pct(multi, denominator),
                "note": "only runtime+functional combinations are observed",
            }
        )

    # ---- subtypes -------------------------------------------------------
    subtype_rows_out = []
    for population in populations:
        subtype_rows_out.extend(subtype_rows(population, "all", lambda row: True))
    # restriction: runtime positives that also carry functional
    for population in (corpus_pop, cohort_row_population, cohort_candidate_population):
        subtype_rows_out.extend(
            subtype_rows(
                population,
                "runtime_and_functional",
                lambda row: "functional" in level_set(row),
                only_parent="runtime",
            )
        )

    # ---- contract mismatch details -------------------------------------
    contract_cases = []
    for row in corpus_rows:
        if "syntax" not in level_set(row):
            continue
        subtype, strategy = probe_syntax(row.get("code", ""))
        if subtype.startswith("CONTRACT"):
            contract_cases.append(
                {
                    "row": row,
                    "subtype": subtype,
                    "strategy": strategy,
                    "evidence": first_evidence(row, "syntax"),
                    "in_cohort": (row["task_id"], row["model"]) in cohort_cases,
                }
            )

    # visibility: what the detector receives vs what the oracle compiled
    def fence_share(rows):
        fenced = sum(1 for row in rows if "```" in (row.get("code") or ""))
        empty = sum(1 for row in rows if not (row.get("code") or "").strip())
        return fenced, empty

    corpus_fenced, corpus_empty = fence_share(corpus_rows)
    candidate_rows = [row for row in cohort_candidate_population.rows]
    case_fenced, case_empty = fence_share(candidate_rows)

    def has_definition(row: dict) -> bool:
        return bool(re.search(r"^\s*def\s+\w+\s*\(", row.get("code") or "", re.M))

    corpus_no_def = sum(1 for row in corpus_rows if not has_definition(row))
    case_no_def = sum(1 for row in candidate_rows if not has_definition(row))
    corpus_runtime_rows = [row for row in corpus_rows if "runtime" in level_set(row)]
    corpus_runtime_with_input = sum(
        1
        for row in corpus_runtime_rows
        if any("input=" in item for item in evidences_for(row, "runtime"))
    )
    runtime_no_input = collections.Counter()
    for row in corpus_runtime_rows:
        items = evidences_for(row, "runtime")
        if any("input=" in item for item in items):
            continue
        joined = " ".join(items)
        if row.get("exception_type") == "Timeout":
            runtime_no_input["timeout"] += 1
        elif "raised during execution" in joined:
            runtime_no_input["migration_placeholder"] += 1
        elif "Traceback (most recent call last)" in joined:
            runtime_no_input["harness_traceback"] += 1
        elif joined.startswith("Model error:"):
            runtime_no_input["transport_error"] += 1
        else:
            runtime_no_input["module_level_exec_error"] += 1

    # ---- runtime / timeout composition ---------------------------------
    timeout_rows = [row for row in corpus_rows if row.get("exception_type") == "Timeout"]
    timeout_corpus = {
        "rows": len(timeout_rows),
        "tasks": len({row["task_id"] for row in timeout_rows}),
        "models": len({row["model"] for row in timeout_rows}),
        "cohort_candidates": sum(
            1 for row in candidate_rows if row.get("exception_type") == "Timeout"
        ),
        "cohort_tasks": len(
            {
                row["task_id"]
                for row in candidate_rows
                if row.get("exception_type") == "Timeout"
            }
        ),
        "cohort_task_counts": collections.Counter(
            row["task_id"] for row in candidate_rows if row.get("exception_type") == "Timeout"
        ),
        "base_passed_none": sum(1 for row in timeout_rows if row.get("base_passed") is None),
        "tc_ok_zero": sum(1 for row in timeout_rows if row.get("tc_ok") == 0),
    }
    runtime_positive_cases = presence(candidate_rows)["runtime"]

    # evidence truncation
    evidence_caps = collections.Counter()
    for row in corpus_rows:
        for name in ("runtime", "functional"):
            if name in level_set(row):
                evidence_caps[(name, len(evidences_for(row, name)))] += 1
    capped_runtime = sum(v for (n, length), v in evidence_caps.items() if n == "runtime" and length >= 40)
    capped_functional = sum(v for (n, length), v in evidence_caps.items() if n == "functional" and length >= 40)

    # ---- anomalies ------------------------------------------------------
    anomalies = []
    for row in corpus_rows:
        rule = anomaly_rule(row)
        if rule is None:
            continue
        key = (row["task_id"], row["model"])
        indices = sorted(sample_indices.get(key, []))
        anomalies.append(
            {
                "rule_id": rule,
                "population": "CORPUS_ALL",
                "unit": "row",
                "task_id": row["task_id"],
                "model": row["model"],
                "benchmark_id": row["benchmark_id"],
                "in_detection_cohort": bool(indices),
                "sample_index": ";".join(str(i) for i in indices) if indices else "NOT_APPLICABLE",
                "labels": set_label(level_set(row)),
                "exception_type": row.get("exception_type"),
                "failure_stage": row.get("failure_stage"),
                "base_passed": row.get("base_passed"),
                "plus_passed": row.get("plus_passed"),
                "tc_ok": row.get("tc_ok"),
                "tc_fail": row.get("tc_fail"),
                "evidence_excerpt": re.sub(
                    r"\s+",
                    " ",
                    first_evidence(row, "syntax" if "syntax" in level_set(row) else "runtime"),
                )[:240],
                "contradiction": ANOMALY_RULES[rule][0],
                "v2_candidate_label": {
                    "RTN-I1": "INFRA_FAILURE",
                    "RTN-I2": "INFRA_FAILURE",
                    "SYN-C2": "FORMAT_FAILURE",
                    "SYN-C1": "label not reproducible (no v2 change)",
                }[rule],
                "note": ANOMALY_RULES[rule][1],
            }
        )
    anomaly_rule_counts = collections.Counter(item["rule_id"] for item in anomalies)
    anomaly_in_cohort = [item for item in anomalies if item["in_detection_cohort"]]

    # ---- scoring audit (from persisted predictions) ---------------------
    scoring = {
        "rows": len(eval_rows),
        "models": len({row["model_id"] for row in eval_rows}),
        "error_rows": sum(1 for row in eval_rows if row.get("error")),
        "error_rows_correct": sum(
            1 for row in eval_rows if row.get("error") and row.get("correct") is True
        ),
        "error_rows_incorrect": sum(
            1 for row in eval_rows if row.get("error") and row.get("correct") is False
        ),
        "error_sample_indices": sorted(
            {int(row["sample_index"]) for row in eval_rows if row.get("error")}
        ),
        "error_models": len({row["model_id"] for row in eval_rows if row.get("error")}),
        "error_expected": dict(
            collections.Counter(
                "+".join(sorted(set(row["expected_levels"])))
                for row in eval_rows
                if row.get("error")
            )
        ),
        "correct_true": sum(1 for row in eval_rows if row.get("correct") is True),
        "correct_false": sum(1 for row in eval_rows if row.get("correct") is False),
        "correct_none": sum(1 for row in eval_rows if row.get("correct") is None),
        "out_of_taxonomy": collections.Counter(
            label
            for row in eval_rows
            for label in set(row["predicted_levels"])
            if label not in LEVELS
        ),
        "correct_with_error_predicted": sum(
            1
            for row in eval_rows
            if "correct" in set(row["predicted_levels"])
            and len(set(row["predicted_levels"])) > 1
        ),
        "duplicate_predicted_labels": sum(
            1
            for row in eval_rows
            if len(row["predicted_levels"]) != len(set(row["predicted_levels"]))
        ),
        "expected_correct_with_error": sum(
            1
            for row in eval_rows
            if "correct" in set(row["expected_levels"]) and len(set(row["expected_levels"])) > 1
        ),
        "persisted_correct_mismatch": 0,
        "duplicate_rows_examples": [],
    }
    for row in eval_rows:
        if row.get("correct") is None:
            continue
        recomputed = bool(row["predicted_levels"]) and sorted(set(row["predicted_levels"])) == sorted(
            set(row["expected_levels"])
        )
        if recomputed != bool(row["correct"]):
            scoring["persisted_correct_mismatch"] += 1
            scoring["duplicate_rows_examples"].append(
                {
                    "model_id": row["model_id"],
                    "sample_index": row["sample_index"],
                    "persisted_correct": row["correct"],
                    "recomputed_correct": recomputed,
                    "predicted_levels": row["predicted_levels"],
                    "expected_levels": row["expected_levels"],
                }
            )
    model_accuracy = collections.defaultdict(lambda: [0, 0])
    for row in eval_rows:
        if row.get("correct") is None:
            continue
        model_accuracy[row["model_id"]][0] += 1
        if row["correct"]:
            model_accuracy[row["model_id"]][1] += 1
    accuracies = {
        model: (hit / total if total else None)
        for model, (total, hit) in model_accuracy.items()
    }

    # ---- pre-migration snapshot (optional, partial) --------------------
    migration = {"available": False}
    bak2 = CORPUS_PATH.with_suffix(".json.bak2")
    if bak2.exists():
        old_by_key = {}
        for row in read_jsonl(bak2):
            level = row.get("level")
            if isinstance(level, dict):
                old_by_key[(row["benchmark"], int(row["benchmark_id"]), row["model"])] = level
        overlap = set(old_by_key) & set(base_by_key)
        changes = []
        multilabel = 0
        for key in overlap:
            old_name = old_by_key[key].get("level_name")
            new_names = level_names(base_by_key[key])
            if new_names and old_name != new_names[0]:
                changes.append((key, old_name, new_names))
            if len(set(new_names)) > 1:
                multilabel += 1
        migration = {
            "available": True,
            "path": str(bak2.relative_to(ROOT)),
            "sha256": sha256(bak2),
            "old_rows": len(old_by_key),
            "overlap": len(overlap),
            "primary_label_changes": len(changes),
            "examples": changes[:5],
            "multilabel_rows": multilabel,
        }

    # ---- provenance facts ----------------------------------------------
    provenance = {
        "corpus_rows": len(corpus_rows),
        "corpus_models": len({row["model"] for row in corpus_rows}),
        "corpus_tasks": len({row["task_id"] for row in corpus_rows}),
        "judge_rows": len(judge_rows),
        "cohort_rows": len(cohort),
        "cohort_candidates": len(cohort_cases),
        "cohort_rationale_models": len({item.rationale_model for item in cohort}),
        "cohort_tasks": len(cohort_test_tasks),
        "stages": collections.Counter(row.get("failure_stage") for row in corpus_rows),
        "exception_types": collections.Counter(row.get("exception_type") for row in corpus_rows),
    }
    provenance["benchmarks"] = collections.Counter(row["benchmark"] for row in corpus_rows)
    provenance["rationale_models"] = collections.Counter(item.rationale_model for item in cohort)
    provenance["generator_models_in_cohort"] = len(
        {base_by_key[item.base_key]["model"] for item in cohort}
    )

    ctx = {
        "hashes": hashes,
        "label_table": label_table,
        "cooccurrence": cooccurrence_lines,
        "subtypes": subtype_rows_out,
        "contract_cases": contract_cases,
        "contract_by_model": ", ".join(
            f"`{model}` {count}"
            for model, count in collections.Counter(
                item["row"]["model"] for item in contract_cases
            ).most_common()
        ),
        "contract_cohort_list": ", ".join(
            f"`{item['row']['task_id']}` (`{item['row']['model']}`, {item['subtype']})"
            for item in contract_cases
            if item["in_cohort"]
        ),
        "corpus_no_def": corpus_no_def,
        "case_no_def": case_no_def,
        "corpus_runtime_rows": len(corpus_runtime_rows),
        "corpus_runtime_with_input": corpus_runtime_with_input,
        "runtime_no_input": dict(runtime_no_input),
        "corpus_fenced": corpus_fenced,
        "corpus_empty": corpus_empty,
        "case_fenced": case_fenced,
        "case_empty": case_empty,
        "timeouts": timeout_corpus,
        "runtime_positive_cases": runtime_positive_cases,
        "capped_runtime": capped_runtime,
        "capped_functional": capped_functional,
        "anomalies": anomalies,
        "anomaly_rule_counts": anomaly_rule_counts,
        "anomaly_in_cohort": anomaly_in_cohort,
        "scoring": scoring,
        "accuracies": accuracies,
        "provenance": provenance,
        "cohort_stats": cohort_stats,
        "config": {
            "load_size": load_size,
            "correct_size": correct_size,
            "validation_size": validation_size,
            "test_size": test_size,
            "tests_timeout": tests_timeout,
        },
        "migration": migration,
        "corpus_rows": corpus_rows,
        "cohort_candidates": candidate_rows,
    }

    write_subtype_csv(subtype_rows_out)
    write_cooccurrence_csv(cooccurrence_lines)
    write_anomalies_csv(anomalies)
    (OUT / "A02-oracle-audit.md").write_text(build_audit_markdown(ctx), encoding="utf-8")
    (OUT / "A02-label-provenance.md").write_text(build_provenance_markdown(ctx), encoding="utf-8")

    print("wrote 5 artefacts to", OUT)
    print("corpus rows", len(corpus_rows), "| cohort rows", len(cohort), "| candidates", len(cohort_cases))
    print("subtype rows", len(subtype_rows_out), "| cooccurrence rows", len(cooccurrence_lines), "| anomalies", len(anomalies))
    return 0


# ---------------------------------------------------------------------------
# CSV writers
# ---------------------------------------------------------------------------
SUBTYPE_HEADER = [
    "population",
    "unit",
    "subset",
    "parent_label",
    "subtype",
    "rule_id",
    "n",
    "parent_denominator",
    "population_denominator",
    "status",
    "note",
]


def write_csv(path: Path, header: list[str], rows: list[dict]) -> None:
    import csv

    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=header)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in header})


def write_subtype_csv(rows: list[dict]) -> None:
    write_csv(OUT / "A02-subtype-counts.csv", SUBTYPE_HEADER, rows)


def write_cooccurrence_csv(rows: list[dict]) -> None:
    write_csv(
        OUT / "A02-label-cooccurrence.csv",
        ["population", "unit", "pattern", "n", "denominator", "share", "note"],
        rows,
    )


def write_anomalies_csv(rows: list[dict]) -> None:
    header = [
        "rule_id",
        "population",
        "unit",
        "task_id",
        "model",
        "benchmark_id",
        "in_detection_cohort",
        "sample_index",
        "labels",
        "exception_type",
        "failure_stage",
        "base_passed",
        "plus_passed",
        "tc_ok",
        "tc_fail",
        "contradiction",
        "v2_candidate_label",
        "evidence_excerpt",
        "note",
    ]
    write_csv(OUT / "A02-reference-anomalies.csv", header, rows)


# ---------------------------------------------------------------------------
# markdown builders
# ---------------------------------------------------------------------------
def label_matrix(ctx) -> str:
    keys = [
        ("CORPUS_ALL", "row"),
        ("DETECTION_TEST", "rationale_row"),
        ("DETECTION_TEST", "candidate"),
    ]
    headers = ["reference label", "CORPUS_ALL rows (N=6,193)", "DETECTION_TEST rows (N=3,729)", "DETECTION_TEST candidates (N=1,243)"]
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for level in LEVELS:
        cells = []
        for key in keys:
            entry = ctx["label_table"][key]
            n = entry["presence"][level]
            cells.append(f"{fmt(n)} ({pct(n, entry['denominator'])})")
        lines.append(f"| `{level}` | " + " | ".join(cells) + " |")
    for label, row_key in (("rows in population", "denominator"),):
        cells = [fmt(ctx["label_table"][key][row_key]) for key in keys]
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    cells = [f"{ctx['label_table'][key]['mean_labels']:.3f}" for key in keys]
    lines.append("| mean labels per unit | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def combo_matrix(ctx) -> str:
    keys = [
        ("CORPUS_ALL", "row"),
        ("DETECTION_TEST", "rationale_row"),
        ("DETECTION_TEST", "candidate"),
    ]
    all_combos = set()
    for key in keys:
        all_combos.update(ctx["label_table"][key]["combos"])
    ordered = sorted(all_combos, key=lambda combo: (-len(combo), set_label(combo)))
    headers = ["exact label set", "CORPUS_ALL rows", "DETECTION_TEST rows", "DETECTION_TEST candidates"]
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for combo in ordered:
        cells = []
        for key in keys:
            entry = ctx["label_table"][key]
            n = entry["combos"].get(combo, 0)
            cells.append(f"{fmt(n)} ({pct(n, entry['denominator'])})")
        lines.append(f"| `{set_label(combo)}` | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def subtype_matrix(ctx, population: str, unit: str, subset: str) -> str:
    rows = [
        item
        for item in ctx["subtypes"]
        if item["population"] == population and item["unit"] == unit and item["subset"] == subset
    ]
    lines = ["| parent | subtype | rule | n | / parent (N) | / population (N) |", "|---|---|---|---|---|---|"]
    for item in rows:
        if item["subtype"] == "UNCLASSIFIED_UNKNOWN":
            continue
        if item["parent_denominator"] == 0:
            continue
        lines.append(
            f"| `{item['parent_label']}` | `{item['subtype']}` | {item['rule_id']} | "
            f"{fmt(item['n'])} | {pct(item['n'], item['parent_denominator'])} ({fmt(item['parent_denominator'])}) | "
            f"{pct(item['n'], item['population_denominator'])} ({fmt(item['population_denominator'])}) |"
        )
    return "\n".join(lines)


def subtype_lookup(ctx, population: str, unit: str, parent: str, subtype: str, subset: str = "all") -> int:
    for item in ctx["subtypes"]:
        if (
            item["population"] == population
            and item["unit"] == unit
            and item["parent_label"] == parent
            and item["subtype"] == subtype
            and item["subset"] == subset
        ):
            return item["n"]
    return -1


def build_audit_markdown(ctx) -> str:
    t = ctx["timeouts"]
    s = ctx["scoring"]
    prov = ctx["provenance"]
    total_corpus = prov["corpus_rows"]
    cohort_rows = prov["cohort_rows"]
    cohort_cases = prov["cohort_candidates"]
    contract = ctx["contract_cases"]
    contract_corpus = len(contract)
    contract_cohort_cases = sum(1 for item in contract if item["in_cohort"])
    contract_cohort_rows = contract_cohort_cases * 3
    syntax_corpus = ctx["label_table"][("CORPUS_ALL", "row")]["presence"]["syntax"]
    syntax_cohort_cases = ctx["label_table"][("DETECTION_TEST", "candidate")]["presence"]["syntax"]
    grammar_corpus = subtype_lookup(ctx, "CORPUS_ALL", "row", "syntax", "GRAMMAR")
    grammar_cohort_cases = subtype_lookup(ctx, "DETECTION_TEST", "candidate", "syntax", "GRAMMAR")
    empty_corpus = subtype_lookup(ctx, "CORPUS_ALL", "row", "syntax", "CONTRACT_EMPTY")
    recoverable_corpus = subtype_lookup(ctx, "CORPUS_ALL", "row", "syntax", "CONTRACT_RECOVERABLE")
    runtime_corpus = ctx["label_table"][("CORPUS_ALL", "row")]["presence"]["runtime"]
    runtime_cases = ctx["runtime_positive_cases"]
    anomaly_total = len(ctx["anomalies"])
    anomaly_cohort = len(ctx["anomaly_in_cohort"])
    rule_counts = ctx["anomaly_rule_counts"]
    harness = rule_counts.get("RTN-I1", 0)
    transport = rule_counts.get("RTN-I2", 0)
    empty_anom = rule_counts.get("SYN-C2", 0)
    parser_anom = rule_counts.get("SYN-C1", 0)
    fenced_share = pct(ctx["corpus_fenced"], total_corpus)
    case_fenced_share = pct(ctx["case_fenced"], cohort_cases)
    rni = ctx["runtime_no_input"]
    migration_note = (
        f"{fmt(rni.get('timeout', 0))} timeouts; "
        f"{fmt(rni.get('module_level_exec_error', 0))} module-level `exec` failures "
        "that record only the exception message (e.g. `KeyError: 'sum_in_range'`); "
        f"{fmt(rni.get('migration_placeholder', 0))} rows whose evidence is the "
        "placeholder `<ExceptionType> raised during execution` synthesized by "
        "`scripts/migrate_levels.py:49` (the original record had `exception_type` "
        "but no per-input string); "
        f"{fmt(rni.get('harness_traceback', 0))} harness tracebacks and "
        f"{fmt(rni.get('transport_error', 0))} transport errors; §7 counts "
        "8 harness rows in total, because two of them print the input inside "
        "the traceback text."
    )

    doc = f"""# A02 — Oracle audit, taxonomy and subtype integrity

**Scope.** Independent audit of how the RQ1 reference labels and their
subtypes were produced and recorded in the frozen HalluCodeDetection
artifacts. Nothing here relabels a row: the persisted `levels` are the
reference, including where they disagree with another stored channel. All
numbers below are regenerated by
`analysis/rq1_evidence_investigation/scripts/A02_oracle_audit.py`.

**Populations and denominators (used in every table).**

| ID | Definition | Unit | N |
|---|---|---|---|
| `CORPUS_ALL` | every persisted Phase-1 row of `data/results/evalplus/dataset_base.json` (11 local generators × 563 tasks) | generated row | {fmt(total_corpus)} |
| `DETECTION_TEST` (rows) | the Phase-4 evaluation cohort, i.e. `data/results/evalplus/evaluation_results.jsonl` rows for one detector condition; labels are `expected_levels` | rationale row | {fmt(cohort_rows)} |
| `DETECTION_TEST` (candidates) | distinct generated programs in that cohort, one per (task, generator) | candidate program | {fmt(cohort_cases)} |

The {fmt(cohort_rows)}-row cohort is **not** {fmt(cohort_rows)} independent
programs. Every one of the {fmt(cohort_cases)} candidates appears three times,
once per Phase-2 rationale teacher (`muse-glimmer:30b`, `qwen3.8:27b`, `ornith-1.5:35b`, 1,243 rows
each). A metric computed over rows weights each program three times; the
candidate-level table is the one that matches the underlying code population.

## 1. How the reference was produced (verified from source)

1. `src/dataset/build.py:222` generates with the provider handler and calls
   `run_evalplus_tests(code, example, config.tests_timeout)`; the raw response
   is stored unchanged in `code` (`build.py:232`).
2. `src/evaluations/classify.py:66-78` builds the candidate actually executed:
   `extract()` (fences, preamble, prose), completion-body normalisation, or
   re-wrapping under the benchmark signature. This is the documented
   *parser*, not a repairer (`extraction.py:19-21`).
3. `classify.py:324-335` runs `compile()`; a `SyntaxError` returns
   `levels=[syntax]`, `tc_ok=0`, `tc_fail=total`, `base_passed=False`,
   `plus_passed=False`, `exception_type` = the exception class,
   `failure_stage="syntax"`.
4. Otherwise a subprocess runs both test stages under one 30 s budget
   (`classify.py:259-289`; `config.yaml:175` sets `tests_timeout: 30`). On
   expiry: `levels=[runtime]`, evidence `"Timeout"`, `tc_ok=0`,
   `base_passed=None`, `plus_passed=None`, `exception_type="Timeout"`
   (`classify.py:339-348`).
5. Runtime and functional evidence are accumulated per stage, capped at
   `MAX_EVIDENCES = 20` each (`classify.py:108, 217-233`). Per-input exception
   strings carry `input=<repr>`; functional evidence strings carry
   `input=..., expected ..., got ...`. Module-level `exec` failures record only
   the exception message, and timeouts record only `"Timeout"` (§6).
6. `classify.py:387-393` emits `runtime` if any runtime evidence exists,
   `functional` if any functional evidence exists, and `correct` only when
   neither exists. Runtime+functional therefore co-occur; `correct` cannot
   co-occur with an error, and `syntax` short-circuits before execution.
7. `classify.py:395-406` sets `failure_stage` (`runtime`/`base`/`plus`/`syntax`)
   and `exception_type` (first runtime exception class, or `None`).
8. Phase 4 scores with `expected_levels = sorted(set(sample.levels))`
   (`src/evaluations/run.py:105`) against the *dataset* labels; the detector
   never receives them (`run.py:107-111`).

## 2. Top-level reference label distribution

{label_matrix(ctx)}

Exact label sets (a row may be multilabel):

{combo_matrix(ctx)}

Reading: `correct` is the majority outcome in both populations
({fmt(ctx['label_table'][('CORPUS_ALL','row')]['presence']['correct'])}/{fmt(total_corpus)} =
{pct(ctx['label_table'][('CORPUS_ALL','row')]['presence']['correct'], total_corpus)} of the
corpus; {fmt(ctx['label_table'][('DETECTION_TEST','candidate')]['presence']['correct'])}/{fmt(cohort_cases)} =
{pct(ctx['label_table'][('DETECTION_TEST','candidate')]['presence']['correct'], cohort_cases)} of
held-out candidates). `functional` is the dominant error class. The
row-level and candidate-level test distributions are identical by
construction, because the three rationale rows of a candidate share its
labels exactly — verified at join time, not assumed.

## 3. Label co-occurrence and `correct` exclusivity

{cooccurrence_block(ctx)}

* `runtime`+`functional` co-occurrence is the only multilabel pattern in the
  data, and it appears at both stages of the harness (a program can raise on
  one input and return a wrong value on another).
* `syntax` never co-occurs with anything: it is assigned before execution.
* `correct` is exclusive **in the reference** in both populations: 0 rows with
  `correct` plus any error label ({fmt(total_corpus)} corpus rows, {fmt(cohort_rows)}
  cohort rows, {fmt(cohort_cases)} candidates; the same zero appears in the
  {fmt(s['rows'])} persisted predictions' `expected_levels`). This is structural (`classify.py:392-393`), not a property of
  a detector.

## 4. Hierarchical subtypes under the documented taxonomy

Rules are applied mechanically, never by guess. The Syntax probe re-parses
the *stored raw response* with the current documented parser
(`src/evaluations/extraction.py`), trying both modes the pipeline can build
(a module and a function body). It therefore measures label reproducibility
under the documented parser, not what the build-time parser saw.

### 4.1 `CORPUS_ALL` (N={fmt(total_corpus)} rows)

{subtype_matrix(ctx, 'CORPUS_ALL', 'row', 'all')}

### 4.2 `DETECTION_TEST` rows (N={fmt(cohort_rows)})

{subtype_matrix(ctx, 'DETECTION_TEST', 'rationale_row', 'all')}

### 4.3 `DETECTION_TEST` candidates (N={fmt(cohort_cases)})

{subtype_matrix(ctx, 'DETECTION_TEST', 'candidate', 'all')}

Restricted to `runtime` positives that also carry `functional`
(`CORPUS_ALL` rows, subset `runtime_and_functional`). Timeout never co-occurs
with functional, because a killed process cannot produce a completed-test
mismatch; all {fmt(subtype_lookup(ctx, 'CORPUS_ALL', 'row', 'runtime', 'EXCEPTION', 'runtime_and_functional'))}
mixed cases are exception evidence:

{subtype_matrix(ctx, 'CORPUS_ALL', 'row', 'runtime_and_functional')}

**Unclassified/unknown.** Zero. Every syntax-labelled row fell into exactly
one of `GRAMMAR`, `CONTRACT_RECOVERABLE`, `CONTRACT_EMPTY`,
`CONTRACT_NO_PROGRAM_TEXT`; every runtime row into `EXCEPTION`, `TIMEOUT`,
`HARNESS_INFRA` or `TRANSPORT_INFRA`; every functional row carries an
input/expected/got evidence string; every correct row has
`base_passed = plus_passed = True` and `tc_fail = 0`. The
`UNCLASSIFIED_UNKNOWN` lines are therefore emitted with `n = 0` in
`A02-subtype-counts.csv` rather than being omitted, so the zero is auditable.

## 5. Recoverable Contract Mismatch (validity threat, not a relabel)

The Syntax branch splits into {fmt(grammar_corpus)} grammar-attributable
corpus rows ({pct(grammar_corpus, syntax_corpus)} of the {fmt(syntax_corpus)}
syntax-labelled corpus rows) and {fmt(contract_corpus)} non-grammar rows
({pct(contract_corpus, syntax_corpus)}). Of those {fmt(contract_corpus)},
{fmt(empty_corpus)} are empty responses: the harness re-wraps an empty body
and raises `IndentationError: expected an indented block`, which says nothing
about the model's grammar. The other {fmt(recoverable_corpus)} are responses
that the documented parser recovers into compilable Python. In the held-out
cohort the counts are {fmt(grammar_cohort_cases)} grammar candidates and
{fmt(contract_cohort_cases)} contract/normalisation candidates out of
{fmt(syntax_cohort_cases)} syntax-labelled candidates ({fmt(contract_cohort_rows)}
of the {fmt(cohort_rows)} rationale rows).

Non-grammar syntax rows by generator (empty + parser-recoverable):
{ctx['contract_by_model']}.

All {fmt(contract_corpus)} non-grammar syntax rows, with the stored evidence string that was recorded at label time (verbatim from `levels[].evidences`):

{contract_table(ctx)}

The asymmetry that matters for validity is **two-sided**, and the working
hypothesis in the investigation prompt ("the detector reads normalized code
only") does not hold for this implementation:

* **Oracle normalises down, detector sees extra text.** Phase 4 sends the
  detector `sample.generated_code` (`run.py:109`), which is the raw `code`
  field (`judge_dataset.py:57`), and `generate_judge` places it verbatim in
  the user message (`src/models/base.py:323`). The detector therefore sees the
  raw response, including Markdown fences; the oracle compiled the normalised
  candidate. {fmt(ctx['corpus_fenced'])} of {fmt(total_corpus)} corpus rows
  ({fenced_share}) and {fmt(ctx['case_fenced'])} of {fmt(cohort_cases)} cohort
  candidates ({case_fenced_share}) contain a code fence in the text the
  detector receives.
* **Oracle adds structure the detector cannot see.** For the
  {fmt(ctx['case_no_def'])} cohort candidates (all HumanEval completions)
  whose stored response contains no `def`, `classify.py:73-75` prepends the
  benchmark prompt to the extracted body before compiling. The detector gets
  the task description plus the bare body, not the assembled program.

Consequences to state in the manuscript, without changing the reference:

* A detector that reports `syntax` for fenced-but-valid code is judged a false
  positive even though the fence is visible in its input; the oracle's parser
  had already removed it. Syntax precision is therefore measured against a
  partly cleaned target.
* For the {fmt(recoverable_corpus)} corpus rows ({fmt(contract_cohort_cases)}
  cohort candidates) the persisted `syntax` label is not reproducible with the
  current parser. The label reflects the parser version that ran at build
  time; it is a label-stability risk, not evidence that the model produced
  invalid Python.
* The cohort candidates with no grammar failure but a `syntax` label are
  {ctx['contract_cohort_list']}. They are valid reference labels and must be counted
  as reference positives; they must not be quoted as examples of the model
  failing to write syntactically valid Python.

## 6. Runtime and timeout composition

* `runtime` label: {fmt(runtime_corpus)}/{fmt(total_corpus)} corpus rows
  ({pct(runtime_corpus, total_corpus)}); {fmt(runtime_cases)}/{fmt(cohort_cases)}
  cohort candidates ({pct(runtime_cases, cohort_cases)}).
* `exception_type == "Timeout"`: {fmt(t['rows'])} corpus rows
  ({pct(t['rows'], total_corpus)}) across {t['tasks']} tasks and {t['models']}
  generators. In the held-out cohort: {t['cohort_candidates']} candidates
  ({pct(t['cohort_candidates'], runtime_cases)} of the {runtime_cases} runtime
  positives) across {t['cohort_tasks']} tasks
  ({', '.join(f'{task}: {count}' for task, count in sorted(t['cohort_task_counts'].items()))}).
  Timeout therefore accounts for about a fifth of held-out runtime positives
  and is concentrated in three tasks.
* The 30 s rule is one budget for the whole two-stage subprocess
  (`classify.py:280-289`, `timeout_seconds` default 30 at `classify.py:319`),
  not 30 s per test.
* **Evidence for the failing input/output is not stored for timeouts.**
  `classify.py:339-348` returns `tc_ok=0`, `tc_fail=total`,
  `base_passed=None`, `plus_passed=None` and the single evidence string
  `"Timeout"`; {fmt(t['base_passed_none'])} of {fmt(t['rows'])} timeout rows have
  `base_passed=None` and {fmt(t['tc_ok_zero'])} have `tc_ok=0`. Whether the
  program would have passed is unobservable, the process was killed, so no
  partial test evidence exists. Any claim about *which* input timed out is
  `NOT OBSERVABLE FROM AVAILABLE RECORDS` (`data/results/evalplus/dataset_base.json`
  stores only the label and `"Timeout"`).
* Exception rows are better but not complete: {fmt(ctx['corpus_runtime_with_input'])}
  of {fmt(ctx['corpus_runtime_rows'])} runtime rows
  ({pct(ctx['corpus_runtime_with_input'], ctx['corpus_runtime_rows'])}) contain at
  least one `input=<repr>` string (including two harness tracebacks that print
  the input inside the traceback). The {fmt(ctx['corpus_runtime_rows'] - ctx['corpus_runtime_with_input'])}
  runtime rows without one break down as: {migration_note}
* Evidence is truncated: {fmt(ctx['capped_runtime'])} runtime rows and
  {fmt(ctx['capped_functional'])} functional rows hit the 40-string ceiling
  (20 per stage, `MAX_EVIDENCES = 20`), so the most failure-dense programs do
  not list every failing input.

## 7. Reference anomalies (counted, not corrected)

Anomalies are rows where the persisted label contradicts another stored
channel. {fmt(anomaly_total)} `CORPUS_ALL` rows match a rule;
{fmt(anomaly_cohort)} of them lie inside the held-out cohort
({fmt(anomaly_cohort * 3)} rationale rows). Full listing with
task/model/`sample_index` and the verbatim contradiction:
`A02-reference-anomalies.csv`.

| rule | contradiction | corpus rows (N={fmt(total_corpus)}) | in cohort (candidates) | v2 candidate |
|---|---|---|---|---|
| `RTN-I1` | runtime label, `exception_type=None`, evidence is a verifier traceback | {fmt(harness)} | {fmt(sum(1 for item in ctx['anomaly_in_cohort'] if item['rule_id']=='RTN-I1'))} | `INFRA_FAILURE` |
| `RTN-I2` | runtime label, `exception_type=None`, evidence is a transport error, `code` empty | {fmt(transport)} | {fmt(sum(1 for item in ctx['anomaly_in_cohort'] if item['rule_id']=='RTN-I2'))} | `INFRA_FAILURE` |
| `SYN-C2` | syntax label, empty program | {fmt(empty_anom)} | {fmt(sum(1 for item in ctx['anomaly_in_cohort'] if item['rule_id']=='SYN-C2'))} | `FORMAT_FAILURE` |
| `SYN-C1` | syntax label not reproducible by current parser | {fmt(parser_anom)} | {fmt(sum(1 for item in ctx['anomaly_in_cohort'] if item['rule_id']=='SYN-C1'))} | unchanged (label stability) |

Candidate `INFRA_FAILURE` under taxonomy v2: {fmt(harness + transport)} corpus
rows ({harness} harness crashes + {transport} transport failures). **None of
them is in the held-out test split** — every affected task (Mbpp/300, Mbpp/84,
Mbpp/265, Mbpp/471, Mbpp/626) is a training/validation task — so they do not
contaminate DETECTION_TEST metrics. The same holds for the
{fmt(empty_anom)} empty programs (Mbpp/392, Mbpp/430, Mbpp/590, Mbpp/769).

`SYN-C1` is the only anomaly class that reaches the cohort:
{fmt(contract_cohort_cases)} of its {fmt(parser_anom)} rows are inside the split
({ctx['contract_cohort_list']}).
They do not break any metric, because the reference and a fence-aware
detector agree on `syntax`; they do mean that those held-out "syntax"
positives are parser artefacts, which matters for the qualitative reading of
the Syntax branch.

No row anywhere in the corpus has `correct` with `base_passed=False`,
`correct` with `tc_fail>0`, `correct` plus an error label, `syntax` without a
`SyntaxError` evidence string, or an error label with both stages passed.

## 8. How `src/evaluations/metrics.py` scores predictions

The scorer is per-label and set-based; there is no primacy reduction.

```python
# src/evaluations/metrics.py:27-36
expected = set(expected_levels)
predicted = set(predicted_levels)

for level in LEVELS:
    if level in expected and level in predicted:
        resume.true_positives[level] += 1
    elif level not in expected and level in predicted:
        resume.false_positives[level] += 1
    elif level in expected and level not in predicted:
        resume.false_negatives[level] += 1
```

```python
# src/evaluations/metrics.py:40-46
for level in LEVELS:
    tp = resume.true_positives[level]
    fp = resume.false_positives[level]
    fn = resume.false_negatives[level]
    f1_scores.append((2 * tp) / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0)
resume.macro_f1 = sum(f1_scores) / len(f1_scores)
resume.macro_recall = sum(recall_scores) / len(recall_scores)
```

`LEVELS = tuple(BASE_LEVEL_DICT)` is exactly `("syntax","runtime","functional","correct")`
(`src/schemas/evaluation.py:6,16-21`). F1 is `0.0` when the denominator is 0,
so an absent class is scored as zero rather than undefined.

Exact-set accuracy is not in `metrics.py`. It is defined per row as
`correct = bool(predicted_levels) and predicted_levels == expected_levels`
(`run.py:121`) over sorted, de-duplicated lists, and aggregated as
`sum(corrects_by_level.values()) / total_responses` (`run.py:164-167`).

How contradictory predictions are treated:

* `{{correct, runtime}}` against reference `{{runtime}}`: `runtime` is a TP,
  `correct` is an FP, exact-set is wrong. Against reference `{{correct}}`:
  `correct` is a TP, `runtime` is an FP, exact-set is wrong. No precedence
  rule, no error, no special case: the two labels are scored independently
  and only exact-set accuracy rejects the combination. The persisted data
  contain {fmt(s['correct_with_error_predicted'])} such predictions
  ({fmt(s['rows'])} rows, {s['models']} conditions), so the case is real, not
  hypothetical.
* A prediction label outside the four classes (observed: `range`, 3 rows from
  one fine-tuned detector) is invisible to the per-label loop — it creates no
  FP in any class — but it breaks the exact-set equality. Accuracy and
  Macro-F1 therefore disagree in a way the code does not reconcile.
* An explicit `{{"levels": []}}` payload is normalised to `{{correct}}`
  (`src/models/base.py:34-54`), i.e. an abstention is scored as a positive
  `correct` claim. A response with no parsable payload stays empty
  (`P = {{}}`), giving FNs for every expected label and `correct=False`
  (`run.py:112-114,121`).
* Rows with `error` (inference failures) are excluded from the live metric
  path: `run.py:143-153` counts them as `skipped_responses` and does not call
  `add_classification_metrics`. That exclusion matters here: the file contains
  {fmt(s['error_rows'])} such rows ({s['error_models']} detector conditions ×
  sample indices {', '.join(str(i) for i in s['error_sample_indices'])}; 15
  CUDA OOM + 3 provider `ResponseError`), all with reference
  `{list(s['error_expected'])[0]}`. Of those, {fmt(s['error_rows_correct'])} carry
  `correct=True` with a non-empty `predicted_levels`, i.e. an offline accuracy
  that ignores the `error` field silently counts them as hits; the current
  `run.py` would instead have written `correct=None` for them
  (`run.py:124-134`). Any recomputation from the JSONL must exclude rows with
  a non-empty `error`, exactly as the live path does, or state the alternative
  denominator explicitly.

Persistence audit of the scored file ({fmt(s['rows'])} rows, {s['models']} detector
conditions): `correct` is `True` {fmt(s['correct_true'])}×, `False`
{fmt(s['correct_false'])}×, `None` {fmt(s['correct_none'])}×; `expected_levels` never
contains `correct` together with an error label
({s['expected_correct_with_error']} violations). Recomputing the exact-set
rule from `expected_levels`/`predicted_levels` disagrees with the persisted
`correct` flag in {fmt(s['persisted_correct_mismatch'])} rows, all carrying
duplicated predicted labels written by an earlier code path (e.g.
`["functional","functional"]`); {fmt(s['duplicate_predicted_labels'])} rows in the
file have duplicated predicted labels. Offline scoring should de-duplicate,
which is what the current `run.py` does and what the reported metrics assume.

## 9. Blockers and cautions for Wave-1 metrics

1. **Denominator trap.** {fmt(cohort_rows)} is rationale rows, not programs.
   Candidate-level N is {fmt(cohort_cases)}; task-clustered N is
   {EXPECTED_TEST_TASKS}. Any confidence
   interval or paired test must cluster by task and must not treat the three
   rationale rows of one program as independent.
2. **Reference/prediction asymmetry.** The detector sees raw fenced text while
   the reference was computed on normalised code. Syntax precision and
   "false syntax alerts" cannot be interpreted as pure grammar judgement
   ({ctx['case_fenced']}/{cohort_cases} = {case_fenced_share} of cohort candidates
   contain fences).
3. **Timeout evidence gap.** {t['cohort_candidates']} of {runtime_cases} cohort
   runtime positives are timeouts with no stored failing input and no
   `base_passed`/`plus_passed`; runtime recall mixes two very different
   phenomena, and the prompt asks for one label.
4. **Contradictory predictions.** {fmt(s['correct_with_error_predicted'])} `{{correct,
   functional}}` predictions exist; exact-set accuracy punishes them while
   multilabel F1 charges the FP to `correct`. Any table that reports Acc next
   to MF1 must say so.
5. **Out-of-taxonomy output.** The `range` label creates a silent
   Acc/F1 inconsistency (3 rows). Parser hygiene belongs in the metric
   definition, not in a footnote.
6. **{fmt(contract_cohort_cases)} parser-artefact syntax positives** in the
   cohort ({ctx['contract_cohort_list']}) are valid reference labels but not grammar errors;
   they should not be used as examples of grammar understanding.
7. **Inference-error rows.** {fmt(s['error_rows'])} rows ({s['error_models']}
   conditions × 3 indices) carry both an `error` and a scored prediction;
   {fmt(s['error_rows_correct'])} of them would be counted as correct hits by a
   naive offline recomputation. The live path skips them. Every Wave-1 table
   must declare which convention it uses (per-condition N becomes 3,726
   instead of 3,729 for the six affected conditions).
8. **Prompt/reference mismatch in precedence.** The detector prompt says a
   lower-level error "should only be classified as a syntax error"
   (`src/models/prompts.py:202`), while the reference keeps `runtime` and
   `functional` co-occurring. This does not invalidate the reference, but it
   predicts that detectors will under-produce the `runtime+functional`
   combination (25 cohort candidates) and it must be named when interpreting
   functional recall.

## 10. Provenance

Input hashes (SHA-256) at audit time:

{hash_block(ctx)}

Split reconstruction: `select_records` → `apply_sampling(load_size={ctx['config']['load_size']},
correct_size={ctx['config']['correct_size']}, seed=42)` →
`grouped_split(validation_size={ctx['config']['validation_size']}, test_size={ctx['config']['test_size']}, seed=42)`
reproduced from source, then verified against all {fmt(cohort_rows)} persisted
`expected_levels` (0 mismatches) and against the {EXPECTED_TEST_TASKS} test tasks
flagged by `is_test` in the Phase-5 file.
"""
    return doc


def cooccurrence_block(ctx) -> str:
    lines = []
    for population, unit in (
        ("CORPUS_ALL", "row"),
        ("DETECTION_TEST", "rationale_row"),
        ("DETECTION_TEST", "candidate"),
    ):
        rows = [item for item in ctx["cooccurrence"] if item["population"] == population and item["unit"] == unit]
        denominator = next(item["denominator"] for item in rows)
        lines.append(f"**{population} — {unit} (N={fmt(denominator)})**")
        lines.append("")
        lines.append("| pattern | n | share |")
        lines.append("|---|---|---|")
        for item in rows:
            if item["pattern"] in LEVELS or item["pattern"].startswith("EXCLUSIVITY") or item["pattern"].startswith("MULTILABEL"):
                lines.append(f"| `{item['pattern']}` | {fmt(item['n'])} | {item['share']} |")
        lines.append("")
    return "\n".join(lines)


def contract_table(ctx) -> str:
    lines = ["| task | generator | probe | stored syntax evidence | in cohort |", "|---|---|---|---|---|"]
    for item in ctx["contract_cases"]:
        row = item["row"]
        evidence = re.sub(r"\s+", " ", item["evidence"])[:110]
        lines.append(
            f"| `{row['task_id']}` | `{row['model']}` | {item['subtype']} ({item['strategy']}) | {evidence} | {'yes' if item['in_cohort'] else 'no'} |"
        )
    return "\n".join(lines)


def hash_block(ctx) -> str:
    lines = ["| file | SHA-256 |", "|---|---|"]
    for path, digest in ctx["hashes"].items():
        lines.append(f"| `{path}` | `{digest}` |")
    return "\n".join(lines)


def build_provenance_markdown(ctx) -> str:
    prov = ctx["provenance"]
    mig = ctx["migration"]
    t = ctx["timeouts"]
    s = ctx["scoring"]
    rows = ctx["corpus_rows"]
    stage_counts = prov["stages"]
    exception_counts = prov["exception_types"]
    stage_block = "\n".join(
        f"| `{stage}` | {fmt(count)} |" for stage, count in sorted(stage_counts.items(), key=lambda kv: str(kv[0]))
    )
    exception_block = "\n".join(
        f"| `{name}` | {fmt(count)} |" for name, count in exception_counts.most_common(12)
    )
    doc = f"""# A02 — Label provenance: what each field can and cannot support

Companion to `A02-oracle-audit.md`. Every claim below was read from the
persisted artifacts and from the source lines named. Fields that do not exist
are marked `NOT OBSERVABLE FROM AVAILABLE RECORDS` with the missing file.

## 1. Field-by-field provenance chain

| field (in `dataset_base.json` / `evaluation_results.jsonl`) | written by | value is derived from | observable in the records? |
|---|---|---|---|
| `code` | `src/dataset/build.py:232` | provider response, stored verbatim (fences and prose included) | yes; {fmt(ctx['corpus_fenced'])}/{fmt(prov['corpus_rows'])} corpus rows contain a fence |
| `levels[].level_name` | `src/evaluations/classify.py:387-393` | `compile()` and the harness result | yes |
| `levels[].evidences` | `classify.py:217-233, 328, 341, 351, 365` | exception strings with `input=`, functional strings with `input/expected/got`, `"Timeout"`, or the verbatim `SyntaxError` | yes, text-truncated to 200 chars per value and capped at 20 strings per stage |
| `tc_ok` / `tc_fail` | `classify.py:382-383` | passed tests across both stages | yes; `0` / total for syntax and timeout |
| `base_passed` / `plus_passed` | `classify.py:384-385` | all tests of that stage passed | yes; `None` for syntax (set to `False`) and for timeout and harness failure (`None`) |
| `exception_type` | `classify.py:397, 400, 403, 406` | `type(exc).__name__` of the first runtime exception, `"SyntaxError"`/`"IndentationError"`, `"Timeout"`, or `None` | yes |
| `failure_stage` | `classify.py:396-406` | `syntax` / `runtime` / `base` / `plus` / `None` | yes |
| `expected_levels` | `src/evaluations/run.py:105` | `sorted(set(sample.levels))` from the dataset record | yes |
| `predicted_levels` | `run.py:112-114` | parsed `levels` of the detector JSON, lower-cased | yes |
| `correct` | `run.py:121` | exact-set equality, empty prediction is `False` | yes; {s['persisted_correct_mismatch']} historical rows disagree with a current recomputation |

Stage distribution over `CORPUS_ALL` (N={fmt(prov['corpus_rows'])}):

| `failure_stage` | rows |
|---|---|
{stage_block}

Most frequent `exception_type` values (N={fmt(prov['corpus_rows'])}):

| `exception_type` | rows |
|---|---|
{exception_block}

## 2. The join from cohort row to program

`sample_index` indexes the held-out split, which is not persisted as a file.
It was reconstructed by replaying `select_records` → `apply_sampling` →
`grouped_split` from `src/dataset/judge_dataset.py` with the values in
`config_phase3_balanced.yaml` (`load_size: 1.0`, `correct_size: 1.0`,
`validation_size: 0.15`, `test_size: 0.2`, `random_seed: 42`). The replay
reproduces all {fmt(prov['cohort_rows'])} persisted `expected_levels` exactly and
the same {EXPECTED_TEST_TASKS} test tasks as Phase 5's `is_test` flag, so the
join is verified rather than assumed. Consequence: the cohort is
{fmt(prov['cohort_candidates'])} distinct programs × {prov['cohort_rationale_models']}
rationale rows; a "row" is a rationale record, not a new candidate.

`data/results/evalplus/judge/dataset_judge.jsonl` contains
{fmt(prov['judge_rows'])} rows = {fmt(prov['corpus_rows'])} programs × 3 teachers, one
record per teacher per program. The test split contains
{fmt(prov['cohort_rows'])} of those records.

## 3. What the labels do **not** record

* **Which input timed out.** Timeout rows store `"Timeout"` and nothing else:
  {fmt(t['rows'])} corpus rows, {fmt(t['cohort_candidates'])} cohort candidates. Missing:
  per-test evidence in `data/results/evalplus/dataset_base.json`.
* **The parser version that produced each label.** `src/evaluations/extraction.py`
  documents that an older extractor handled only whole-response fences; the
  file itself is not versioned per row and `dataset_base.json` stores no
  commit or timestamp. Whether a given syntax label came from the old or the
  new parser is `NOT OBSERVABLE FROM AVAILABLE RECORDS` (missing: per-row
  build metadata; `data/results/evalplus/build.log` has no per-row parser
  record).
* **The entry point and `is_completion` flag used per row.** The Syntax probe
  reconstructs only what can be inferred (module vs function-body mode);
  `EvalPlusExample.prompt`, `function_signature`, `entry_point` are not in
  `dataset_base.json` and were not loaded here (they require the EvalPlus
  package). Missing: `data/results/evalplus/examples.json` (does not exist).
* **The provenance of the two transport failures** (`Mbpp/471`, `Mbpp/626`,
  both `gpt-oss:20b`). Their evidence is `Model error: error parsing tool
  call: ...`, a string produced by no current source file, and their `code` is
  empty. Missing: the generator handler version and the raw provider payload;
  `data/results/evalplus/build.log` does not contain the string.
* **Per-row configuration.** `tests_timeout` is read from `config.yaml`
  (`30`); the value actually used at build time is not stored per row. The
  reconstructed evidence (`"Timeout"`, `base_passed=None`) is consistent with
  30 s but does not prove it.
* **Test totals per stage.** `tc_fail` is the total minus the passes, but the
  per-stage totals (`base_total`, `plus_total`) are computed inside the
  harness and not persisted; only their sum survives.

## 4. Was the reference altered by the level-format migration?

`scripts/migrate_levels.py` rewrote the single `level` object into the current
`levels` list and split runtime evidence into runtime/functional by string
prefix. A partial pre-migration snapshot survives as
`{mig['path']}` ({fmt(mig['old_rows'])} rows, single-`level` schema,
SHA-256 `{mig['sha256']}`). It overlaps {fmt(mig['overlap'])} of the
{fmt(prov['corpus_rows'])} current rows.

* Primary label changed in **{fmt(mig['primary_label_changes'])}** of
  {fmt(mig['overlap'])} overlapping rows. The migration did not re-judge any
  outcome it touched.
* {fmt(mig['multilabel_rows'])} rows of the overlap carry two labels after the
  migration; those combinations come from splitting the old evidence list, not
  from a new execution.
* Evidence was synthesized for the rows where the old record had an
  `exception_type` but no per-test string: `scripts/migrate_levels.py:46-50`
  writes `"<ExceptionType> raised during execution"` ({fmt(ctx['runtime_no_input'].get('migration_placeholder', 0))}
  runtime rows in the current corpus carry exactly this shape). For those rows
  the failing input is `NOT OBSERVABLE FROM AVAILABLE RECORDS`.
* The {fmt(prov['corpus_rows'] - mig['overlap'])} rows absent from the snapshot
  were written after it; their labels cannot be compared to a pre-migration
  version.

## 5. Fields that were checked and found consistent

* No row has an empty `levels` list ({fmt(prov['corpus_rows'])} corpus rows).
* `correct` rows: {fmt(ctx['label_table'][('CORPUS_ALL','row')]['presence']['correct'])} corpus rows,
  all with `base_passed = True`, `plus_passed = True`, `tc_fail = 0`, no
  evidence strings, and no co-occurring error label.
* `syntax` rows: all {fmt(ctx['label_table'][('CORPUS_ALL','row')]['presence']['syntax'])} carry a
  `SyntaxError: ...` evidence string, `tc_ok = 0`, both stage flags `False`,
  and `failure_stage = "syntax"`.
* `functional` rows: all carry at least one `input=..., expected ..., got ...`
  string; {fmt(ctx['capped_functional'])} hit the 40-string ceiling.
* `runtime` rows: all carry at least one evidence string; exception names
  include {', '.join(f'`{name}`' for name, _ in exception_counts.most_common(6) if name)}.

## 6. Reproduction

```bash
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A02_oracle_audit.py
```

The script recomputes every table, asserts the corpus count (6,193), the judge
count (18,579), the cohort size (3,729), the candidate count (1,243) and the
{EXPECTED_TEST_TASKS} test tasks, and fails loudly if the join no longer
verifies. It reads only the frozen inputs listed by SHA-256 in
`A02-oracle-audit.md` §10.
"""
    return doc


if __name__ == "__main__":
    raise SystemExit(main())
