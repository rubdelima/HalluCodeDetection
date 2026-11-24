"""Shared helpers for audit A1: provenance of the `syntax` label.

Read-only with respect to the repository: opens data/results/... and writes
only inside sqj/revisao/output/.

Run from the repository root:
    uv run python sqj/revisao/scripts/a1_01_census.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DATASET = ROOT / "data/results/evalplus/dataset_base.json"
OUT = ROOT / "sqj/revisao/output"
OUT.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------------------------------
# loading
# --------------------------------------------------------------------------
def load_rows(path: Path = DATASET) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def load_examples() -> dict[tuple[str, int], Any]:
    from src.dataset.load import load_all_examples

    return load_all_examples(["humaneval", "mbpp"])


def load_split() -> dict[str, list[dict[str, Any]]]:
    """The deterministic task-disjoint split used by phases 4/5."""
    from src.constants import HalluCodeDetectionConfig
    from src.dataset.judge_dataset import load_hallucination_dataset

    config = HalluCodeDetectionConfig(str(ROOT / "config_phase3_balanced.yaml"))
    return load_hallucination_dataset(config, correct_size=1.0)


def load_test_task_ids() -> set[str]:
    return {str(row["task_id"]) for row in load_split()["test"]}


# --------------------------------------------------------------------------
# labels / levels
# --------------------------------------------------------------------------
def level_names(row: dict[str, Any]) -> set[str]:
    return {lv["level_name"] for lv in row["levels"]}


def has_label(row: dict[str, Any], name: str) -> bool:
    return name in level_names(row)


# --------------------------------------------------------------------------
# compilation
# --------------------------------------------------------------------------
def compile_status(source: str) -> dict[str, Any]:
    """compile() exactly as src/static_analysis/tools.py::run_compile does."""
    try:
        compile(source, "<audit>", "exec")
        return {"ok": True, "type": None, "msg": None, "lineno": None, "line": None}
    except SyntaxError as exc:
        return {
            "ok": False,
            "type": type(exc).__name__,
            "msg": exc.msg,
            "lineno": exc.lineno,
            "line": (exc.text or "").rstrip("\n"),
        }
    except Exception as exc:  # UnicodeError, ValueError, RecursionError, ...
        return {
            "ok": False,
            "type": type(exc).__name__,
            "msg": str(exc),
            "lineno": None,
            "line": None,
        }


def first_indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def indent_profile(code: str) -> dict[str, Any]:
    lines = [ln for ln in code.splitlines() if ln.strip()]
    if not lines:
        return {"n_lines": 0, "min_indent": None, "first_indent": None, "rest_min": None}
    rest = [first_indent(ln) for ln in lines[1:]]
    return {
        "n_lines": len(lines),
        "min_indent": min(first_indent(ln) for ln in lines),
        "first_indent": first_indent(lines[0]),
        "rest_min": min(rest) if rest else None,
    }


# --------------------------------------------------------------------------
# alternative extractions (counterfactuals)
# --------------------------------------------------------------------------
_FENCE = re.compile(r"^\s*```")


def extract_fenced_blocks(code: str) -> tuple[str, list[str]]:
    """Return (text of all fenced blocks joined, list of preamble lines).

    If the output has no fence at all, returns (code, []).
    """
    if "```" not in code:
        return code, []
    blocks: list[str] = []
    current: list[str] = []
    inside = False
    preamble: list[str] = []
    for line in code.splitlines():
        if _FENCE.match(line):
            if inside:
                blocks.append("\n".join(current))
                current = []
            inside = not inside
            continue
        if inside:
            current.append(line)
        elif not blocks:
            preamble.append(line)
    if inside and current:
        blocks.append("\n".join(current))
    if not blocks:
        return code, []
    return "\n\n".join(blocks), preamble


def restore_dedented_first_line(code: str) -> str:
    """Counterfactual repair for the 'first line lost its indent' pattern.

    Act only when the first non-blank line is at column 0 while every other
    non-blank line is indented: prepend exactly the minimum indent of the
    remaining lines to that first line, leaving the rest untouched.
    """
    lines = code.splitlines()
    idx = next((i for i, ln in enumerate(lines) if ln.strip()), None)
    if idx is None:
        return code
    rest = [first_indent(ln) for ln in lines[idx + 1 :] if ln.strip()]
    if first_indent(lines[idx]) == 0 and rest and min(rest) > 0:
        lines[idx] = " " * min(rest) + lines[idx]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# content flags
# --------------------------------------------------------------------------
_PROSE_PATTERNS = [
    r"\bhere(?:'s| is) (?:the|a|my)\b",
    r"\bthis (?:code|function|implementation|solution)\b",
    r"\bexplanation\b",
    r"\bthe function (?:takes|returns|should)\b",
    r"\bstep \d\b",
    r"\balgorithm\b",
    r"\bpseudocode\b",
    r"\bnote:\s",
    r"\bexample usage\b",
    r"\boutput:\s*$",
    r"\binput:\s",
    r"\bwe (?:can|need|use)\b",
    r"\bfirst,|\bsecond,|\bfinally,",
    r"^\s*(?:sure|okay|certainly)\b",
]
_PROSE_RE = re.compile("|".join(_PROSE_PATTERNS), re.IGNORECASE)


def prose_lines(source: str) -> list[str]:
    """Lines that look like natural-language explanation rather than code."""
    hits = []
    for line in source.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if _FENCE.match(line) or stripped in {"```"}:
            hits.append(line)
            continue
        if _PROSE_RE.search(stripped):
            # ignore matches inside a quoted string literal
            if stripped.count('"') + stripped.count("'") >= 2:
                continue
            hits.append(line)
    return hits


def count_entry_point_defs(code: str, entry_point: str) -> int:
    return len(re.findall(rf"^\s*def\s+{re.escape(entry_point)}\s*\(", code, re.MULTILINE))


def count_defs(code: str) -> int:
    return len(re.findall(r"^\s*def\s+\w+\s*\(", code, re.MULTILINE))


def fence_layout(code: str) -> str:
    """Classify where markdown fences sit relative to the first non-blank line."""
    if "```" not in code:
        return "none"
    lines = [ln for ln in code.splitlines()]
    first_nonblank = next((i for i, ln in enumerate(lines) if ln.strip()), None)
    if first_nonblank is not None and _FENCE.match(lines[first_nonblank]):
        return "fence_first"
    return "prose_before_fence"


# --------------------------------------------------------------------------
# reconstruction (project functions, no re-implementation)
# --------------------------------------------------------------------------
def reconstruct(example: Any, code: str) -> str:
    from src.evaluations.classify import build_candidate_code

    return build_candidate_code(example, code)


def dedent_block(code: str) -> str:
    import textwrap

    return textwrap.dedent(code)


def decode_escaped_newlines(code: str) -> str:
    """Turn literal backslash-n / backslash-t sequences into real whitespace.

    Only applied as an explicit counterfactual: it would corrupt legitimate
    string literals that contain '\\n', so the current pipeline must not do it
    blindly.
    """
    return code.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\\t", "\t")


def last_entry_point_block(code: str, entry_point: str) -> str:
    matches = list(re.finditer(rf"^\s*def\s+{re.escape(entry_point)}\s*\(", code, re.MULTILINE))
    if not matches:
        return code
    return code[matches[-1].start():]


REPAIR_LEVELS = (
    "L0_current",
    "L1_defenced",
    "L2_first_line_indent",
    "L3_uniform_dedent",
    "L4_escaped_newlines",
    "L5_last_entry_block",
)


def repair_ladder(example: Any, code: str) -> dict[str, Any]:
    """Apply the packaging repairs in order and report the first that compiles.

    L0 is exactly what the project does today. Each later level adds one
    deterministic packaging repair. The level that first compiles is the
    minimal repair needed for that record.
    """
    de_fenced, preamble = extract_fenced_blocks(code)
    sources: dict[str, str] = {}
    sources["L0_current"] = reconstruct(example, code)
    sources["L1_defenced"] = reconstruct(example, de_fenced)
    sources["L2_first_line_indent"] = reconstruct(example, restore_dedented_first_line(de_fenced))
    sources["L3_uniform_dedent"] = reconstruct(example, dedent_block(de_fenced))
    sources["L4_escaped_newlines"] = reconstruct(example, decode_escaped_newlines(de_fenced))
    sources["L5_last_entry_block"] = reconstruct(example, last_entry_point_block(de_fenced, example.entry_point))

    status = {name: compile_status(src) for name, src in sources.items()}
    minimal = next((name for name in REPAIR_LEVELS if status[name]["ok"]), None)
    return {
        "sources": sources,
        "status": status,
        "minimal_repair": minimal,
        "fence_layout": fence_layout(code),
        "preamble_len": len(preamble),
    }


def variants(example: Any, row: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """All extraction x compilation counterfactuals for one record."""
    raw = row["code"]
    de_fenced, preamble = extract_fenced_blocks(raw)
    out: dict[str, dict[str, Any]] = {}

    raw_status = compile_status(raw)
    out["raw_literal"] = {"source": raw, **raw_status}

    out["raw_defenced"] = {"source": de_fenced, **compile_status(de_fenced)}

    rec = reconstruct(example, raw)
    out["reconstructed"] = {"source": rec, **compile_status(rec)}

    rec_defenced = reconstruct(example, de_fenced)
    out["reconstructed_defenced"] = {"source": rec_defenced, **compile_status(rec_defenced)}

    repaired_raw = restore_dedented_first_line(de_fenced)
    rec_repaired = reconstruct(example, repaired_raw)
    out["reconstructed_repaired"] = {"source": rec_repaired, **compile_status(rec_repaired)}

    # reference extractor from the EvalPlus package itself
    try:
        from evalplus.sanitize import sanitize

        sanitized = sanitize(raw, example.entry_point)
    except Exception as exc:  # pragma: no cover - defensive
        sanitized = ""
        out["evalplus_sanitize_error"] = {"source": "", "ok": False, "type": type(exc).__name__, "msg": str(exc), "lineno": None, "line": None}
    out["evalplus_sanitize"] = {
        "source": sanitized,
        "empty": not sanitized.strip(),
        **compile_status(sanitized),
    }
    return out


def write_json(name: str, payload: Any) -> Path:
    path = OUT / name
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path
