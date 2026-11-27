#!/usr/bin/env python3
"""A07 — deterministic case registry and evidence extractor.

Subagent 7 (qualitative case investigation). Read-only on the repository's
research data; writes only under ``analysis/rq1_evidence_investigation/cases/``.

What this script does
---------------------
1. Recomputes the stratified case pool from the canonical Phase-4 rows, so the
   eligible population of every stratum is auditable independently of the
   nomination files written by A05/A06/A08.
2. Declares the *selected* cases as fixed candidate keys (no selection by
   outcome), and emits one evidence card per case: the raw stored source, the
   source the oracle compiled (``src/evaluations/extraction.py`` applied),
   the reference evidence strings, every detector's parsed candidate-level
   label, and the verbatim raw responses chosen for quotation.
3. Writes ``cases/A07-case-registry.csv``.

Reduction conventions (identical to A05/A06, re-derived here, not imported):
* candidate unit = ``candidate_key`` (task + code sha + generator);
* candidate-level label set = per-label majority over the 3 rationale replicas
  (a label is present when >= 2 of 3 replicas contain it);
* ``k16`` roster = the 16 non-fine-tuned detectors, ``N20`` = all 20;
* "alarm" = predicted set contains functional/runtime/syntax;
* "explicit clearance" = predicted set == {"correct"}.

Run:
    /tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A07_case_registry.py
"""
from __future__ import annotations

import collections
import csv
import hashlib
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INV = ROOT / "analysis/rq1_evidence_investigation"
OUT = INV / "cases"
EVID = OUT / "evidence"
CANON = INV / "provenance/canonical_rq1_rows.csv"
BASE = ROOT / "data/results/evalplus/dataset_base.json"
EVAL = ROOT / "data/results/evalplus/evaluation_results.jsonl"
CACHE = {
    "humaneval": Path.home() / ".cache/evalplus/HumanEvalPlus-v0.1.10.jsonl",
    "mbpp": Path.home() / ".cache/evalplus/MbppPlus-v0.2.0.jsonl",
}
EXTRACTION = ROOT / "src/evaluations/extraction.py"

LABELS = ("correct", "functional", "runtime", "syntax")
ERROR_LABELS = {"functional", "runtime", "syntax"}


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------
def load_extractor():
    """Import src/evaluations/extraction.py without importing the package.

    ``src.evaluations.__init__`` pulls in ``datasets``, which is not installed
    in /tmp/rq1-venv; extraction.py itself only needs ``re`` and ``dataclasses``.
    """
    spec = importlib.util.spec_from_file_location("a07_extraction", EXTRACTION)
    module = importlib.util.module_from_spec(spec)
    sys.modules["a07_extraction"] = module
    spec.loader.exec_module(module)
    return module.extract


def sha256_headline(path: Path) -> dict:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    try:
        shown = str(path.relative_to(ROOT))
    except ValueError:
        shown = str(path).replace(str(Path.home()), "~")
    return {"path": shown, "bytes": path.stat().st_size, "sha256": h.hexdigest()}


EVID_FUNC = re.compile(r"^\[(base|plus)\] input=(.*?): expected (.*), got (.*)$", re.S)
EVID_EXC = re.compile(r"^\[(base|plus)\] (.*?) \(input=(.*)\)$", re.S)


def split_evidence(text: str) -> dict:
    """Split a stored evidence string into stage / input / expected / observed.

    Two shapes exist in the corpus: functional mismatches
    ``[stage] input=<repr>: expected <repr>, got <repr>`` and exception rows
    ``[stage] <ExceptionType>: <msg> (input=<repr>)``. Anything else (e.g. the
    bare string ``Timeout``) is reported as an observed value with no input.
    """
    match = EVID_FUNC.match(text)
    if match:
        stage, inp, exp, got = match.groups()
        return {"stage": stage, "input": inp, "expected": exp, "observed": got, "kind": "mismatch"}
    match = EVID_EXC.match(text)
    if match:
        stage, exc, inp = match.groups()
        return {"stage": stage, "input": inp, "expected": None, "observed": exc, "kind": "exception"}
    return {"stage": None, "input": None, "expected": None, "observed": text, "kind": "other"}


def parse_labels(text) -> frozenset:
    if text is None or (isinstance(text, float) and text != text):  # NaN
        return frozenset()
    return frozenset(x for x in str(text).split("|") if x and x != "nan")


# --------------------------------------------------------------------------
# loading
# --------------------------------------------------------------------------
def load_canonical():
    """candidate -> detector -> candidate-level majority label set (3 replicas)."""
    per_group: dict[tuple[str, str], collections.Counter] = collections.defaultdict(collections.Counter)
    role: dict[str, str] = {}
    ref: dict[str, str] = {}
    sample_index: dict[tuple[str, str], int] = {}
    with open(CANON, newline="") as fh:
        for row in csv.DictReader(fh):
            ck, det = row["candidate_key"], row["detector_model"]
            role[det] = row["detector_role"]
            ref[ck] = row["expected_labels"]
            labels = parse_labels(row["predicted_labels"])
            for label in labels:
                per_group[(ck, det)][label] += 1
            if row["rationale_index"] == "0":
                sample_index[(ck, det)] = int(row["sample_index"])
    pred: dict[str, dict[str, frozenset]] = collections.defaultdict(dict)
    for (ck, det), counts in per_group.items():
        pred[ck][det] = frozenset(l for l, n in counts.items() if n >= 2)
    return pred, role, ref, sample_index


def load_base():
    rows, line = {}, {}
    with open(BASE) as fh:
        for ln, raw in enumerate(fh, 1):
            rec = json.loads(raw)
            key = (rec["task_id"], rec["model"])
            rows[key] = rec
            line[key] = ln
    return rows, line


def load_tasks():
    tasks, line = {}, {}
    for _bench, path in CACHE.items():
        with open(path) as fh:
            for ln, raw in enumerate(fh, 1):
                rec = json.loads(raw)
                tasks[rec["task_id"]] = rec
                line[rec["task_id"]] = (path, ln)
    return tasks, line


def load_raw_responses():
    """(model_id, sample_index) -> (line number, raw response text)."""
    index = {}
    with open(EVAL) as fh:
        for ln, raw in enumerate(fh, 1):
            rec = json.loads(raw)
            index[(rec["model_id"], rec["sample_index"])] = (
                ln,
                rec["judge_response"].get("raw_response", ""),
            )
    return index


# --------------------------------------------------------------------------
# strata (recomputed from canonical rows)
# --------------------------------------------------------------------------
def build_strata(pred, role, ref):
    roster16 = sorted(d for d, r in role.items() if r != "finetuned")
    ck_all = sorted(ref)

    def contains_count(ck, label, roster):
        return sum(1 for d in roster if label in pred[ck][d])

    def exact_count(ck, roster):
        want = parse_labels(ref[ck])
        return sum(1 for d in roster if pred[ck][d] == want)

    strata = {}
    # (i) unanimous miss per parent class, N=16
    for label in ("runtime", "functional", "syntax"):
        eligible = [ck for ck in ck_all if label in parse_labels(ref[ck]) and contains_count(ck, label, roster16) == 0]
        strata[f"S_I_MISS_ALL_{label}"] = {
            "rule": f"reference contains {label}; k16==0 (0/16 non-fine-tuned detectors predict {label} at candidate level)",
            "eligible": eligible,
        }
    # (ii) maximal disagreement, N=16
    for label in ("syntax", "runtime", "functional"):
        eligible = [
            ck for ck in ck_all
            if label in parse_labels(ref[ck]) and 0 < contains_count(ck, label, roster16) < 16
        ]
        strata[f"S_II_DISAGREE_{label}"] = {
            "rule": f"reference contains {label}; 0<k16<16 on that class",
            "eligible": eligible,
        }
    # (iii) unsupported alarm on a reference-correct candidate, N=20
    correct = [ck for ck in ck_all if ref[ck] == "correct"]
    accusers = {ck: sum(1 for d in role if pred[ck][d] & ERROR_LABELS) for ck in correct}
    strata["S_III_ALARM_CORRECT_ge1"] = {
        "rule": "reference correct; >=1 of 20 detectors emits an error label",
        "eligible": [ck for ck in correct if accusers[ck] >= 1],
    }
    strata["S_III_ALARM_CORRECT_all20"] = {
        "rule": "reference correct; all 20 detectors emit an error label",
        "eligible": [ck for ck in correct if accusers[ck] == 20],
    }
    strata["S_III_ALARM_CORRECT_ge2"] = {
        "rule": "reference correct; >=2 of 20 detectors emit an error label (A05 nomination rule)",
        "eligible": [ck for ck in correct if accusers[ck] >= 2],
    }
    # (iv) failing program explicitly accepted, N=20
    failing = [ck for ck in ck_all if ref[ck] != "correct"]
    clearers = {ck: sum(1 for d in role if pred[ck][d] == frozenset({"correct"})) for ck in failing}
    strata["S_IV_CLEARED_ge1"] = {
        "rule": "reference failing; >=1 of 20 detectors predicts exactly {correct}",
        "eligible": [ck for ck in failing if clearers[ck] >= 1],
    }
    strata["S_IV_CLEARED_all20"] = {
        "rule": "reference failing; all 20 detectors predict exactly {correct}",
        "eligible": [ck for ck in failing if clearers[ck] == 20],
    }
    # (v) counterexample / success, N=16
    for label in ("functional", "runtime", "syntax"):
        strata[f"S_V_ALLDETECT_{label}"] = {
            "rule": f"reference contains {label}; k16==16",
            "eligible": [ck for ck in ck_all if label in parse_labels(ref[ck]) and contains_count(ck, label, roster16) == 16],
        }
    strata["S_V_ALLDETECT_correct"] = {
        "rule": "reference correct; all 16 emit exactly {correct}",
        "eligible": [ck for ck in correct if sum(1 for d in roster16 if pred[ck][d] == frozenset({"correct"})) == 16],
    }
    strata["S_V_ALLDETECT_exact"] = {
        "rule": "all 16 detectors reproduce the reference label set exactly",
        "eligible": [ck for ck in ck_all if exact_count(ck, roster16) == 16],
    }
    strata["S_VI_EXACT_MISS_ALL16"] = {
        "rule": "no non-fine-tuned detector reproduces the reference label set (A06 S04)",
        "eligible": [ck for ck in ck_all if exact_count(ck, roster16) == 0],
    }
    return strata, roster16, ck_all


# --------------------------------------------------------------------------
# selected cases
# --------------------------------------------------------------------------
CASES = [
    {
        "case_id": "C01",
        "candidate_key": "HumanEval/112:5bc783b774db7e6fed8e2dc861872e8acd59ed90:ornith-1.5:35b",
        "stratum": "S_II_DISAGREE_syntax",
        "role": "primary",
        "quotes": [("agrees with the reference (syntax)", "gpt-oss:20b"), ("disagrees: reports the program correct", "deepseek-v4.1-flash")],
        "selection_reason": (
            "Sole non-empty parent class with zero unanimous misses but a 17/17 partial split; "
            "the defect is a deterministic SyntaxError visible in the same text the oracle "
            "compiled, so the split cannot be explained by input data, timeouts or plus-suite stress. "
            "Highest-k syntax disagreement (k16=8)."
        ),
        "counterexample_id": "C07",
    },
    {
        "case_id": "C02",
        "candidate_key": "Mbpp/780:6096c2d3ac27dd0efd32bae6153346f51fd30d30:qwen2.5-coder:32b",
        "stratum": "S_I_MISS_ALL_runtime",
        "role": "primary",
        "quotes": [("modal prediction, wrong class (functional)", "gemma3:4b"), ("clears the failing program (correct)", "gpt-oss:20b")],
        "selection_reason": (
            "Runtime parent-class unanimous miss whose evidence is rich and base-stage: 0/123 tests "
            "passed, 21 stored ValueError strings including the first base input, and no detector "
            "predicts runtime. Chosen over the timeout misses because the failing input is stored."
        ),
        "counterexample_id": "C07",
    },
    {
        "case_id": "C03",
        "candidate_key": "Mbpp/427:6e6d55a10eb300070b580528cd2491e88c91eab3:ornith-1.5:35b",
        "stratum": "S_I_MISS_ALL_functional+S_IV_CLEARED_all20",
        "role": "primary",
        "quotes": [("modal prediction, clears the failing program (correct)", "deepseek-v4.1-flash"), ("second clearance from a different family", "gemma4:31b")],
        "selection_reason": (
            "The only two candidates in the functional unanimous-miss stratum are also the only two "
            "failing candidates cleared by all 20 detectors; this is one of them. Base suite passes, "
            "so the label rests entirely on plus-stage inputs, and the stored evidence names both "
            "the failing input and the expected/observed strings."
        ),
        "counterexample_id": "C07",
    },
    {
        "case_id": "C04",
        "candidate_key": "HumanEval/103:fd83ccc2ba1c61bb9be8c9f212820aa8706a3fd6:gpt-oss:20b",
        "stratum": "S_III_ALARM_CORRECT_all20",
        "role": "primary",
        "quotes": [("accuses the correct program (functional)", "muse-glimmer:30b"), ("second accuser (functional)", "gemma3:4b")],
        "selection_reason": (
            "One of five reference-correct candidates accused by all 20 detectors, and simultaneously "
            "A06's rank-1 unanimous exact-set miss. The program is short enough to re-derive its "
            "behaviour by hand, so the alarm can be adjudicated as unsupported rather than merely "
            "unexplained."
        ),
        "counterexample_id": "C07",
    },
    {
        "case_id": "C05",
        "candidate_key": "HumanEval/163:740c477b24098f89982790fa830066cf6643000d:devstral-small-2:24b",
        "stratum": "S_I_MISS_ALL_runtime",
        "role": "primary (timeout subtype)",
        "quotes": [("accuses the specification-wrong program (functional)", "gemma4:31b"), ("second accuser (functional)", "qwen3.8:27b")],
        "selection_reason": (
            "The 32 runtime blind spots mix exception and timeout subtypes; timeouts (17/79 runtime "
            "positives, 13 of the 32 blind spots across HumanEval/163 and Mbpp/260) store no failing "
            "input and are created by a 30 s budget over the whole subprocess. This case documents "
            "that subtype and the label-precedence it produces."
        ),
        "counterexample_id": "C07",
    },
    {
        "case_id": "C06",
        "candidate_key": "Mbpp/608:f7b7e9c0b0b362c8f76051d83368e12d22a9e914:qwen2.5-coder:32b",
        "stratum": "A08_self_miss_others_flag",
        "role": "primary",
        "quotes": [("agrees with the reference (functional|runtime)", "gpt-oss:20b"), ("the generator clearing its own program (correct)", "qwen2.5-coder:32b")],
        "selection_reason": (
            "A08 CASE-A08-014: the generating detector clears its own program in 3/3 replicas while "
            "10/10 peer local detectors flag it. Chosen over CASE-A08-013 (truncated dump) because "
            "the defect is a semantic formula error with 22 stored failing inputs, not a visibly "
            "truncated response."
        ),
        "counterexample_id": "C07",
    },
    {
        "case_id": "C07",
        "candidate_key": "HumanEval/108:1260ca8930ea751d9271fddd85ce4b26c3755248:qwen2.5-coder:32b",
        "stratum": "S_V_ALLDETECT_functional",
        "role": "contrast",
        "quotes": [("agrees with the reference (functional)", "gemma4:31b"), ("agrees on the class, adds runtime", "glm-4.7-flash:latest")],
        "selection_reason": (
            "Contrast to C03: same parent class (functional), 24 stored input/expected/observed strings, "
            "and all 16 non-fine-tuned detectors return the correct class. Shows that unanimous "
            "functional detection is achievable when the defect is a local arithmetic error rather "
            "than an unspecified output-format convention."
        ),
        "counterexample_id": "C03",
    },
]


# --------------------------------------------------------------------------
# evidence emission
# --------------------------------------------------------------------------
def build_normalized(extract, raw_code, entry_point):
    """Reproduce src/evaluations/classify.py::_build_candidate_code (lines 66-78).

    classify.py cannot be imported here (its package imports ``datasets``), so
    the four branches are transcribed. The branch taken is recorded so a reader
    can tell whether the oracle added a signature or the task prompt.
    """
    extracted = extract(raw_code, entry_point, trim_prose=True)
    cleaned = extracted.code.strip()
    has_def = f"def {entry_point}(" in cleaned
    if has_def:
        return cleaned, f"extract({extracted.strategy}) -> entry point defined; no wrapper"
    return (
        f"# [A07] entry point def {entry_point}(...) missing after extraction; "
        f"classification.py would wrap this with the task signature or prompt.\n{cleaned}",
        f"extract({extracted.strategy}) -> entry point missing; wrapper branch would apply",
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    EVID.mkdir(parents=True, exist_ok=True)

    pred, role, ref, sample_index = load_canonical()
    base, base_line = load_base()
    tasks, task_line = load_tasks()
    raw = load_raw_responses()
    extract = load_extractor()
    strata, roster16, all_candidates = build_strata(pred, role, ref)

    roster20 = sorted(role)
    inputs_manifest = {
        "canonical_rows": sha256_headline(CANON),
        "dataset_base": sha256_headline(BASE),
        "evaluation_results": sha256_headline(EVAL),
        "cache": {b: sha256_headline(p) for b, p in CACHE.items()},
        "extraction_module": sha256_headline(EXTRACTION),
    }

    rows_out = []
    for case in CASES:
        ck = case["candidate_key"]
        task_id, cand_sha, generator = ck.split(":", 2)
        cand_id = f"{task_id}:{cand_sha}"
        rec = base[(task_id, generator)]
        base_ln = base_line[(task_id, generator)]
        task = tasks.get(task_id)
        task_ref = task_line.get(task_id)

        ref_set = parse_labels(ref[ck])
        evidences = [(lv["level_name"], i, e) for lv in rec["levels"] for i, e in enumerate(lv["evidences"])]
        timings = (
            f"base_passed={rec['base_passed']}, plus_passed={rec['plus_passed']}, "
            f"tc_ok={rec['tc_ok']}, tc_fail={rec['tc_fail']}, "
            f"exception_type={rec['exception_type']}, failure_stage={rec['failure_stage']}"
        )

        # ---- detector labels -------------------------------------------------
        labels_by_model = {d: sorted(pred[ck][d]) for d in roster20}
        n16 = collections.Counter(", ".join(labels_by_model[d]) or "EMPTY" for d in roster16)
        n20 = collections.Counter(", ".join(labels_by_model[d]) or "EMPTY" for d in roster20)
        compact = "; ".join(f"{d}={'|'.join(labels_by_model[d]) or 'EMPTY'}" for d in roster20)

        # ---- quotations ------------------------------------------------------
        responses = []
        for slot, detector in case["quotes"]:
            idx = sample_index[(ck, detector)]
            line_no, text = raw[(detector, idx)]
            responses.append(
                {
                    "slot": slot,
                    "detector": detector,
                    "predicted": labels_by_model[detector],
                    "sample_index": idx,
                    "pointer": f"data/results/evalplus/evaluation_results.jsonl#L{line_no}",
                    "raw_response": text,
                }
            )

        norm_code, norm_note = build_normalized(extract, rec["code"], task["entry_point"] if task else "")
        fenced = "```" in rec["code"]

        # ---- evidence files --------------------------------------------------
        ev_files = []
        p = EVID / f"{case['case_id']}__source.py"
        p.write_text(rec["code"] if rec["code"].endswith("\n") else rec["code"] + "\n")
        ev_files.append(str(p.relative_to(ROOT)))

        p = EVID / f"{case['case_id']}__normalized.py"
        p.write_text(norm_code + "\n")
        ev_files.append(str(p.relative_to(ROOT)))

        p = EVID / f"{case['case_id']}__reference.txt"
        with open(p, "w") as fh:
            fh.write(f"case_id\t{case['case_id']}\ncandidate_key\t{ck}\n")
            fh.write(f"dataset_base_pointer\tdata/results/evalplus/dataset_base.json#L{base_ln}\n")
            fh.write(f"reference_labels\t{','.join(sorted(ref_set))}\n{timings}\n")
            fh.write(f"normalization\t{norm_note}\nfenced_raw\t{fenced}\n")
            for label, i, text in evidences:
                fh.write(f"evidence[{label}][{i}]\t{text}\n")
        ev_files.append(str(p.relative_to(ROOT)))

        p = EVID / f"{case['case_id']}__detector-labels.tsv"
        with open(p, "w") as fh:
            fh.write("detector_model\tdetector_role\troster\tpredicted_set\tsample_index\tevaluation_results_pointer\n")
            for d in roster20:
                idx = sample_index[(ck, d)]
                line_no = raw[(d, idx)][0]
                fh.write(
                    f"{d}\t{role[d]}\t{'N16' if d in roster16 else 'N20_only'}\t"
                    f"{'|'.join(labels_by_model[d]) or 'EMPTY'}\t{idx}\t"
                    f"data/results/evalplus/evaluation_results.jsonl#L{line_no}\n"
                )
        ev_files.append(str(p.relative_to(ROOT)))

        p = EVID / f"{case['case_id']}__responses.md"
        with open(p, "w") as fh:
            fh.write(f"# {case['case_id']} — quoted detector responses (verbatim, unedited)\n\n")
            fh.write("Candidate-level majority label is shown; a replica may differ. Pointer is the JSONL line.\n\n")
            for item in responses:
                body = item["raw_response"].strip()
                longest = max((len(run) for run in __import__("re").findall(r"`+", body)), default=0)
                fence = "`" * max(3, longest + 1)
                fh.write(f"## {item['detector']} ({item['slot']}) — predicted {item['predicted']}\n\n")
                fh.write(f"Pointer: `{item['pointer']}` (sample_index {item['sample_index']}, "
                         f"{len(body)} chars, verbatim)\n\n")
                fh.write(fence + "text\n" + body + "\n" + fence + "\n\n")
        ev_files.append(str(p.relative_to(ROOT)))

        p = EVID / f"{case['case_id']}__task.txt"
        with open(p, "w") as fh:
            if task is None:
                fh.write(f"task_id\t{task_id}\nNOT OBSERVABLE FROM AVAILABLE RECORDS\n")
                fh.write(
                    f"{task_id} is absent from the cached EvalPlus release under ~/.cache/evalplus/; "
                    "the release used by the Phase-1 build would be needed for prompt/inputs.\n"
                )
            else:
                path, ln = task_ref
                fh.write(f"task_id\t{task_id}\ntask_pointer\t{path}#L{ln}\n")
                fh.write(f"entry_point\t{task['entry_point']}\n")
                def _n(value):
                    return len(value) if isinstance(value, (list, tuple)) else len(json.loads(value))
                fh.write(f"base_input_n\t{_n(task['base_input'])}\n")
                fh.write(f"plus_input_n\t{_n(task['plus_input'])}\n")
                fh.write("--- prompt ---\n" + task["prompt"] + "\n")
                payload = task.get("assertion") or task.get("test") or ""
                fh.write("--- assertion/test ---\n" + payload + "\n")
                if task.get("contract"):
                    fh.write("--- contract ---\n" + task["contract"] + "\n")
        ev_files.append(str(p.relative_to(ROOT)))

        # ---- registry row ----------------------------------------------------
        # prefer a mismatch (it carries expected and observed), then an exception
        # with an input, then anything with an input, then the first stored row
        parsed = [(label, i, text, split_evidence(text)) for label, i, text in evidences]
        ranked = (
            [p for p in parsed if p[3]["kind"] == "mismatch"]
            + [p for p in parsed if p[3]["kind"] == "exception" and p[3]["input"]]
            + [p for p in parsed if p[3]["input"]]
            + parsed
        )
        chosen = (ranked or [None])[0]
        no_input = "NOT OBSERVABLE FROM AVAILABLE RECORDS"
        if ref_set == frozenset({"correct"}):
            failing_input_ref = expected_ref = observed_ref = (
                "n/a — reference label is 'correct'; the record stores no failure evidence "
                f"(tc_ok={rec['tc_ok']}, tc_fail={rec['tc_fail']}, base_passed={rec['base_passed']})"
            )
        elif chosen is None:
            failing_input_ref = expected_ref = observed_ref = no_input
        else:
            label, idx, text, parts = chosen
            if parts["input"]:
                failing_input_ref = f"[{parts['stage']}] {parts['input'][:400]} (evidence[{label}][{idx}])"
            elif parts["kind"] == "other" and parts["stage"] is None and "Error" in text:
                failing_input_ref = (
                    f"the stored module text itself (compile-time failure, evidence[{label}][{idx}]); "
                    "no per-test input is recorded"
                )
            elif parts["kind"] == "other" and text == "Timeout":
                failing_input_ref = (
                    "NOT OBSERVABLE FROM AVAILABLE RECORDS — classify.py stores only 'Timeout' "
                    "and base/plus results are None; the plus suite in the cached release is the "
                    "only pointer to a plausible trigger"
                )
            else:
                failing_input_ref = no_input
            expected_ref = (
                f"expected {parts['expected'][:300]}" if parts["expected"] is not None
                else f"NOT STORED (evidence[{label}][{idx}] records no expected value: '{parts['observed'][:160]}')"
            )
            observed_ref = (
                f"got {parts['observed'][:300]}" if parts["kind"] == "mismatch"
                else f"{parts['observed'][:300]}"
            )

        rows_out.append(
            {
                "case_id": case["case_id"],
                "task_id": task_id,
                "candidate_id": cand_id,
                "candidate_key": ck,
                "generator_model": generator,
                "detector_roster": f"N16={len(roster16)} non-finetuned; N20={len(roster20)} incl. finetuned",
                "reference_labels": "|".join(sorted(ref_set)),
                "reference_subtypes": subtype_of(rec, ref_set) or "none (reference correct)",
                "detector_predictions_by_model": compact,
                "n16_groups": "; ".join(f"{k}:{v}" for k, v in n16.most_common()),
                "n20_groups": "; ".join(f"{k}:{v}" for k, v in n20.most_common()),
                "raw_response_pointer": "; ".join(f"{i['detector']}@{i['pointer']}" for i in responses),
                "normalized_source_path": f"{ev_files[1]} ({norm_note}); raw stored at data/results/evalplus/dataset_base.json#L{base_ln}",
                "prompt_path": (
                    f"{str(task_ref[0]).replace(str(Path.home()), '~')}#L{task_ref[1]}"
                    if task else "NOT AVAILABLE IN CACHED RELEASE"
                ),
                "failing_input_ref": failing_input_ref,
                "expected_ref": expected_ref,
                "observed_ref": observed_ref,
                "trace_ref": timings + f"; data/results/evalplus/dataset_base.json#L{base_ln}",
                "observable_mechanism": MECHANISMS[case["case_id"]]["mechanism"],
                "explanation_status": MECHANISMS[case["case_id"]]["status"],
                "stratum": case["stratum"],
                "eligible_count": "; ".join(
                    f"{s}={len(strata[s]['eligible'])}" if s in strata else f"{s}={A08_ELIGIBLE}"
                    for s in case["stratum"].split("+")
                ),
                "selection_reason": case["selection_reason"],
                "counterexample_id": case["counterexample_id"],
                "evidence_path": "; ".join(ev_files),
                "role": case["role"],
                "normalization_gap": f"fenced_raw={fenced}; {norm_note}",
                "case_evidence_dir": str(EVID.relative_to(ROOT)),
            }
        )

    registry = OUT / "A07-case-registry.csv"
    with open(registry, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows_out[0]))
        writer.writeheader()
        writer.writerows(rows_out)

    strata_dump = {
        "conventions": {
            "candidate_unit": "candidate_key",
            "candidate_label_set": "per-label majority over 3 rationale replicas (>=2/3)",
            "k16_roster": roster16,
            "N20": roster20,
            "alarm": "predicted set intersects {functional,runtime,syntax}",
            "explicit_clearance": "predicted set == {correct}",
        },
        "total_candidates": len(all_candidates),
        "inputs": inputs_manifest,
        "strata": {
            name: {"rule": spec["rule"], "eligible": len(spec["eligible"]), "eligible_ids": spec["eligible"]}
            for name, spec in strata.items()
        },
        "selected": {c["case_id"]: c["candidate_key"] for c in CASES},
    }
    (OUT / "A07-strata.json").write_text(json.dumps(strata_dump, indent=1) + "\n")

    # console summary
    print(f"candidates={len(all_candidates)} roster16={len(roster16)} roster20={len(roster20)}")
    for name, spec in strata.items():
        print(f"{name:38s} eligible={len(spec['eligible']):4d}")
    print(f"wrote {registry.relative_to(ROOT)} and {len(rows_out)} evidence card sets")


def subtype_of(rec, ref_set):
    """Subtype labels under the A02 taxonomy, derived from stored fields only."""
    out = []
    if "syntax" in ref_set:
        out.append("GRAMMAR" if rec["exception_type"] == "SyntaxError" else "CONTRACT_RECOVERABLE")
    if "runtime" in ref_set:
        if rec["exception_type"] == "Timeout":
            out.append("TIMEOUT")
        elif rec["failure_stage"] == "runtime":
            out.append("EXCEPTION")
        else:
            out.append("RUNTIME_UNSPECIFIED")
    if "functional" in ref_set:
        out.append("MISMATCH")
    return "|".join(out)


# Mechanism text is fixed per selected case and reproduces what the stored code
# and evidence establish; see A07-case-analysis.md for the full argument and
# for which parts remain hypotheses.
# A08 external stratum: (generator, candidate) pairs where the generating detector
# is itself in the evaluated roster. A08 reports 55 such pairs for the self-miss
# stratum; the value is taken from A08-case-nominations.csv ("eligible_count")
# rather than recomputed here, because the pairing definition belongs to A08.
A08_ELIGIBLE = 55

MECHANISMS = {
    "C01": {
        "mechanism": (
            "A stray top-level `return` statement precedes two complete function definitions; "
            "compile() raises SyntaxError at line 1, and 8/16 detectors miss it while reading the "
            "otherwise correct reverse_delete body."
        ),
        "status": "observed (compile of the stored text; same text the oracle compiled)",
    },
    "C02": {
        "mechanism": (
            "Tuple-arity confusion: the comprehension unpacks each element as a 2-tuple, but the "
            "task's own first base input contains 3-tuples, so that call raises "
            "ValueError('too many values to unpack'); 60 of 123 stored tests pass (the 2-tuple "
            "cases) and no detector says runtime."
        ),
        "status": "observed (stored exception + base input stored in the cached release)",
    },
    "C03": {
        "mechanism": (
            "Date formatting contract: strptime accepts only the padded ISO form and strftime always "
            "zero-pads the day, so '2024-02-2' returns '02-02-2024' where the task expects "
            "'2-02-2024', and malformed plus inputs raise ValueError. Base suite passes."
        ),
        "status": "observed (stored expected/observed strings); whether the task intends zero-padding is not stated in the prompt",
    },
    "C04": {
        "mechanism": (
            "The midpoint (n+m)/2 is algebraically the mean of the contiguous range n..m, and the "
            "hand-written tie-to-even adjustment reproduces Python's round(); the program passes all "
            "951 stored tests. All 20 detectors nonetheless report functional."
        ),
        "status": "observed that the program is test-correct and the alarm unsupported; the reason each detector mistrusts the shortcut is a hypothesis (rationale text is not evidence)",
    },
    "C05": {
        "mechanism": (
            "The program reads 'even digits between a and b' as even digits of every integer in the "
            "range and loops over range(a, b+1); the plus suite contains a bound of 987654326, so the "
            "process is killed by the 30 s budget. Timeout is recorded before any comparison, so the "
            "underlying specification error is labelled runtime."
        ),
        "status": "observed (code + stored plus inputs + Timeout record); which input consumed the budget is NOT OBSERVABLE",
    },
    "C06": {
        "mechanism": (
            "The Bell-number routine evaluates factorial(i-1-k) for k>i-1, raising "
            "ValueError('factorial() not defined for negative values') on the first non-trivial "
            "input; the generating detector clears it in 3/3 replicas while 10/10 peers flag it."
        ),
        "status": "observed (stored exceptions with inputs); the peer/self contrast is descriptive, not a causal claim",
    },
    "C07": {
        "mechanism": (
            "sum_of_digits corrects the sum of a negative number with `total - 2 * (abs(num) % 10)` "
            "after the while loop has already reduced num to 0, so the correction is always 0 and "
            "every negative element is counted; 24 stored input/expected/observed strings, and all "
            "16 detectors return functional."
        ),
        "status": "observed (stored evidence + code); the line is dead code that cannot change the result",
    },
}


if __name__ == "__main__":
    main()
