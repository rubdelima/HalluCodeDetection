#!/usr/bin/env python3
"""RQ2 case packet: base Gemma 4 E4B versus four specialized fine-tunes.

Reads only frozen artifacts:
  * analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv
  * data/results/evalplus/dataset_base.json
  * data/results/evalplus/evaluation_results.jsonl
  * ~/.cache/evalplus/HumanEvalPlus-v0.1.10.jsonl
  * ~/.cache/evalplus/MbppPlus-v0.2.0.jsonl

Writes only under analysis/rq2_evidence_investigation/cases/:
  * RQ2-case-registry.csv
  * evidence/RQ2-C0N.md

Decision unit: candidate, with a per-label majority of the three stored
replicas (label present when at least two of three responses contain it).
Replicas are identical repeated requests, not independent draws.

Run with /tmp/rq1-venv/bin/python. The script executes the six selected,
manually vetted candidate functions in a short-lived subprocess to record an
observed input/output trace. It makes no model or network calls.
"""
from __future__ import annotations

import ast
import csv
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import textwrap
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CASES_DIR = ROOT / "analysis/rq2_evidence_investigation/cases"
EVIDENCE_DIR = CASES_DIR / "evidence"
CANON = ROOT / "analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv"
BASE_JSONL = ROOT / "data/results/evalplus/dataset_base.json"
EVAL_JSONL = ROOT / "data/results/evalplus/evaluation_results.jsonl"
HUMANEVAL = Path.home() / ".cache/evalplus/HumanEvalPlus-v0.1.10.jsonl"
MBPP = Path.home() / ".cache/evalplus/MbppPlus-v0.2.0.jsonl"
EXTRACTION = ROOT / "src/evaluations/extraction.py"

BASE = "google/gemma-4-E4B-it"
FTS = [
    "trained/gemma-4-e4b-best",
    "trained/gemma-4-e4b-weighted-macro-f1-best",
    "trained/gemma-4-e4b-balanced-macro-f1-best",
    "trained/gemma-4-e4b-balanced-accuracy-retrained",
]
MODELS = [BASE, *FTS]
SHORT = {
    BASE: "base",
    FTS[0]: "best",
    FTS[1]: "weighted-mf1",
    FTS[2]: "balanced-mf1",
    FTS[3]: "balanced-acc",
}
LABELS = ("syntax", "runtime", "functional", "correct")
ERRORS = frozenset(("syntax", "runtime", "functional"))

# Selection is fixed after the eligibility scan. The script re-checks that
# every selected candidate still satisfies its stratum definition.
SELECTED = [
    {
        "case_id": "RQ2-C01",
        "stratum": "A",
        "candidate_key": "Mbpp/238:0bcd7ba1b895274c3f84dbfde284b410a6d004ce:qwen2.5-coder:7b",
        "quote_ft": FTS[0],
        "mechanism": (
            "The base labels a complete, fenced function as syntax; the code compiles "
            "and returns int(n*(n+1)/2), and all stored tests pass. "
            "All four fine-tunes return correct."
        ),
        "status": (
            "Observed: label change, compilation and 105/0 tests. The base rationale "
            "(Python 2 division) is not a verified explanation."
        ),
        "reason": (
            "Clean syntax false alarm on a complete function, corrected by all four "
            "fine-tunes; task and generator differ from C02."
        ),
    },
    {
        "case_id": "RQ2-C02",
        "stratum": "A",
        "candidate_key": "Mbpp/592:ac4512c89191c978f98974ab74f65bd76fc35f27:qwen3-coder:30b",
        "quote_ft": FTS[0],
        "mechanism": (
            "The base labels a correct binomial-coefficient sum as functional. The code "
            "returns 15, 56 and 1 on the three stored base inputs, matching the assertions; "
            "all four fine-tunes return correct."
        ),
        "status": (
            "Observed: label change and passing outputs. The base rationale is a "
            "speculation about the intended identity and is not a verified defect."
        ),
        "reason": (
            "Functional false alarm on code with three verifiable outputs and all four "
            "fine-tunes corrected; contrasts with the syntax alarm in C01."
        ),
    },
    {
        "case_id": "RQ2-C03",
        "stratum": "B",
        "candidate_key": "Mbpp/794:6f7b64a4c076e6bfc3ea5704b4fc927912fa8460:glm-4.7-flash:latest",
        "quote_ft": FTS[0],
        "mechanism": (
            "The pattern a.*b is not anchored to the end of the string, so strings ending "
            "in c return True. The base returns correct; best and weighted-mf1 return "
            "functional, matching the reference label."
        ),
        "status": (
            "Observed: regex defect reproduced on the stored failing input. Why the base "
            "missed it is a hypothesis."
        ),
        "reason": (
            "One of 13 eligible cases; has a directly observable anchor defect and two "
            "fine-tunes whose alert matches the reference functional label."
        ),
        "note": (
            "The stored [plus] input=[''] evidence reports got True, but the local trace "
            "returns False. In the Phase-1 harness, text_starta_endb is in "
            "_OUTPUT_NOT_NONE_TASKS, so the harness applies out = out is not None, which "
            "turns a returned False into True. That evidence line is a harness artifact. "
            "The functional label still rests on the two base inputs ['aabAbbbc'] and "
            "['accddbbjjj'], where the candidate returns True and the canonical solution "
            "returns None."
        ),
    },
    {
        "case_id": "RQ2-C04",
        "stratum": "C",
        "candidate_key": "HumanEval/35:8bf3a32c06e29106e4a7057cfa29179c9ec082b6:qwen2.5-coder:7b",
        "quote_ft": FTS[1],
        "mechanism": (
            "One fine-tune labels return max(l) as runtime because max raises on an empty "
            "list. No stored test uses an empty list; the base and three fine-tunes return "
            "correct."
        ),
        "status": (
            "Observed: label change and 940/0 tests. The empty-list scenario is a "
            "hypothesis about untested input, not a stored failure."
        ),
        "reason": (
            "Regression isolated to one fine-tune with a stored rationale tied to an "
            "untested empty-list input."
        ),
    },
    {
        "case_id": "RQ2-C05",
        "stratum": "D",
        "candidate_key": "Mbpp/391:1489fbc1179dc927037a283574f724a6a448a4e5:devstral-small-2:24b",
        "quote_ft": FTS[0],
        "mechanism": (
            "The code indexes all three lists up to len(l1), so unequal list lengths raise "
            "IndexError. The base returns runtime; all four fine-tunes return correct."
        ),
        "status": (
            "Observed: IndexError reproduced on the first stored failing input. Why all "
            "four fine-tunes cleared it is a hypothesis."
        ),
        "reason": (
            "Clear runtime regression: the base matches the reference runtime label and "
            "all four fine-tunes clear a reproducible IndexError; task and generator "
            "differ from C06."
        ),
    },
    {
        "case_id": "RQ2-C06",
        "stratum": "E",
        "candidate_key": "Mbpp/227:28d168a444fde68bfbc04efb3152e5344f9a92be:qwen2.5-coder:32b",
        "quote_ft": FTS[0],
        "mechanism": (
            "The code calls math.min, which does not exist, and raises AttributeError on "
            "every stored input. The reference is runtime; the base returns functional and "
            "all four fine-tunes return correct, so no detector names runtime."
        ),
        "status": (
            "Observed: AttributeError reproduced. Why every detector missed the runtime "
            "label is a hypothesis."
        ),
        "reason": (
            "No detector names runtime; the deterministic AttributeError makes the shared "
            "blind spot directly observable."
        ),
    },
]

CHILD = r"""
import json, sys
payload = json.load(sys.stdin)
ns = {}
exec(compile(payload["code"], "<oracle>", "exec"), ns)
fn = ns[payload["entry"]]
out = []
for inp in payload["inputs"]:
    try:
        value = fn(*inp)
        out.append({"input": inp, "result": repr(value)[:200], "exception": None})
    except Exception as exc:
        out.append({"input": inp, "result": None,
                    "exception": f"{type(exc).__name__}: {exc}"[:200]})
print(json.dumps(out))
"""

INPUT_RE = re.compile(r"input=(\[.*?\])(?:: expected|\))")


def label_set(text: str) -> frozenset[str]:
    return frozenset(part for part in (text or "").split("|") if part)


def majority(values: list[frozenset[str]]) -> frozenset[str]:
    """Per-label majority: include a label when at least two replicas have it."""
    return frozenset(
        label for label in LABELS
        if sum(1 for value in values if label in value) >= 2
    )


def fmt_labels(value: frozenset[str] | None) -> str:
    if value is None:
        return "MISSING"
    if not value:
        return "{}"
    return "{" + ",".join(sorted(value)) + "}"


def load_canonical():
    grouped: dict[str, dict[str, list[frozenset[str]]]] = defaultdict(lambda: defaultdict(list))
    reference: dict[str, frozenset[str]] = {}
    replicas: dict[str, set[int]] = defaultdict(set)
    with CANON.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            model = row["detector_model"]
            if model not in MODELS:
                continue
            candidate = row["candidate_key"]
            grouped[model][candidate].append(label_set(row["predicted_labels"]))
            reference[candidate] = label_set(row["expected_labels"])
            replicas[candidate].add(int(row["sample_index"]))
    predictions = {
        model: {candidate: majority(values) for candidate, values in by_candidate.items()}
        for model, by_candidate in grouped.items()
    }
    ordered = {candidate: sorted(values) for candidate, values in replicas.items()}
    return grouped, predictions, reference, ordered


def load_base_records() -> dict[str, dict]:
    records: dict[str, dict] = {}
    with BASE_JSONL.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            sha = hashlib.sha1(record["code"].encode("utf-8")).hexdigest()
            key = f"{record['task_id']}:{sha}:{record['model']}"
            records[key] = record
    return records


def load_tasks() -> dict[str, dict]:
    tasks: dict[str, dict] = {}
    for path in (HUMANEVAL, MBPP):
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                record = json.loads(line)
                tasks[record["task_id"]] = record
    return tasks


def load_extractor():
    spec = importlib.util.spec_from_file_location("rq2_extraction", EXTRACTION)
    module = importlib.util.module_from_spec(spec)
    sys.modules["rq2_extraction"] = module
    spec.loader.exec_module(module)
    return module


def has_entry_point(code: str, entry: str) -> bool:
    return re.search(
        rf"^\s*def\s+{re.escape(entry)}\s*\(", code, re.MULTILINE
    ) is not None


def normalize_body(code: str) -> str:
    lines = code.splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines:
        return "pass"
    dedented = textwrap.dedent("\n".join(lines))
    return "\n".join(
        ("    " + line) if line.strip() else "" for line in dedented.splitlines()
    )


def build_oracle(record: dict, task: dict, extractor) -> dict:
    completion = task["task_id"].startswith("HumanEval")
    entry = task["entry_point"]
    extracted = extractor.extract(
        record["code"], entry, trim_prose=not completion
    )
    cleaned = extracted.code.strip()
    if has_entry_point(cleaned, entry):
        oracle = cleaned
        mode = "full function from extracted code"
    elif completion:
        oracle = task["prompt"].rstrip() + "\n" + normalize_body(extracted.code)
        mode = "completion body wrapped in the task prompt"
    elif task.get("function_signature"):
        oracle = task["function_signature"] + "\n" + textwrap.indent(cleaned, "    ")
        mode = "body wrapped in the stored signature"
    else:
        oracle = cleaned
        mode = "extracted code used as is"
    compiles = True
    compile_error = None
    try:
        compile(oracle, "<oracle>", "exec")
    except SyntaxError as exc:
        compiles = False
        compile_error = f"{exc.msg} (line {exc.lineno})"
    return {
        "oracle": oracle,
        "mode": mode,
        "strategy": extracted.strategy,
        "had_preamble": extracted.had_preamble,
        "had_trailing_prose": extracted.had_trailing_prose,
        "changed": cleaned != record["code"].strip(),
        "raw_fence": "```" in record["code"],
        "compiles": compiles,
        "compile_error": compile_error,
    }


def stored_inputs(record: dict) -> list[list]:
    inputs: list[list] = []
    for level in record["levels"]:
        for evidence in level["evidences"]:
            match = INPUT_RE.search(evidence)
            if not match:
                continue
            try:
                value = ast.literal_eval(match.group(1))
            except (ValueError, SyntaxError):
                continue
            if isinstance(value, (list, tuple)) and list(value) not in inputs:
                inputs.append(list(value))
    return inputs


def run_trace(oracle: str, entry: str, inputs: list[list]) -> list[dict]:
    if not inputs:
        return []
    payload = json.dumps({"code": oracle, "entry": entry, "inputs": inputs[:3]})
    try:
        proc = subprocess.run(
            [sys.executable, "-c", CHILD],
            input=payload,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return [{"input": item, "result": None, "exception": "Timeout"} for item in inputs[:3]]
    if proc.returncode != 0 or not proc.stdout.strip():
        return [{"input": item, "result": None,
                 "exception": (proc.stderr or "trace failed").strip()[:200]}
                for item in inputs[:3]]
    return json.loads(proc.stdout)


def eligible(predictions, reference) -> dict[str, list[str]]:
    def alert(value: frozenset[str]) -> bool:
        return bool(value & ERRORS)

    candidates = sorted(reference)
    strata = {name: [] for name in "ABCDE"}
    for candidate in candidates:
        ref = reference[candidate]
        base = predictions[BASE][candidate]
        fine = [predictions[model][candidate] for model in FTS]
        if ref == frozenset({"correct"}) and alert(base):
            if sum(1 for value in fine if value == frozenset({"correct"})) >= 2:
                strata["A"].append(candidate)
        if alert(ref) and not alert(base) and any(alert(value) for value in fine):
            strata["B"].append(candidate)
        if ref == frozenset({"correct"}) and base == frozenset({"correct"}):
            if any(alert(value) for value in fine):
                strata["C"].append(candidate)
        if alert(ref) and alert(base):
            if any(value == frozenset({"correct"}) for value in fine):
                strata["D"].append(candidate)
        if "runtime" in ref:
            if all("runtime" not in predictions[model][candidate] for model in MODELS):
                strata["E"].append(candidate)
    return strata


def load_eval_rows(needed: set[tuple[str, int]]) -> dict[tuple[str, int], tuple[int, dict]]:
    rows: dict[tuple[str, int], tuple[int, dict]] = {}
    with EVAL_JSONL.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            record = json.loads(line)
            key = (record["model_id"], record["sample_index"])
            if key in needed:
                rows[key] = (line_number, record)
    return rows


def evidence_for(record: dict, limit: int = 4) -> list[str]:
    values: list[str] = []
    for level in record["levels"]:
        for evidence in level["evidences"]:
            values.append(f"[{level['level_name']}] {evidence}")
    return values[:limit]


def raw_block(text: str | None) -> str:
    if not text:
        return "NOT OBSERVABLE FROM AVAILABLE RECORDS"
    return "````text\n" + text.strip() + "\n````"


def excerpt(oracle_code: str, task_id: str) -> str:
    if task_id == "Mbpp/592":
        lines = oracle_code.splitlines()
        start = next(
            (index for index, line in enumerate(lines) if line.startswith("def sum_Of_product")),
            0,
        )
        return "\n".join(lines[start:])
    return oracle_code


def write_evidence(case: dict, details: dict) -> str:
    path = EVIDENCE_DIR / f"{case['case_id']}.md"
    name = case["case_id"]
    lines: list[str] = []
    add = lines.append
    add(f"# {name} evidence trace")
    add("")
    add(f"- Stratum: {case['stratum']}")
    add(f"- Task: {details['task_id']}")
    add(f"- Generator: {details['generator']}")
    add(f"- Candidate key: `{case['candidate_key']}`")
    add(f"- Stored replicas (sample_index): {', '.join(str(i) for i in details['replicas'])}")
    add(f"- Reference labels: {fmt_labels(details['reference'])}")
    add(
        "- Stored oracle outcome: "
        f"base_passed={details['record']['base_passed']}, "
        f"plus_passed={details['record']['plus_passed']}, "
        f"exception_type={details['record']['exception_type']}, "
        f"failure_stage={details['record']['failure_stage']}"
    )
    add("")
    add("## Detector decisions")
    add("")
    add("| detector | replica 1 | replica 2 | replica 3 | majority |")
    add("|---|---|---|---|---|")
    for model in MODELS:
        values = details["grouped"][model][case["candidate_key"]]
        add(
            f"| {SHORT[model]} | "
            + " | ".join(fmt_labels(value) for value in values)
            + f" | {fmt_labels(details['predictions'][model][case['candidate_key']])} |"
        )
    add("")
    add("## Stored reference evidence")
    if details["evidence"]:
        for item in details["evidence"]:
            add(f"- `{item}`")
    else:
        add("- None. The candidate passed all stored EvalPlus tests.")
    add("")
    add("## Code and oracle normalization")
    add("")
    add(
        f"- Raw length: {len(details['record']['code'])} characters; "
        f"Markdown fence: {'yes' if details['oracle']['raw_fence'] else 'no'}; "
        f"extraction strategy: {details['oracle']['strategy']}."
    )
    add(
        f"- Oracle path: {details['oracle']['mode']}; extracted code differs from raw: "
        f"{'yes' if details['oracle']['changed'] else 'no'}; compiles: "
        f"{'yes' if details['oracle']['compiles'] else 'no (' + str(details['oracle']['compile_error']) + ')'}."
    )
    add("")
    add("Excerpt of the oracle-normalized code:")
    add("")
    add("````python")
    add(excerpt(details["oracle"]["oracle"], details["task_id"]))
    add("````")
    add("")
    add("## Observed trace")
    add("")
    add(
        "The oracle-normalized function was called in a local subprocess on up to three "
        "stored failing inputs, or on stored base inputs when no failing input is stored. "
        "No model or network call is involved."
    )
    add("")
    add("| input | result | exception |")
    add("|---|---|---|")
    for item in details["trace"]:
        result = item["result"] if item["result"] is not None else ""
        exception = item["exception"] or ""
        add(f"| `{item['input']}` | `{result}` | `{exception}` |")
    if not details["trace"]:
        add("| NOT OBSERVABLE FROM AVAILABLE RECORDS | | |")
    add("")
    add("## Raw responses")
    add("")
    add(
        f"Base, `{EVAL_JSONL.relative_to(ROOT)}` line {details['base_line']}, "
        f"sample_index {details['replicas'][0]}:"
    )
    add("")
    add(raw_block(details["base_raw"]))
    add("")
    add(
        f"Fine-tune `{SHORT[case['quote_ft']]}`, `{EVAL_JSONL.relative_to(ROOT)}` "
        f"line {details['ft_line']}, sample_index {details['replicas'][0]}:"
    )
    add("")
    add(raw_block(details["ft_raw"]))
    add("")
    if case.get("note"):
        add("## Verification note")
        add("")
        add(case["note"])
        add("")
    add("## Mechanism and status")
    add("")
    add(case["mechanism"])
    add("")
    add(case["status"])
    add("")
    add(
        "The quoted rationales are model output. They are not treated as verified "
        "explanations of the code or of the decision."
    )
    add("")
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path.relative_to(ROOT))


def main() -> int:
    grouped, predictions, reference, replicas = load_canonical()
    records = load_base_records()
    tasks = load_tasks()
    extractor = load_extractor()
    strata = eligible(predictions, reference)
    counts = {name: len(values) for name, values in strata.items()}

    # Validate selected cases against stratum definitions.
    selected_by_stratum = Counter(case["stratum"] for case in SELECTED)
    for case in SELECTED:
        if case["candidate_key"] not in strata[case["stratum"]]:
            raise SystemExit(
                f"{case['case_id']} no longer satisfies stratum {case['stratum']}"
            )
        if case["candidate_key"] not in records:
            raise SystemExit(f"{case['case_id']} missing from dataset_base.json")

    needed: set[tuple[str, int]] = set()
    for case in SELECTED:
        for model in (BASE, case["quote_ft"]):
            for index in replicas[case["candidate_key"]]:
                needed.add((model, index))
    eval_rows = load_eval_rows(needed)

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    registry_rows = []
    summaries = []
    for case in SELECTED:
        candidate = case["candidate_key"]
        task_id, _, generator = candidate.split(":", 2)
        record = records[candidate]
        task = tasks[task_id]
        oracle = build_oracle(record, task, extractor)
        failing = stored_inputs(record)
        base_inputs = [list(item) for item in task.get("base_input", [])[:3]]
        trace_inputs = []
        for item in failing + base_inputs:
            if item not in trace_inputs:
                trace_inputs.append(item)
        trace = run_trace(oracle["oracle"], task["entry_point"], trace_inputs)

        base_line, base_row = eval_rows[(BASE, replicas[candidate][0])]
        ft_line, ft_row = eval_rows[(case["quote_ft"], replicas[candidate][0])]
        if base_row["predicted_levels"] != sorted(
            grouped[BASE][candidate][0]
        ):
            raise SystemExit(f"base row mismatch for {candidate}")
        if ft_row["predicted_levels"] != sorted(
            grouped[case["quote_ft"]][candidate][0]
        ):
            raise SystemExit(f"fine-tune row mismatch for {candidate}")

        evidence = evidence_for(record)
        if not evidence:
            reference_evidence = (
                "No failing input stored. base_passed=true, plus_passed=true; "
                "all stored EvalPlus tests passed."
            )
        else:
            shown = evidence[:2]
            reference_evidence = " || ".join(shown)
            if case.get("note"):
                reference_evidence += (
                    " || further stored lines include a harness artifact; "
                    "see evidence file"
                )
        base_pred = fmt_labels(predictions[BASE][candidate])
        fine_pred = "; ".join(
            f"{SHORT[model]}={fmt_labels(predictions[model][candidate])}"
            for model in FTS
        )
        details = {
            "task_id": task_id,
            "generator": generator,
            "replicas": replicas[candidate],
            "reference": reference[candidate],
            "record": record,
            "grouped": grouped,
            "predictions": predictions,
            "evidence": evidence,
            "oracle": oracle,
            "trace": trace,
            "base_line": base_line,
            "base_raw": base_row["judge_response"].get("raw_response"),
            "ft_line": ft_line,
            "ft_raw": ft_row["judge_response"].get("raw_response"),
        }
        evidence_path = write_evidence(case, details)
        registry_rows.append(
            {
                "case_id": case["case_id"],
                "stratum": case["stratum"],
                "task_id": task_id,
                "candidate_key": candidate,
                "generator_model": generator,
                "reference_labels": "|".join(sorted(reference[candidate])),
                "reference_evidence": reference_evidence.replace("\n", " "),
                "base_prediction": base_pred,
                "fine_tuned_predictions": fine_pred,
                "mechanism": case["mechanism"],
                "explanation_status": case["status"],
                "eligible_count": counts[case["stratum"]],
                "selection_reason": case["reason"],
                "evidence_path": evidence_path,
            }
        )
        summaries.append(
            f"{case['case_id']} {case['stratum']} {task_id} {generator} "
            f"base={base_pred} ft={fine_pred} "
            f"oracle_compiles={oracle['compiles']} trace={len(trace)}"
        )

    registry_path = CASES_DIR / "RQ2-case-registry.csv"
    with registry_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(registry_rows[0].keys()), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(registry_rows)

    print("eligible counts:", counts)
    print("total candidates:", len(reference))
    print("selected per stratum:", dict(selected_by_stratum))
    for line in summaries:
        print(line)
    print("wrote", registry_path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
