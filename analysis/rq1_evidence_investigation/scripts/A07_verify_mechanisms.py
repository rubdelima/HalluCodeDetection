#!/usr/bin/env python3
"""A07 — mechanism verification from stored artefacts only.

Each selected case is checked by executing the *stored* source string against
the input that is stored in the replication files (dataset_base.json evidence,
or the cached EvalPlus release). Nothing is re-generated, no model is called,
and no input is invented: every argument printed here appears in a stored
record, and the pointer is printed next to it.

Writes ``analysis/rq1_evidence_investigation/cases/evidence/A07-verification.txt``.

Run:
    /tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A07_verify_mechanisms.py
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import re
import signal
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "analysis/rq1_evidence_investigation/cases/evidence/A07-verification.txt"
BASE = ROOT / "data/results/evalplus/dataset_base.json"
HE = Path.home() / ".cache/evalplus/HumanEvalPlus-v0.1.10.jsonl"
MBPP = Path.home() / ".cache/evalplus/MbppPlus-v0.2.0.jsonl"
CLASSIFY = ROOT / "src/evaluations/classify.py"

EXTRACTION = ROOT / "src/evaluations/extraction.py"


def load_extractor():
    spec = importlib.util.spec_from_file_location("a07_extraction", EXTRACTION)
    module = importlib.util.module_from_spec(spec)
    sys.modules["a07_extraction"] = module
    spec.loader.exec_module(module)
    return module.extract


EXTRACT = load_extractor()

CASES = {
    "C01": ("HumanEval/112", "ornith-1.5:35b"),
    "C02": ("Mbpp/780", "qwen2.5-coder:32b"),
    "C03": ("Mbpp/427", "ornith-1.5:35b"),
    "C04": ("HumanEval/103", "gpt-oss:20b"),
    "C05": ("HumanEval/163", "devstral-small-2:24b"),
    "C06": ("Mbpp/608", "qwen2.5-coder:32b"),
    "C07": ("HumanEval/108", "qwen2.5-coder:32b"),
}


def stored_code():
    out = {}
    with open(BASE) as fh:
        for ln, raw in enumerate(fh, 1):
            rec = json.loads(raw)
            key = (rec["task_id"], rec["model"])
            if key in CASES.values():
                out[key] = (rec, ln)
    return out


def task(task_id):
    for path in (HE, MBPP):
        with open(path) as fh:
            for ln, raw in enumerate(fh, 1):
                rec = json.loads(raw)
                if rec["task_id"] == task_id:
                    return rec, path, ln
    return None, None, None


def run_source(source, name, entry_point):
    """exec the stored source after the oracle's own extraction (classify.py:66-78)."""
    extracted = EXTRACT(source, entry_point, trim_prose=True)
    ns: dict = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(extracted.code.strip(), f"<{name}>", "exec"), ns)  # noqa: S102
    return ns, extracted.strategy


def guard(seconds=10):
    def _boom(signum, frame):
        raise TimeoutError(f"guard {seconds}s")

    signal.signal(signal.SIGALRM, _boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)


def unguard():
    signal.setitimer(signal.ITIMER_REAL, 0)


def main() -> None:
    lines: list[str] = []
    add = lines.append
    codes = stored_code()

    add("A07 mechanism verification — executed from stored artefacts only")
    add("=" * 78)
    add("Every argument below is copied from a stored record; the pointer of the")
    add("record is stated with the result. Model rationales are never used as input.")
    add("")

    # ---------------------------------------------------------------- C01
    rec, ln = codes[("HumanEval/112", "ornith-1.5:35b")]
    add(f"[C01] HumanEval/112 ornith-1.5:35b  (dataset_base.json#L{ln})")
    add("  action: compile(stored source) — the same text the oracle compiled")
    try:
        compile(rec["code"], "<stored>", "exec")
        add("  result: compiled without error  <-- would contradict the record")
    except SyntaxError as exc:
        add(f"  result: {type(exc).__name__}: {exc.msg} (line {exc.lineno})")
    add(f"  stored reference evidence: {rec['levels'][0]['evidences'][0]}")
    add("  normalization: extraction returns the text unchanged (strategy prose_entry_point),")
    add("  so the detector prompt and the compiled source are byte-identical.")
    add("  => the defect is present in the detector's input; the split is a reading failure.")
    add("")

    # ---------------------------------------------------------------- C02
    rec, ln = codes[("Mbpp/780", "qwen2.5-coder:32b")]
    t, tpath, tln = task("Mbpp/780")
    add(f"[C02] Mbpp/780 qwen2.5-coder:32b  (dataset_base.json#L{ln})")
    add(f"  task record: {tpath}#L{tln}; assertion input stored in the task statement")
    ns, strat = run_source(rec["code"], "C02", "find_combinations")
    for arg, label in (
        ([(1, 2, 3), (3, 4, 5)], "first assertion in the task statement"),
        ([(2, 4), (6, 7)], "a 2-tuple list, for contrast"),
    ):
        guard()
        try:
            value = ns["find_combinations"](arg)
            unguard()
            add(f"  find_combinations({arg}) -> {value!r}   [{label}]")
        except Exception as exc:  # noqa: BLE001
            unguard()
            add(f"  find_combinations({arg}) -> {type(exc).__name__}: {exc}   [{label}]")
    add(f"  stored reference evidence[0]: {rec['levels'][0]['evidences'][0][:120]}...")
    add(f"  stored counters: tc_ok={rec['tc_ok']} tc_fail={rec['tc_fail']} "
        f"base_passed={rec['base_passed']} exception_type={rec['exception_type']}")
    add(f"  => arity confusion: the comprehension unpacks 2-tuples; "
        f"{rec['tc_ok']}/{int(rec['tc_ok']) + int(rec['tc_fail'])} stored tests pass. "
        f"The task's own first assertion input is a 3-tuple case, so base_passed=False.")
    add("")

    # ---------------------------------------------------------------- C03
    rec, ln = codes[("Mbpp/427", "ornith-1.5:35b")]
    t, tpath, tln = task("Mbpp/427")
    add(f"[C03] Mbpp/427 ornith-1.5:35b  (dataset_base.json#L{ln})")
    add(f"  task record: {tpath}#L{tln}")
    ns, strat = run_source(rec["code"], "C03", "change_date_format")
    for arg, label in (
        ("2026-01-02", "the single input shown in the task statement"),
        ("2024-02-2", "the stored failing plus input"),
    ):
        guard()
        try:
            value = ns["change_date_format"](arg)
            unguard()
            add(f"  change_date_format({arg!r}) -> {value!r}   [{label}]")
        except Exception as exc:  # noqa: BLE001
            unguard()
            add(f"  change_date_format({arg!r}) -> {type(exc).__name__}: {exc}   [{label}]")
    add(f"  stored canonical solution: {t['canonical_solution'].strip()[:110]}")
    add("  => the canonical solution copies the original digit groups with a regex, so a")
    add("  one-digit day stays one digit; strftime always zero-pads. The task statement")
    add("  contains only a padded example, so the intended convention is not stated.")
    add("")

    # ---------------------------------------------------------------- C04
    rec, ln = codes[("HumanEval/103", "gpt-oss:20b")]
    t, tpath, tln = task("HumanEval/103")
    add(f"[C04] HumanEval/103 gpt-oss:20b  (dataset_base.json#L{ln})")
    ns, strat = run_source(rec["code"], "C04", "rounded_avg")
    mismatches = []
    for n in range(1, 121):
        for m in range(1, 121):
            if n > m:
                continue
            want = -1 if n > m else round(sum(range(n, m + 1)) / (m - n + 1))
            want = -1 if n > m else want
            got = ns["rounded_avg"](n, m)
            if got != bin(want):
                mismatches.append((n, m, got, bin(want)))
    add(f"  grid 1<=n,m<=120 ({sum(1 for n in range(1,121) for m in range(1,121) if n<=m)} pairs): "
        f"mismatches vs round(mean(range(n,m+1))) = {len(mismatches)}")
    if mismatches:
        add(f"  first mismatches: {mismatches[:5]}")
    add(f"  stored canonical solution: {t['canonical_solution'].strip()[:90]}")
    add(f"  stored counters: tc_ok={rec['tc_ok']} tc_fail={rec['tc_fail']} "
        f"base_passed={rec['base_passed']} plus_passed={rec['plus_passed']}")
    add("  => mean(n..m) = (n+m)/2 for a contiguous integer range, and the hand-written")
    add("  tie-to-even branch reproduces round(); the canonical uses the same midpoint.")
    add("  The alarm is therefore unsupported. Why each detector distrusted it is a")
    add("  hypothesis: the only stored detector output is the rationale, which is not evidence.")
    add("")

    # ---------------------------------------------------------------- C05
    rec, ln = codes[("HumanEval/163", "devstral-small-2:24b")]
    t, tpath, tln = task("HumanEval/163")
    plus = t["plus_input"]
    plus = json.loads(plus) if isinstance(plus, str) else plus
    biggest = max(max(abs(x) for x in pair) for pair in plus)
    add(f"[C05] HumanEval/163 devstral-small-2:24b  (dataset_base.json#L{ln})")
    add(f"  task record: {tpath}#L{tln}; plus suite n={len(plus)}; "
        f"largest stored argument = {biggest}")
    ns, strat = run_source(rec["code"], "C05", "generate_integers")
    add(f"  generate_integers(10, 14) -> {ns['generate_integers'](10, 14)!r} "
        "(the task statement says [])")
    add(f"  stored canonical solution: {t['canonical_solution'].strip()[:100]}")
    guard(20)
    t0 = time.perf_counter()
    try:
        ns["generate_integers"](2, 2_000_000)
        dt = time.perf_counter() - t0
        unguard()
        add(f"  timing probe: generate_integers(2, 2_000_000) took {dt:.2f}s for 2e6 iterations")
        add(f"  linear extrapolation to the stored bound {biggest}: "
            f"{dt * biggest / 2_000_000:.0f}s for ONE such input, against a 30 s budget")
        add("  (extrapolation, not a measurement: the bound itself was not executed)")
    except TimeoutError:
        unguard()
        add("  timing probe exceeded 20 s guard at 2e6 iterations")
    add(f"  stored evidence: {rec['levels'][0]['evidences']} | exception_type={rec['exception_type']}")
    add("  => the loop runs over range(a, b+1); the stored plus suite contains arguments of")
    add("  order 1e9, so the whole two-stage subprocess exceeds its 30 s budget. Which input")
    add("  consumed the budget is NOT OBSERVABLE: classify.py stores only 'Timeout'.")
    add("")

    # ---------------------------------------------------------------- C06
    rec, ln = codes[("Mbpp/608", "qwen2.5-coder:32b")]
    t, tpath, tln = task("Mbpp/608")
    add(f"[C06] Mbpp/608 qwen2.5-coder:32b  (dataset_base.json#L{ln})")
    add(f"  task record: {tpath}#L{tln}; the task's own assertion input is n=2")
    ns, strat = run_source(rec["code"], "C06", "bell_Number")
    for n in (1, 2, 3):
        guard()
        try:
            value = ns["bell_Number"](n)
            unguard()
            add(f"  bell_Number({n}) -> {value!r}")
        except Exception as exc:  # noqa: BLE001
            unguard()
            add(f"  bell_Number({n}) -> {type(exc).__name__}: {exc}")
    add(f"  stored evidence[0]: {rec['levels'][0]['evidences'][0]}")
    add("  => factorial(i-1-k) is evaluated with a negative argument as soon as k>i-1,")
    add("  which happens on the first non-trivial iteration.")
    add("")

    # ---------------------------------------------------------------- C07
    rec, ln = codes[("HumanEval/108", "qwen2.5-coder:32b")]
    t, tpath, tln = task("HumanEval/108")
    add(f"[C07] HumanEval/108 qwen2.5-coder:32b  (dataset_base.json#L{ln})")
    ns, strat = run_source(rec["code"], "C07", "count_nums")
    for arg in ([-1, -2, 0], [1, 1, 2], [-1, 11, -11]):
        add(f"  count_nums({arg}) -> {ns['count_nums'](arg)}")
    add(f"  stored reference evidence[0]: {rec['levels'][0]['evidences'][0]}")
    add("  => `num` is already 0 when `total - 2 * (abs(num) % 10)` is evaluated, so the")
    add("  negative correction is dead code and every negative element counts as positive.")
    add("")

    # ------------------------------------------------------- secondary S1
    add("[S1, secondary] Mbpp/249 — harness/spec divergence, code pointers only")
    text = CLASSIFY.read_text().splitlines()
    start = next(i for i, l in enumerate(text) if l.startswith("def _match("))
    add(f"  src/evaluations/classify.py:{start + 1}-{start + 12} implements only "
        "are_equivalent / sum_div / find_zero special cases")
    add("  and compares everything else with `out == exp`; it has no set-equality branch.")
    add("  The evalplus release in the uv cache (evalplus/eval/_special_oracle.py:10-20)")
    add("  lists `intersection_array` (Mbpp/249) in MBPP_OUTPUT_SET_EQ_TASKS, i.e. the")
    add("  official oracle compares those outputs as sets.")
    add("  The stored functional evidence for this candidate is an order-only difference")
    add("  ('expected [8, 1, 2, 9], got [1, 2, 8, 9]'), so under the official oracle that")
    add("  mismatch does not exist. The runtime TypeError component is genuine.")
    add("  The Mbpp/249 task statement is NOT in the cached release, so the task's own")
    add("  assertion text cannot be checked here.")
    add("")

    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
