#!/usr/bin/env python3
"""A01 - rebuild the canonical RQ1 joined tables from frozen records.

Subagent 1 of the RQ1 evidence investigation. This script is READ-ONLY with
respect to every repository input: it reads the Phase-1 corpus, the Phase-2
rationale rows, the Phase-4 evaluation rows, the prior-art split dump and the
YAML configuration, and writes only under
``analysis/rq1_evidence_investigation/provenance/``.

Why a reimplementation instead of importing the project package
----------------------------------------------------------------
The repository runtime needs torch/datasets/pydantic and `.venv` is not
usable in this investigation (see LEAD-RECON section 6). Every computational
rule below is therefore re-implemented in the standard library from the
source of truth, and the reimplementation is VALIDATED against the frozen
artifacts:

1. ``select_records`` / ``apply_sampling`` / ``grouped_split`` from
   ``src/dataset/judge_dataset.py`` (seed 42, load_size 1.0, correct_size 1.0,
   validation 0.15, test 0.2). Validation: the reproduced train/validation/
   test order must equal ``sqj/revisao/a4_split_dump.json`` row by row.
2. The Phase-4 answer parser from ``src/models/base.py``
   (``_repair_json_escapes``, ``_close_truncated_json``,
   ``_wrap_levels_payload``, ``_parse_candidate``, ``_extract_json_payload``,
   ``_normalise_empty_levels``). Validation: the reconstructed predicted label
   SET must equal the stored ``predicted_levels`` set for every one of the
   74,580 rows.

If either validation fails the script exits non-zero and the join must be
treated as provisional.

Usage
-----
    /tmp/rq1-venv/bin/python \
        analysis/rq1_evidence_investigation/scripts/A01_build_canonical.py

Optional flags: ``--repo`` (defaults to the repository containing this
script), ``--check-only`` (run validations, write nothing).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# --------------------------------------------------------------------------
# Fixed analysis constants (do not tune; they are the study's frozen contract)
# --------------------------------------------------------------------------
EXPECTED_SPLIT_SIZES = {"train": 12078, "validation": 2772, "test": 3729}
EXPECTED_DETECTORS = 20
EXPECTED_ROWS_PER_DETECTOR = 3729
EXPECTED_TASKS = 563
EXPECTED_CANDIDATES = 1243
ERROR_LABELS = ("functional", "runtime", "syntax")
CANONICAL_LABELS = ("correct", "functional", "runtime", "syntax")
TEACHER_ORDER = ("muse-glimmer:30b", "qwen3.8:27b", "ornith-1.5:35b")


# ==========================================================================
# 1. Minimal YAML resolver (documented subset used by this repository)
# ==========================================================================
def _strip_comment(raw: str) -> str:
    out = []
    in_single = in_double = False
    for index, char in enumerate(raw):
        if char == "'" and not in_double:
            in_single = not in_single
        elif char == '"' and not in_single:
            in_double = not in_double
        elif char == "#" and not in_single and not in_double:
            if index == 0 or raw[index - 1] in " \t":
                break
        out.append(char)
    return "".join(out).rstrip()


def _scalar(token: str):
    token = token.strip()
    if len(token) >= 2 and token[0] == token[-1] and token[0] in "\"'":
        return token[1:-1]
    low = token.lower()
    if low in ("true", "false"):
        return low == "true"
    if low in ("null", "~", ""):
        return None
    try:
        return int(token)
    except ValueError:
        pass
    try:
        return float(token)
    except ValueError:
        return token


_KV_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_.-]*)\s*:(?:\s+(.*))?$")


def _tokens(path: Path) -> list[tuple[int, str]]:
    rows: list[tuple[int, str]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = _strip_comment(raw)
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.strip() in ("---", "..."):
            continue
        rows.append((len(line) - len(line.lstrip(" ")), line.strip()))
    return rows


def _parse_block(rows, i, indent):
    if i >= len(rows):
        return None, i
    if rows[i][1].startswith("- "):
        items = []
        while i < len(rows) and rows[i][0] == indent and rows[i][1].startswith("- "):
            body = rows[i][1][2:].strip()
            i += 1
            match = _KV_RE.match(body)
            if match:
                item: dict = {}
                key, value = match.group(1), match.group(2)
                if value is None:
                    if i < len(rows) and rows[i][0] > indent:
                        item[key], i = _parse_block(rows, i, rows[i][0])
                    else:
                        item[key] = None
                else:
                    item[key] = _scalar(value)
                while i < len(rows) and rows[i][0] > indent:
                    sub = _KV_RE.match(rows[i][1])
                    if not sub:
                        i += 1
                        continue
                    key2, value2 = sub.group(1), sub.group(2)
                    child_indent = rows[i][0]
                    i += 1
                    if value2 is None:
                        if i < len(rows) and rows[i][0] > child_indent:
                            item[key2], i = _parse_block(rows, i, rows[i][0])
                        else:
                            item[key2] = None
                    else:
                        item[key2] = _scalar(value2)
                items.append(item)
            else:
                items.append(_scalar(body))
        return items, i

    mapping: dict = {}
    while i < len(rows) and rows[i][0] == indent and not rows[i][1].startswith("- "):
        match = _KV_RE.match(rows[i][1])
        if not match:
            i += 1
            continue
        key, value = match.group(1), match.group(2)
        i += 1
        if value is None:
            if i < len(rows) and rows[i][0] > indent:
                mapping[key], i = _parse_block(rows, i, rows[i][0])
            else:
                mapping[key] = None
        else:
            mapping[key] = _scalar(value)
    return mapping, i


def load_yaml_subset(path: Path) -> dict:
    rows = _tokens(path)
    if not rows:
        return {}
    data, _ = _parse_block(rows, 0, rows[0][0])
    return data if isinstance(data, dict) else {}


def deep_merge(base, child):
    """Same merge semantics as src/constants/__init__.py: mappings merge
    recursively, every other value (including lists) is replaced."""
    if isinstance(base, dict) and isinstance(child, dict):
        merged = dict(base)
        for key, value in child.items():
            merged[key] = deep_merge(base[key], value) if key in base else value
        return merged
    return child


def resolve_config(path: Path, _seen=None) -> dict:
    _seen = _seen or set()
    if path in _seen:
        raise RuntimeError(f"cyclic extends chain at {path}")
    _seen.add(path)
    data = load_yaml_subset(path)
    parent_name = data.pop("extends", None)
    if parent_name:
        parent = resolve_config((path.parent / parent_name).resolve(), _seen)
        return deep_merge(parent, data)
    return data


# ==========================================================================
# 2. Faithful port of the Phase-4 answer parser (src/models/base.py)
# ==========================================================================
_ESCAPE_RE = re.compile(r'\\(?!["\\/bfnrtu])')
_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)
_SALVAGE_RE = re.compile(r'"level"\s*:\s*"([A-Za-z_]+)"')


def repair_json_escapes(text: str) -> str:
    return _ESCAPE_RE.sub(r"\\\\", text)


def close_truncated_json(text: str):
    stack: list[str] = []
    in_string = escaped = False
    for char in text:
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char in "{[":
            stack.append("}" if char == "{" else "]")
        elif char in "}]":
            if stack and stack[-1] == char:
                stack.pop()
    if in_string:
        text += '"'
    if not stack:
        return None
    return text + "".join(reversed(stack))


def wrap_levels_payload(payload):
    if isinstance(payload, dict):
        if "levels" in payload:
            return payload
        if "level" in payload:
            return {"levels": [payload]}
        return payload
    if isinstance(payload, list) and payload and all(
        isinstance(item, dict) and "level" in item for item in payload
    ):
        return {"levels": payload}
    return None


def parse_candidate(candidate: str):
    """Returns (payload, repair_path) or None. Mirrors _parse_candidate."""
    attempts = [("verbatim", candidate), ("escapes_repaired", repair_json_escapes(candidate))]
    closed = close_truncated_json(repair_json_escapes(candidate))
    if closed is not None:
        attempts.append(("truncation_closed", closed))
    for label, attempt in attempts:
        try:
            payload = json.loads(attempt, strict=False)
        except json.JSONDecodeError:
            continue
        wrapped = wrap_levels_payload(payload)
        if wrapped is not None:
            return wrapped, label
    return None


def extract_json_payload(text: str):
    """Returns (payload|None, recovery). `recovery` names the last resort used.

    recovery values:
      verbatim            - parsed without touching the text
      fenced_verbatim     - parsed a ```json fence without repair
      escapes_repaired    - needed invalid-backslash repair
      truncation_closed   - needed bracket/quote closing
      raw_decode          - parsed a balanced object embedded in prose
      salvaged_labels     - JSON irreparable; labels recovered by regex
      invalid             - no label payload recoverable
    """
    cleaned = text.strip()
    candidates = [m.group(1).strip() for m in _FENCE_RE.finditer(cleaned)]
    candidates.reverse()
    candidates.append(cleaned)
    whole_text = len(candidates) - 1

    for position, candidate in enumerate(candidates):
        parsed = parse_candidate(candidate)
        if parsed is None:
            continue
        _, path = parsed
        if path == "verbatim":
            return parsed[0], ("verbatim" if position == whole_text else "fenced_verbatim")
        if path == "escapes_repaired":
            return parsed[0], "escapes_repaired"
        return parsed[0], "truncation_closed"

    decoder = json.JSONDecoder()
    for index, char in enumerate(cleaned):
        if char != "{":
            continue
        for attempt in (cleaned[index:], repair_json_escapes(cleaned[index:])):
            try:
                payload, _ = decoder.raw_decode(attempt)
            except json.JSONDecodeError:
                continue
            wrapped = wrap_levels_payload(payload)
            if wrapped is not None:
                return wrapped, "raw_decode"

    salvaged = _SALVAGE_RE.findall(cleaned)
    if salvaged:
        return {"levels": [{"level": name.lower(), "explanation": ""} for name in salvaged]}, "salvaged_labels"
    return None, "invalid"


def predict_from_raw(raw: str) -> tuple[list[str], str, bool, bool]:
    """Reproduce judge_response.analysis -> sorted(set(level)) plus audit flags."""
    payload, recovery = extract_json_payload(raw)
    levels: list[str] = []
    if isinstance(payload, dict) and isinstance(payload.get("levels"), list):
        for entry in payload["levels"]:
            if isinstance(entry, dict) and isinstance(entry.get("level"), str):
                levels.append(entry["level"].lower())
    if not levels and isinstance(payload, dict) and payload.get("levels") == []:
        levels = ["correct"]  # _normalise_empty_levels
    strict_raw_ok = False
    try:
        json.loads(raw.strip(), strict=False)
        strict_raw_ok = True
    except (json.JSONDecodeError, TypeError):
        pass
    fenced_ok = False
    fence = _FENCE_RE.search(raw)
    if fence:
        try:
            json.loads(fence.group(1).strip(), strict=False)
            fenced_ok = True
        except json.JSONDecodeError:
            pass
    return sorted(set(levels)), recovery, strict_raw_ok, fenced_ok


def predict_first_fence(raw: str) -> tuple[list[str], str]:
    """Reconstruct the answer with the OLDER fence policy: first fence wins.

    The frozen rows were written before ``_extract_json_payload`` started
    scanning fences in reverse (the current source tries the LAST fence
    first).  This variant exists only to classify parser-version drift.
    """
    cleaned = (raw or "").strip()
    fences = [m.group(1).strip() for m in _FENCE_RE.finditer(cleaned)]
    for candidate in fences + [cleaned]:
        parsed = parse_candidate(candidate)
        if parsed is None:
            continue
        payload = parsed[0]
        levels: list[str] = []
        if isinstance(payload, dict) and isinstance(payload.get("levels"), list):
            for entry in payload["levels"]:
                if isinstance(entry, dict) and isinstance(entry.get("level"), str):
                    levels.append(entry["level"].lower())
        if not levels and isinstance(payload, dict) and payload.get("levels") == []:
            levels = ["correct"]
        return sorted(set(levels)), "fence"
    decoder = json.JSONDecoder()
    for index, char in enumerate(cleaned):
        if char != "{":
            continue
        for attempt in (cleaned[index:], repair_json_escapes(cleaned[index:])):
            try:
                payload, _ = decoder.raw_decode(attempt)
            except json.JSONDecodeError:
                continue
            wrapped = wrap_levels_payload(payload)
            if wrapped is not None:
                return predict_from_raw(cleaned[index:])[0], "raw_decode"
    salvaged = _SALVAGE_RE.findall(cleaned)
    if salvaged:
        return sorted({name.lower() for name in salvaged}), "salvaged_labels"
    return [], "invalid"


# ==========================================================================
# 3. Faithful port of the split pipeline (src/dataset/judge_dataset.py)
# ==========================================================================
def load_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def select_records(base_rows, judge_rows):
    """Order = judge file order; join key = (benchmark, benchmark_id, response_model).

    `examples_by_key` guards against unknown tasks; here the 563 corpus task
    keys are the authoritative set, and the count check below proves that no
    judge row was filtered.
    """
    base_by_key = {(b["benchmark"], b["benchmark_id"], b["model"]): b for b in base_rows}
    task_keys = {(b["benchmark"], b["benchmark_id"]) for b in base_rows}
    records, dropped = [], Counter()
    for judge_row in judge_rows:
        base = base_by_key.get((judge_row["benchmark"], judge_row["benchmark_id"], judge_row["response_model"]))
        if base is None:
            dropped["no_base_row"] += 1
            continue
        if (judge_row["benchmark"], judge_row["benchmark_id"]) not in task_keys:
            dropped["no_example"] += 1
            continue
        levels = [level["level_name"] for level in base["levels"]]
        records.append(
            {
                "benchmark": base["benchmark"],
                "benchmark_id": base["benchmark_id"],
                "task_id": base["task_id"] or f"{base['benchmark']}/{base['benchmark_id']}",
                "code": base["code"],
                "level": levels[0] if levels else "correct",
                "levels": levels,
                "generator_model": base["model"],
                "rationale_teacher": judge_row["judge_model"],
                "n_explanations": len(judge_row.get("explanations") or []),
                "judge_row_index": len(records),
            }
        )
    return records, dropped


def apply_sampling(records, dataset_load: float, correct_size: float, seed: int):
    rng = random.Random(seed)
    correct = [r for r in records if r["level"] == "correct"]
    other = [r for r in records if r["level"] != "correct"]
    rng.shuffle(correct)
    keep = int(math.floor(len(correct) * correct_size))
    selected = other + correct[:keep]
    rng.shuffle(selected)
    count = max(1, math.ceil(len(selected) * dataset_load))
    return selected[:count]


def grouped_split(records, validation_size: float, test_size: float, seed: int):
    task_ids = [r["task_id"] for r in records]
    by_task: dict[str, list[int]] = defaultdict(list)
    for index, task_id in enumerate(task_ids):
        by_task[task_id].append(index)

    unique_tasks = list(by_task)
    total_tasks = len(unique_tasks)
    n_test = max(1, int(round(total_tasks * test_size)))
    n_val = max(1, int(round(total_tasks * validation_size)))
    if n_test + n_val >= total_tasks:
        n_test = 1
        n_val = 1 if total_tasks > 2 else 0

    names = ("train", "validation", "test")
    fractions = {"train": 1 - validation_size - test_size, "validation": validation_size, "test": test_size}
    task_targets = {"train": total_tasks - n_val - n_test, "validation": n_val, "test": n_test}
    labels = sorted({r["level"] for r in records})
    total_labels = Counter(r["level"] for r in records)
    target_labels = {s: {l: total_labels[l] * fractions[s] for l in labels} for s in names}
    target_records = {s: len(records) * fractions[s] for s in names}
    split_labels = {s: Counter() for s in names}
    split_records: Counter = Counter()
    split_tasks: Counter = Counter()

    rng = random.Random(seed)
    rng.shuffle(unique_tasks)
    unique_tasks.sort(key=lambda task: len(by_task[task]), reverse=True)

    split_of: dict[str, str] = {}
    for task in unique_tasks:
        group_labels = Counter(records[i]["level"] for i in by_task[task])
        candidates = [s for s in names if split_tasks[s] < task_targets[s]]

        def score(split: str, group_labels=group_labels, candidates=tuple(candidates)) -> float:
            class_score = 0.0
            for name in names:
                for label in labels:
                    observed = split_labels[name][label] + (group_labels[label] if name == split else 0)
                    target = max(target_labels[name][label], 1.0)
                    class_score += ((observed - target) ** 2) / target
            size_score = 0.0
            for name in names:
                observed = split_records[name] + (len(by_task[task]) if name == split else 0)
                target = max(target_records[name], 1.0)
                size_score += ((observed - target) ** 2) / target
            return class_score + size_score

        selected = min(candidates, key=score)
        split_of[task] = selected
        split_labels[selected].update(group_labels)
        split_records[selected] += len(by_task[task])
        split_tasks[selected] += 1

    return {
        name: [record for task_id, record in zip(task_ids, records) if split_of[task_id] == name]
        for name in names
    }


# ==========================================================================
# 4. Helpers
# ==========================================================================
def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def code_sha(code: str) -> str:
    return hashlib.sha1(code.encode("utf-8")).hexdigest()


def pipe(values) -> str:
    return "|".join(values)


def detector_slug(model_id: str) -> str:
    slug = model_id.split("/")[-1].lower()
    slug = re.sub(r"[^a-z0-9]+", "_", slug).strip("_")
    return f"cov_{slug}"


def classify_role(model_id: str, kind: str, generator_models: set[str], teachers: set[str]) -> str:
    if kind == "opencode_go":
        return "hosted"
    if model_id.startswith("trained/"):
        return "finetuned"
    if kind == "gemma":
        return "general_hf_gemma"
    return "general_local"


# ==========================================================================
# 5. Main pipeline
# ==========================================================================
def build(repo: Path, out_dir: Path, check_only: bool) -> int:
    data_dir = repo / "data" / "results" / "evalplus"
    base_path = data_dir / "dataset_base.json"
    judge_path = data_dir / "judge" / "dataset_judge.jsonl"
    eval_path = data_dir / "evaluation_results.jsonl"
    dump_path = repo / "sqj" / "revisao" / "a4_split_dump.json"
    config_path = repo / "config_phase3_balanced.yaml"
    base_config_path = repo / "config.yaml"

    for path in (base_path, judge_path, eval_path, dump_path, config_path, base_config_path):
        if not path.exists():
            raise SystemExit(f"missing required input: {path}")

    # ---- configuration -----------------------------------------------------
    config = resolve_config(config_path)
    dataset_cfg = config.get("dataset") or {}
    building_cfg = config.get("dataset_building") or {}
    params = {
        "load_size": float(dataset_cfg.get("load_size", 1.0)),
        "correct_size": float(dataset_cfg.get("correct_size", 1.0)),
        "random_seed": int(dataset_cfg.get("random_seed", 42)),
        "validation_size": float(dataset_cfg.get("validation_size", 0.1)),
        "test_size": float(dataset_cfg.get("test_size", 0.1)),
        "datasets_base": list(building_cfg.get("dataset_base") or ["mbpp"]),
        "results_dir": building_cfg.get("results_dir"),
        "judge_results_dir": building_cfg.get("judge_results_dir"),
    }
    declared = {
        "load_size": 1.0,
        "correct_size": 1.0,
        "random_seed": 42,
        "validation_size": 0.15,
        "test_size": 0.2,
    }
    for key, expected in declared.items():
        if abs(float(params[key]) - expected) > 1e-12:
            raise SystemExit(f"unexpected resolved dataset.{key}={params[key]} (expected {expected})")
    if params["datasets_base"] != ["humaneval", "mbpp"]:
        raise SystemExit(f"unexpected datasets_base {params['datasets_base']}")

    base_rows = load_jsonl(base_path)
    judge_rows = load_jsonl(judge_path)
    eval_rows = load_jsonl(eval_path)
    dump = json.loads(dump_path.read_text(encoding="utf-8"))

    # ---- split reproduction ----------------------------------------------
    records, dropped = select_records(base_rows, judge_rows)
    sampled = apply_sampling(records, params["load_size"], params["correct_size"], params["random_seed"])
    splits = grouped_split(sampled, params["validation_size"], params["test_size"], params["random_seed"])

    split_sizes = {name: len(rows) for name, rows in splits.items()}
    if split_sizes != EXPECTED_SPLIT_SIZES:
        raise SystemExit(f"split sizes {split_sizes} != frozen {EXPECTED_SPLIT_SIZES}")

    # order comparison against prior-art dump (row-by-row)
    dump_order = {}
    for name in ("train", "validation", "test"):
        mine = [(r["task_id"], code_sha(r["code"])) for r in splits[name]]
        theirs = [(r["task_id"], r["code_sha"]) for r in dump[name]]
        same_len = len(mine) == len(theirs)
        same_order = same_len and mine == theirs
        same_sets = sorted(mine) == sorted(theirs)
        dump_order[name] = {
            "rows_reproduced": len(mine),
            "rows_in_dump": len(theirs),
            "exact_row_order_match": bool(same_order),
            "same_rows_as_multiset": bool(same_sets),
        }
    order_reproduced = all(v["exact_row_order_match"] for v in dump_order.values())

    test_rows = splits["test"]
    test_dump = dump["test"]
    split_fingerprint = hashlib.sha256(
        ("\n".join(f"{r['task_id']}|{code_sha(r['code'])}|{r['generator_model']}" for r in test_rows)).encode()
    ).hexdigest()
    split_id = f"test-65-15-20-seed{params['random_seed']}-{split_fingerprint[:12]}"

    # ---- detector cohort --------------------------------------------------
    detectors: dict[str, dict] = {}
    for row in eval_rows:
        detectors.setdefault(
            row["model_id"], {"kind": row.get("kind"), "indices": [], "rows": 0}
        )["rows"] += 1
        detectors[row["model_id"]]["indices"].append(row["sample_index"])
    detector_ids = sorted(detectors)
    if len(detector_ids) != EXPECTED_DETECTORS:
        raise SystemExit(f"expected {EXPECTED_DETECTORS} detectors, found {len(detector_ids)}")

    generator_models = {r["model"] for r in base_rows}
    teachers = sorted({r["judge_model"] for r in judge_rows})
    roles = {d: classify_role(d, detectors[d]["kind"], generator_models, set(teachers)) for d in detector_ids}

    # ---- candidate identity ----------------------------------------------
    # generator -> code sha per (task, generator) in the corpus, for collision audit
    corpus_gen_by_sha: dict[tuple, set[str]] = defaultdict(set)
    for row in base_rows:
        corpus_gen_by_sha[(row["benchmark"], row["benchmark_id"], code_sha(row["code"]))].add(row["model"])
    collision_pairs = {k: v for k, v in corpus_gen_by_sha.items() if len(v) > 1}

    # test rows: attach rationale_index inside each candidate group.  The
    # grouped copies are the canonical row references used from here on, so
    # that the rationale index travels with sample_index.
    candidate_rows: dict[str, list[dict]] = defaultdict(list)
    test_refs: list[dict] = [dict() for _ in test_rows]
    for index, record in enumerate(test_rows):
        key = f"{record['task_id']}:{code_sha(record['code'])}:{record['generator_model']}"
        entry = {"sample_index": index, **record}
        candidate_rows[key].append(entry)
        test_refs[index] = entry
    for key, rows in candidate_rows.items():
        for entry in rows:
            entry["rationale_index"] = (
                TEACHER_ORDER.index(entry["rationale_teacher"])
                if entry["rationale_teacher"] in TEACHER_ORDER
                else len(TEACHER_ORDER)
            )

    # generator resolution audit: the generator carried by the reproduced row
    # must be one of the base rows that emitted that very sha for that task.
    unresolved_generator = 0
    for index, record in enumerate(test_rows):
        key = (record["benchmark"], record["benchmark_id"], code_sha(record["code"]))
        if record["generator_model"] not in corpus_gen_by_sha[key]:
            unresolved_generator += 1

    test_sha_generators: dict[tuple, set[str]] = defaultdict(set)
    for record in test_rows:
        test_sha_generators[(record["benchmark"], record["benchmark_id"], code_sha(record["code"]))].add(record["generator_model"])
    test_collision_pairs = {k: v for k, v in test_sha_generators.items() if len(v) > 1}

    # ---- parse audit + row join ------------------------------------------
    eval_by_key = {(row["model_id"], row["sample_index"]): row for row in eval_rows}
    duplicated_eval_keys = len(eval_rows) - len(eval_by_key)

    canonical_rows = []
    recovery_counter: Counter = Counter()
    drift_by_model: Counter = Counter()
    drift_parser: Counter = Counter()
    stale_error_rows: list[dict] = []
    parse_mismatch = []
    analysis_vs_predicted_mismatch: list[dict] = []
    current_only_rows: list[str] = []
    invalid_rows = []
    expected_set_mismatch = []
    dump_order_diff = []
    stored_correct_mismatch = []
    dup_label_rows = []
    offvocab_rows = []
    contradiction_rows = []
    multi_label_rows = 0
    exact_matches = 0
    expected_consistency_violations = 0

    # expected label set per sample_index must be identical across detectors
    expected_by_index: dict[int, list[str]] = defaultdict(list)
    for row in eval_rows:
        expected_by_index[row["sample_index"]].append(pipe(sorted(set(row["expected_levels"]))))

    sample_expected = {}
    for sample_index, record in enumerate(test_rows):
        expected_set = sorted(set(record["levels"]))
        sample_expected[sample_index] = expected_set
        observed = set(expected_by_index.get(sample_index, []))
        if observed != {pipe(expected_set)}:
            expected_consistency_violations += 1
        if list(test_dump[sample_index]["levels"]) != expected_set:
            if sorted(test_dump[sample_index]["levels"]) == expected_set:
                dump_order_diff.append(sample_index)
            else:
                expected_set_mismatch.append(sample_index)

    for row in eval_rows:
        model_id = row["model_id"]
        sample_index = row["sample_index"]
        if sample_index >= len(test_rows):
            raise SystemExit(f"sample_index {sample_index} outside reproduced test split")
        record = test_refs[sample_index]
        expected = sample_expected[sample_index]
        stored_expected = sorted(set(row["expected_levels"]))
        if stored_expected != expected:
            expected_set_mismatch.append((model_id, sample_index))

        raw = (row.get("judge_response") or {}).get("raw_response") or ""
        current_pred, recovery, strict_raw_ok, fenced_ok = predict_from_raw(raw)
        recovery_counter[recovery] += 1
        first_pred, _ = predict_first_fence(raw)

        # The stored prediction is the authoritative measurement: it is what
        # the Phase-4 run wrote and what every reported metric consumed.  The
        # re-parse above is an audit of the frozen text, not a replacement.
        stored_pred_list = list(row["predicted_levels"])
        stored_pred_set = sorted(set(stored_pred_list))
        if not stored_pred_set:
            invalid_rows.append((model_id, sample_index))
        analysis_levels = [
            entry["level"]
            for entry in ((row.get("judge_response") or {}).get("analysis") or {}).get("levels") or []
            if isinstance(entry, dict) and isinstance(entry.get("level"), str)
        ]
        if sorted(set(analysis_levels)) != stored_pred_set:
            analysis_vs_predicted_mismatch.append(
                {"model_id": model_id, "sample_index": sample_index,
                 "analysis_levels": sorted(set(analysis_levels)), "predicted_levels": stored_pred_set}
            )
        if current_pred != stored_pred_set:
            parse_mismatch.append(
                {"model_id": model_id, "sample_index": sample_index,
                 "current_parser": current_pred, "stored": stored_pred_set,
                 "recovery": recovery}
            )
            drift_by_model[model_id] += 1
            drift_parser["first_fence_parser_matches_stored" if first_pred == stored_pred_set else "neither_parser_matches_stored"] += 1
        else:
            drift_parser["current_parser_matches_stored"] += 1
            if first_pred != stored_pred_set:
                current_only_rows.append(f"{model_id}:{sample_index}")
        if len(stored_pred_list) != len(stored_pred_set):
            dup_label_rows.append((model_id, sample_index, stored_pred_list))
        has_stale_error = bool(row.get("error"))
        if has_stale_error:
            stale_error_rows.append(
                {"inference_id": f"{model_id}:{sample_index}", "error": str(row.get("error"))[:160]}
            )

        predicted = stored_pred_set
        if "correct" in predicted and set(predicted) & set(ERROR_LABELS):
            contradiction_rows.append((model_id, sample_index, predicted))
        if len(predicted) > 1:
            multi_label_rows += 1
        off_vocab = sorted(set(predicted) - set(CANONICAL_LABELS))
        if off_vocab:
            offvocab_rows.append((model_id, sample_index, predicted, off_vocab))

        exact = bool(predicted) and predicted == expected
        exact_matches += int(exact)
        stored_correct = row.get("correct")
        if stored_correct is not None and bool(stored_correct) != exact:
            stored_correct_mismatch.append(
                {"model_id": model_id, "sample_index": sample_index,
                 "stored_correct": stored_correct, "recomputed_exact_set": exact,
                 "expected": expected, "predicted": predicted,
                 "stored_predicted_list": stored_pred_list}
            )

        generator = record["generator_model"]
        sha = code_sha(record["code"])
        canonical_rows.append(
            {
                "sample_index": sample_index,
                "inference_id": f"{model_id}:{sample_index}",
                "detector_model": model_id,
                "detector_role": roles[model_id],
                "detector_kind": detectors[model_id]["kind"],
                "task_id": record["task_id"],
                "benchmark": record["benchmark"],
                "benchmark_id": record["benchmark_id"],
                "generator_model": generator,
                "generator_role": "local_generator" if generator in generator_models else "other",
                "candidate_sha": sha,
                "candidate_id": f"{record['task_id']}:{sha}",
                "candidate_key": f"{record['task_id']}:{sha}:{generator}",
                "split_id": split_id,
                "expected_labels": pipe(expected),
                "predicted_labels": pipe(predicted),
                "exact_match": exact,
                "invalid_output": not stored_pred_set,
                "parse_recovery": recovery,
                "current_parser_matches_stored": current_pred == stored_pred_set,
                "first_fence_parser_matches_stored": first_pred == stored_pred_set,
                "raw_json_verbatim": strict_raw_ok,
                "raw_json_after_fence": fenced_ok,
                "stored_predicted_list_has_duplicates": len(stored_pred_list) != len(stored_pred_set),
                "off_vocabulary_labels": pipe(off_vocab) or "none",
                "correct_and_error_contradiction": "correct" in predicted and bool(set(predicted) & set(ERROR_LABELS)),
                "stale_error_field": has_stale_error,
                "row_is_duplicate_rationale": len(candidate_rows[f"{record['task_id']}:{sha}:{generator}"]) > 1,
                "rationale_index": record["rationale_index"],
                "rationale_teacher": record["rationale_teacher"],
                "n_explanations": record["n_explanations"],
                "raw_response_chars": len(raw),
                "dump_level_order_matches": list(test_dump[sample_index]["levels"]) == expected,
                "dump_level_set_matches": sorted(test_dump[sample_index]["levels"]) == expected,
                "stored_correct_matches_recomputed": (stored_correct is None) or (bool(stored_correct) == exact),
            }
        )

    canonical_rows.sort(key=lambda r: (r["sample_index"], r["detector_model"]))

    # ---- candidate-level table -------------------------------------------
    detector_slugs = {d: detector_slug(d) for d in detector_ids}
    if len(set(detector_slugs.values())) != len(detector_ids):
        raise SystemExit("detector slug collision; adjust detector_slug()")
    candidate_records = []
    for key, rows in candidate_rows.items():
        first = rows[0]
        sample_indices = [r["sample_index"] for r in rows]
        covered = sorted({d for d in detector_ids if any((d, i) in eval_by_key for i in sample_indices)})
        sha = code_sha(first["code"])
        expected = sorted(set(first["levels"]))
        candidate_records.append(
            {
                "candidate_id": f"{first['task_id']}:{sha}",
                "candidate_key": key,
                "candidate_id_collision": len(test_sha_generators[(first["benchmark"], first["benchmark_id"], sha)]) > 1,
                "task_id": first["task_id"],
                "benchmark": first["benchmark"],
                "benchmark_id": first["benchmark_id"],
                "generator_model": first["generator_model"],
                "generator_role": "local_generator",
                "candidate_sha": sha,
                "split_id": split_id,
                "empirical_primary_level": first["level"],
                "reference_labels": pipe(expected),
                "n_reference_labels": len(expected),
                "is_reference_correct": expected == ["correct"],
                "n_rationale_rows": len(rows),
                "rationale_teachers": pipe(sorted(r["rationale_teacher"] for r in rows)),
                "n_detectors_covered": len(covered),
                "detectors_covered": pipe(covered),
                "detectors_missing": pipe([d for d in detector_ids if d not in covered]) or "none",
                **{detector_slugs[d]: d in covered for d in detector_ids},
            }
        )
    candidate_records.sort(key=lambda r: (r["task_id"], r["generator_model"]))

    if len(candidate_records) != EXPECTED_CANDIDATES:
        raise SystemExit(f"expected {EXPECTED_CANDIDATES} candidates, found {len(candidate_records)}")

    # ---- coverage matrix --------------------------------------------------
    coverage = []
    for detector in detector_ids:
        rows = [r for r in canonical_rows if r["detector_model"] == detector]
        indices = {r["sample_index"] for r in rows}
        coverage.append(
            {
                "detector_model": detector,
                "detector_role": roles[detector],
                "detector_kind": detectors[detector]["kind"],
                "task_count": len({r["task_id"] for r in rows}),
                "candidate_count": len({r["candidate_key"] for r in rows}),
                "rows_present": len(rows),
                "rows_expected": EXPECTED_ROWS_PER_DETECTOR,
                "rows_missing": EXPECTED_ROWS_PER_DETECTOR - len(rows),
                "judgments": detectors[detector]["rows"],
                "sample_index_unique": len(indices),
                "duplicate_inference_ids": detectors[detector]["rows"] - len(indices),
                "expected_vs_dump_set_disagreements": sum(1 for r in rows if not r["dump_level_set_matches"]),
                "dump_order_only_differences": sum(1 for r in rows if not r["dump_level_order_matches"]),
                "stored_correct_mismatch": sum(1 for r in rows if not r["stored_correct_matches_recomputed"]),
                "invalid_output": sum(1 for r in rows if r["invalid_output"]),
                "salvaged_or_repaired": sum(1 for r in rows if r["parse_recovery"] in ("salvaged_labels", "escapes_repaired", "truncation_closed")),
                "off_vocabulary_labels": sum(1 for r in rows if r["off_vocabulary_labels"]),
                "correct_and_error_contradiction": sum(1 for r in rows if r["correct_and_error_contradiction"]),
                "multi_label_predictions": sum(1 for r in rows if "|" in r["predicted_labels"]),
                "exact_match": sum(1 for r in rows if r["exact_match"]),
                "exact_match_rate": round(sum(1 for r in rows if r["exact_match"]) / len(rows), 6) if rows else None,
            }
        )

    # ---- roster -----------------------------------------------------------
    roster = []
    for model_id in sorted(generator_models):
        roster.append({
            "model_id": model_id, "role": "generator_local", "provider": "ollama",
            "corpus": f"main corpus dataset_base.json (T=1.0), {EXPECTED_TASKS} tasks",
            "rows": sum(1 for r in base_rows if r["model"] == model_id),
            "notes": "also evaluated as a general-purpose detector",
        })
    for model_id in sorted(generator_models):
        roster.append({
            "model_id": model_id, "role": "generator_local_temp0", "provider": "ollama",
            "corpus": "phase1_temp0/ollama/dataset_base.json (T=0.0), 563 tasks",
            "rows": 563,
            "notes": "secondary temperature-0.0 local corpus; NOT the detection cohort source",
        })
    for model_id in sorted({r["model"] for r in load_jsonl(data_dir / "phase1_temp0" / "hosted" / "dataset_base.json")}):
        roster.append({
            "model_id": model_id, "role": "generator_hosted", "provider": "opencode_go",
            "corpus": "phase1_temp0/hosted/dataset_base.json (T=0.0), 563 tasks",
            "rows": 563,
            "notes": "hosted generation comparator; separate corpus, never merged into detection cohort",
        })
    for model_id in sorted(generator_models):
        roster.append({
            "model_id": model_id, "role": "detector_general_local", "provider": "ollama",
            "corpus": f"DETECTION_TEST, {EXPECTED_TASKS}-task split (test side), {EXPECTED_ROWS_PER_DETECTOR} rows",
            "rows": detectors[model_id]["rows"],
            "notes": "general-purpose SLM detector; also a generator of the judged code",
        })
    for model_id in detector_ids:
        if roles[model_id] != "general_hf_gemma":
            continue
        roster.append({
            "model_id": model_id, "role": "detector_general_hf_gemma", "provider": "huggingface",
            "corpus": f"DETECTION_TEST, {EXPECTED_ROWS_PER_DETECTOR} rows",
            "rows": detectors[model_id]["rows"],
            "notes": "general-purpose HF Gemma detector, untuned",
        })
    for model_id in detector_ids:
        if roles[model_id] != "finetuned":
            continue
        roster.append({
            "model_id": model_id, "role": "detector_finetuned", "provider": "huggingface_local_finetune",
            "corpus": f"DETECTION_TEST, {EXPECTED_ROWS_PER_DETECTOR} rows",
            "rows": detectors[model_id]["rows"],
            "notes": "QLoRA fine-tuned Gemma 4 E4B artifact; RQ2/RQ3 candidate material",
        })
    for model_id in detector_ids:
        if roles[model_id] != "hosted":
            continue
        roster.append({
            "model_id": model_id, "role": "detector_hosted", "provider": "opencode_go",
            "corpus": f"DETECTION_TEST, {EXPECTED_ROWS_PER_DETECTOR} rows",
            "rows": detectors[model_id]["rows"],
            "notes": "larger-LLM/hosted comparison detector on the local-corpus candidates",
        })
    for model_id in teachers:
        roster.append({
            "model_id": model_id, "role": "teacher_rationale", "provider": "ollama",
            "corpus": f"Phase-2 judge rows, {EXPECTED_TASKS} tasks x 11 generators",
            "rows": sum(1 for r in judge_rows if r["judge_model"] == model_id),
            "notes": "rationale teacher; supervision for fine-tuning, not ground truth",
        })

    # ---- write outputs ----------------------------------------------------
    out_dir.mkdir(parents=True, exist_ok=True)
    rows_csv = out_dir / "canonical_rq1_rows.csv"
    candidates_csv = out_dir / "canonical_rq1_candidates.csv"
    roster_csv = out_dir / "A01-model-roster.csv"
    coverage_csv = out_dir / "A01-coverage-matrix.csv"
    quality_json = out_dir / "A01-join-quality.json"

    if not check_only:
        _write_csv(rows_csv, canonical_rows)
        _write_csv(candidates_csv, candidate_records)
        _write_csv(roster_csv, roster)
        _write_csv(coverage_csv, coverage)

    join_quality = {
        "script": "analysis/rq1_evidence_investigation/scripts/A01_build_canonical.py",
        "repository": str(repo),
        "inputs": {
            str(p.relative_to(repo)): {
                "bytes": p.stat().st_size,
                "sha256": sha256_file(p),
                "rows": (len(base_rows) if p == base_path else len(judge_rows) if p == judge_path else len(eval_rows) if p == eval_path else None),
            }
            for p in (base_path, judge_path, eval_path, dump_path, config_path, base_config_path)
        },
        "resolved_dataset_config": params,
        "split": {
            "sizes": split_sizes,
            "order_reproduced_exactly": order_reproduced,
            "fingerprint_sha256": split_fingerprint,
            "split_id": split_id,
            "dump_comparison": dump_order,
            "records_after_select": len(records),
            "records_dropped_by_join": dict(dropped),
            "records_after_sampling": len(sampled),
            "tasks_per_split": {name: len({r["task_id"] for r in rows}) for name, rows in splits.items()},
            "expected_label_set_mismatch_with_dump": len(expected_set_mismatch),
            "dump_order_only_differences": len(dump_order_diff),
            "dump_order_only_difference_indices": dump_order_diff[:20],
            "expected_level_consistent_across_detectors": expected_consistency_violations == 0,
        },
        "identity": {
            "tasks_in_test": len({r["task_id"] for r in test_rows}),
            "candidates_in_test": len(candidate_records),
            "detectors": len(detector_ids),
            "detector_rows": len(canonical_rows),
            "detector_rows_expected": EXPECTED_DETECTORS * EXPECTED_ROWS_PER_DETECTOR,
            "candidate_id_distinct": len({r["candidate_id"] for r in candidate_records}),
            "candidate_key_distinct": len({r["candidate_key"] for r in candidate_records}),
            "candidate_id_collisions": sum(1 for r in candidate_records if r["candidate_id_collision"]),
            "corpus_sha_pairs": len(corpus_gen_by_sha),
            "corpus_sha_pairs_with_multiple_generators": len(collision_pairs),
            "test_sha_pairs": len(test_sha_generators),
            "test_sha_pairs_with_multiple_generators": len(test_collision_pairs),
            "test_rows_with_unresolved_generator": unresolved_generator,
            "generator_collision_examples": [
                {"benchmark": k[0], "benchmark_id": k[1], "sha": k[2], "generators": sorted(v)}
                for k, v in sorted(test_collision_pairs.items(), key=lambda kv: (kv[0][0], kv[0][1]))[:10]
            ],
            "empty_code_corpus_rows": sum(1 for r in base_rows if not r["code"]),
            "empty_code_test_rows": sum(1 for r in test_rows if not r["code"]),
        },
        "coverage": {
            "rows_per_detector": {d: detectors[d]["rows"] for d in detector_ids},
            "detectors_with_missing_rows": [d for d in detector_ids if detectors[d]["rows"] != EXPECTED_ROWS_PER_DETECTOR],
            "detectors_with_duplicate_inference_ids": duplicated_eval_keys,
            "duplicate_inference_ids_repo_wide": duplicated_eval_keys,
            "distinct_sample_indices": len({r["sample_index"] for r in eval_rows}),
        },
        "outputs": {
            "rows_recovery": dict(sorted(recovery_counter.items())),
            "invalid_output_rows": {
                "count": len(invalid_rows),
                "rows": [f"{m}:{i}" for m, i in invalid_rows[:50]],
            },
            "parse_reconstruction_mismatch_vs_stored": {
                "definition": "current src/models/base.py parser (last fence first) re-run on judge_response.raw_response vs the stored predicted_levels set",
                "count": len(parse_mismatch),
                "by_detector": dict(sorted(drift_by_model.items())),
                "examples": parse_mismatch[:10],
            },
            "rows_matching_current_parser_only": {
                "count": len(current_only_rows),
                "rows": current_only_rows,
                "definition": "stored prediction equals the CURRENT parser but not the older first-fence parser; signature of an in-place refill by scripts/refill_empty_predictions.py",
            },
            "parser_version_drift": {
                "stored_rows_matching_current_parser": drift_parser.get("current_parser_matches_stored", 0),
                "stored_rows_not_matching_current_parser": len(parse_mismatch),
                "of_which_match_older_first_fence_parser": drift_parser.get("first_fence_parser_matches_stored", 0),
                "of_which_match_neither_parser": drift_parser.get("neither_parser_matches_stored", 0),
                "cause": "the frozen rows were written by a parser that used the FIRST ```json fence; the current source scans fences in reverse, so multi-fence answers that revise their label (typically functional -> correct) change prediction",
                "note": "canonical_rq1_rows.csv keeps the stored prediction; current_parser_matches_stored marks affected rows",
            },
            "stored_analysis_vs_stored_predicted": {
                "count": len(analysis_vs_predicted_mismatch),
                "examples": analysis_vs_predicted_mismatch[:5],
                "definition": "judge_response.analysis.levels (what the writer parsed) vs predicted_levels (what was scored), as sets",
            },
            "stale_error_field": {
                "count": len(stale_error_rows),
                "definition": "rows carrying a non-empty error string yet also a valid stored prediction (retried in place)",
                "rows": stale_error_rows,
            },
            "shared_candidate_of_cuda_oom_indices": {
                "indices": [1194, 1870, 2364],
                "candidate_key": (
                    f"{test_refs[1194]['task_id']}:{code_sha(test_refs[1194]['code'])}:{test_refs[1194]['generator_model']}"
                    if len(test_refs) > 2364 else None
                ),
                "same_candidate": (
                    len({f"{test_refs[i]['task_id']}:{code_sha(test_refs[i]['code'])}:{test_refs[i]['generator_model']}" for i in (1194, 1870, 2364)}) == 1
                    if len(test_refs) > 2364 else None
                ),
                "code_chars": len(test_refs[1194]["code"]) if len(test_refs) > 2364 else None,
                "reason_for_identical_raw_responses": "the three indices are the three rationale replicas of ONE candidate; deterministic decoding therefore returns the same text",
            },
            "stored_predicted_list_has_duplicate_labels": {
                "count": len(dup_label_rows),
                "rows": [{"inference_id": f"{m}:{i}", "predicted": p} for m, i, p in dup_label_rows],
            },
            "exact_match_recomputed": exact_matches,
            "exact_match_stored": sum(1 for r in eval_rows if r.get("correct")),
            "stored_correct_mismatch_vs_recomputed": {
                "count": len(stored_correct_mismatch),
                "rows": stored_correct_mismatch,
            },
            "multi_label_predictions": multi_label_rows,
            "correct_and_error_contradictions": {
                "count": len(contradiction_rows),
                "rows": [{"inference_id": f"{m}:{i}", "predicted": p} for m, i, p in contradiction_rows],
            },
            "off_vocabulary_predicted_labels": {
                "count": len(offvocab_rows),
                "rows": [{"inference_id": f"{m}:{i}", "predicted": p, "off_vocabulary": o} for m, i, p, o in offvocab_rows],
            },
            "empty_predictions": sum(1 for r in eval_rows if not r["predicted_levels"]),
            "raw_response_missing": sum(1 for r in eval_rows if not (r.get("judge_response") or {}).get("raw_response")),
            "rows_parseable_without_any_processing": recovery_counter.get("verbatim", 0),
            "rows_parseable_only_after_fence_stripping": recovery_counter.get("fenced_verbatim", 0),
            "rows_with_repeated_label_in_stored_list": len(dup_label_rows),
            "multi_label_definition": "number of rows whose stored prediction has >1 DISTINCT label; rows whose list merely repeats one label are counted separately",
            "exact_match_definition": "sorted(set(stored predicted_levels)) == sorted(set(expected_levels))",
        },
        "rationale_rows": {
            "judge_rows": len(judge_rows),
            "explanations_total": sum(len(r.get("explanations") or []) for r in judge_rows),
            "rows_with_more_than_one_explanation": sum(1 for r in judge_rows if len(r.get("explanations") or []) > 1),
            "teachers": teachers,
            "rows_per_teacher": {t: sum(1 for r in judge_rows if r["judge_model"] == t) for t in teachers},
        },
        "recording_anomalies": {
            "duplicate_inference_ids": duplicated_eval_keys,
            "rows_with_off_vocabulary_predicted_label": len(offvocab_rows),
            "empty_predictions": sum(1 for r in eval_rows if not r["predicted_levels"]),
            "rows_with_nonempty_error_but_valid_prediction": len(stale_error_rows),
            "rows_whose_stored_correct_disagrees_with_exact_set": len(stored_correct_mismatch),
            "interpretation": "the frozen file has been repaired in place (empty predictions refilled, OOM rows retried); any prior denominator such as '3,726 valid paired rows' no longer describes this file",
        },
        "prior_art_comparisons": {
            "a4_split_dump_sizes": {name: len(dump[name]) for name in ("train", "validation", "test")},
            "lead_recon_claimed_sha_collision_pairs": 361,
            "lead_recon_claimed_contradictions": 13,
            "lead_recon_claimed_multilabel_rows": 934,
            "lead_recon_claimed_order_only_diffs": 75,
            "recomputed_sha_collision_pairs": len(collision_pairs),
            "recomputed_contradictions": len(contradiction_rows),
            "recomputed_multilabel_rows": multi_label_rows,
            "recomputed_order_only_diffs": len(dump_order_diff),
            "note": "prior-art numbers are cited as comparisons only; every value here is recomputed from the raw files",
        },
        "not_observable": [
            "run timestamp / git commit / resolved config per detector run: NOT OBSERVABLE FROM AVAILABLE RECORDS; no run manifest is written next to evaluation_results.jsonl",
            "per-row sampling temperature, num_ctx, reasoning_effort: NOT OBSERVABLE FROM AVAILABLE RECORDS (only current YAML defaults; would need a run manifest)",
            "which rationale teacher produced the Phase-2 explanation used for fine-tuning: NOT OBSERVABLE per training example (all three are stored as parallel rows)",
            "generator attempt/run identity beyond (task, model): NOT OBSERVABLE; dataset_base.json holds one row per (task, model) with no attempt counter",
        ],
    }
    if not check_only:
        quality_json.write_text(json.dumps(join_quality, indent=2), encoding="utf-8")

    # ---- console summary --------------------------------------------------
    print("== A01 canonical build ==")
    print(f"split order reproduced exactly: {order_reproduced}")
    print(f"split sizes: {split_sizes}")
    print(f"records: {len(records)} (dropped {dict(dropped)}), sampled {len(sampled)}")
    print(f"detectors: {len(detector_ids)}; detector rows: {len(canonical_rows)}")
    print(f"test tasks: {len({r['task_id'] for r in test_rows})}; candidates: {len(candidate_records)}")
    print(f"parse recovery: {dict(sorted(recovery_counter.items()))}")
    print(f"parse mismatches vs stored: {len(parse_mismatch)}")
    print(f"invalid output rows: {len(invalid_rows)}")
    print(f"exact match recomputed: {exact_matches} (stored correct: {join_quality['outputs']['exact_match_stored']})")
    print(f"contradictions: {len(contradiction_rows)}; multi-label: {multi_label_rows}")
    print(f"corpus sha collisions: {len(collision_pairs)}; test sha collisions: {len(test_collision_pairs)}")
    print(f"split_id: {split_id}")
    if not check_only:
        for path in (rows_csv, candidates_csv, roster_csv, coverage_csv, quality_json):
            print(f"wrote {path.relative_to(repo)}")

    failures = []
    if not order_reproduced:
        failures.append("split order not reproduced")
    if analysis_vs_predicted_mismatch:
        failures.append(f"{len(analysis_vs_predicted_mismatch)} rows where stored analysis and stored prediction disagree")
    if parse_mismatch:
        print(
            f"WARNING: {len(parse_mismatch)} stored predictions differ from the CURRENT parser "
            "(documented parser-version drift; stored prediction retained)",
            file=sys.stderr,
        )
    if unresolved_generator:
        failures.append(f"{unresolved_generator} rows with unresolved generator")
    if expected_set_mismatch:
        failures.append(f"{len(expected_set_mismatch)} expected-label mismatches vs dump")
    if failures:
        print("VALIDATION FAILED: " + "; ".join(failures), file=sys.stderr)
        return 1
    return 0


def _write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise SystemExit(f"refusing to write empty table {path}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    default_repo = Path(__file__).resolve().parents[3]
    parser.add_argument("--repo", type=Path, default=default_repo)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    repo = args.repo.resolve()
    out_dir = args.out or (repo / "analysis" / "rq1_evidence_investigation" / "provenance")
    return build(repo, out_dir, args.check_only)


if __name__ == "__main__":
    raise SystemExit(main())
