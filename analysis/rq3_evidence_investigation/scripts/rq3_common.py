"""Shared helpers for the RQ3 evidence investigation (read-only on the repository)."""
from __future__ import annotations
import hashlib
import json
import sys
import types
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data/results/evalplus"
LEVELS = ("syntax", "runtime", "functional", "correct")
PHASE5 = DATA / "phase5/static_analysis_results.jsonl"
PHASE7_LOCAL = DATA / "phase7_local_tools/classification_with_tools.jsonl"
PHASE7_HOSTED = DATA / "phase7/classification_with_tools.jsonl"
PHASE6_DIRECT = DATA / "phase6_local_tools_legacy_direct/generation_with_tools.jsonl"
PHASE6_AGENTIC = DATA / "phase6_local_agentic/generation_with_tools.jsonl"
PHASE6_HOSTED = DATA / "phase6/generation_with_tools.jsonl"
PHASE4 = DATA / "evaluation_results.jsonl"
DATASET_BASE = DATA / "dataset_base.json"
SPLIT_DUMP = ROOT / "sqj/revisao/a4_split_dump.json"


def labels(raw) -> tuple[str, ...]:
    if isinstance(raw, str):
        try:
            raw = json.loads(raw.replace("'", '"'))
        except Exception:
            raw = []
    if not isinstance(raw, list):
        return ()
    out = []
    for item in raw:
        out.append(item.get("level_name") if isinstance(item, dict) else str(item))
    return tuple(sorted({x for x in out if x in LEVELS}))


def pipe_labels(raw) -> tuple[str, ...]:
    """Parse canonical pipe-joined label strings or lists."""
    if raw is None:
        return ()
    if isinstance(raw, (list, tuple)):
        return tuple(sorted(x for x in raw if x in LEVELS))
    text = str(raw).strip()
    if text.startswith("["):
        return labels(text)
    return tuple(sorted(x for x in text.split("|") if x in LEVELS))


def alert(lbl) -> bool:
    return any(x in lbl for x in ("syntax", "runtime", "functional"))


def sha(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def dataset_base() -> dict[tuple[str, str], dict]:
    """(task_id, model) -> base row with code and labels."""
    out = {}
    for line in DATASET_BASE.open():
        r = json.loads(line)
        out[(r["task_id"], r["model"])] = {
            "code": r["code"], "levels": labels(r["levels"]),
            "sha": sha(r["code"]),
            "exception_type": r.get("exception_type"),
            "failure_stage": r.get("failure_stage"),
            "base_passed": r.get("base_passed"), "plus_passed": r.get("plus_passed"),
            "evidences": (r["levels"][0]["evidences"] if r.get("levels") else []),
        }
    return out


def sample_parts(sample_id: str) -> tuple[str, str, str]:
    """benchmark:benchmark_id:model -> (task_id, benchmark, model)."""
    bench, bid, model = sample_id.split(":", 2)
    canonical = "HumanEval" if bench.lower() == "humaneval" else "Mbpp"
    return f"{canonical}/{bid}", bench, model


def candidate_key(task_id: str, model: str, code: str) -> str:
    return f"{task_id}:{sha(code)}:{model}"


def majority(values):
    top = Counter(values).most_common()
    if len(top) > 1 and top[0][1] == top[1][1]:
        return None
    return top[0][0]


def _install_stub() -> None:
    if "src.evaluations.run" in sys.modules:
        return
    stub = types.ModuleType("src.evaluations.run")
    stub.evaluate_model = lambda *a, **k: None
    stub.evaluate_models = lambda *a, **k: None
    sys.modules["src.evaluations.run"] = stub


def evaluation_harness():
    """Return (load_evalplus, run_evalplus_tests) without importing torch."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    _install_stub()
    from src.dataset.load import load_evalplus
    from src.evaluations.classify import run_evalplus_tests
    return load_evalplus, run_evalplus_tests


def examples_by_task() -> dict[str, object]:
    load_evalplus, _ = evaluation_harness()
    out = {}
    for bench in ("humaneval", "mbpp"):
        for ex in load_evalplus(bench):
            out[ex.task_id] = ex
    return out


def write_csv(path: Path, rows: list[dict], fields: list[str] | None = None) -> None:
    import csv
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = fields or list(rows[0])
    with path.open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
