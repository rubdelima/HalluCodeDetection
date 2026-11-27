#!/usr/bin/env python3
"""E02 - standalone validity of compilation and Pyright (Phase 5)."""
from __future__ import annotations
import json, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rq3_common as c

OUT = c.ROOT / "analysis/rq3_evidence_investigation/static"


def metrics(pairs):
    tp = sum(1 for y, p in pairs if y and p); fp = sum(1 for y, p in pairs if p and not y)
    fn = sum(1 for y, p in pairs if y and not p); tn = sum(1 for y, p in pairs if not y and not p)
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, support=tp + fn, negatives=fp + tn,
                precision=_r(tp / (tp + fp)) if tp + fp else None,
                recall=_r(tp / (tp + fn)) if tp + fn else None,
                f1=_r(2 * tp / (2 * tp + fp + fn)) if 2 * tp + fp + fn else None,
                fpr=_r(fp / (fp + tn)) if fp + tn else None,
                npv=_r(tn / (tn + fn)) if tn + fn else None)


def _r(x): return None if x is None else round(x, 6)


def main():
    rows = [json.loads(l) for l in c.PHASE5.open()]
    by = {(r["sample_id"], r["tool"]): r for r in rows}
    db = c.dataset_base()
    load_evalplus, run_tests = c.evaluation_harness()
    from src.evaluations.classify import _build_candidate_code
    ex_by_task = c.examples_by_task()
    OUT.mkdir(parents=True, exist_ok=True)
    # ---- metrics per tool and scope
    out = []
    for scope in ("test", "corpus"):
        subset = [r for r in rows if bool(r["is_test"]) == (scope == "test")]
        for tool, target in (("compile", "syntax"), ("pyright", "runtime"),
                             ("ruff", "runtime"), ("pylint", "runtime"),
                             ("semgrep", "runtime"), ("crosshair", "runtime")):
            tool_rows = [r for r in subset if r["tool"] == tool]
            pairs = [(bool(r[f"expected_{target}"]), bool(r[f"predicted_{target}"])) for r in tool_rows]
            m = metrics(pairs)
            m.update(scope=scope, tool=tool, target=target, rows=len(tool_rows),
                     status_errors=sum(1 for r in tool_rows if r["status"] != "ok"),
                     availability=round(sum(1 for r in tool_rows if r["status"] == "ok") / len(tool_rows), 6))
            out.append(m)
    c.write_csv(OUT / "RQ3-tool-metrics.csv", out)
    # ---- diagnostic mapping sample
    mapping = []
    for tool in ("compile", "pyright"):
        for r in rows:
            if r["tool"] != tool or not r["diagnostics"]:
                continue
            diags = r["diagnostics"] if isinstance(r["diagnostics"], list) else json.loads(r["diagnostics"])
            for d in diags[:3]:
                mapping.append(dict(tool=tool, sample_id=r["sample_id"], is_test=bool(r["is_test"]),
                                    status=r["status"], expected_syntax=r["expected_syntax"],
                                    expected_runtime=r["expected_runtime"],
                                    predicted_syntax=r["predicted_syntax"], predicted_runtime=r["predicted_runtime"],
                                    diagnostic=str(d)[:300], tool_version=r["tool_version"]))
            if len(mapping) > 60:
                break
        if len(mapping) > 60:
            break
    c.write_csv(OUT / "RQ3-diagnostic-mapping.csv", mapping)
    # ---- exceptions (tool status != ok)
    exc = [dict(tool=r["tool"], sample_id=r["sample_id"], task_id=r["task_id"], is_test=bool(r["is_test"]),
                status=r["status"], expected_syntax=r["expected_syntax"], expected_runtime=r["expected_runtime"])
           for r in rows if r["status"] != "ok"]
    c.write_csv(OUT / "RQ3-diagnostic-exceptions.csv", exc)
    # ---- subtype caveats on the test cohort
    subtypes = []
    test_syn = [r for r in rows if r["tool"] == "compile" and bool(r["is_test"]) and bool(r["expected_syntax"])]
    for r in test_syn:
        task, _, model = c.sample_parts(r["sample_id"])
        base = db.get((task, model))
        if not base:
            continue
        ex = ex_by_task.get(task)
        compiles = None
        if ex is not None:
            try:
                compile(_build_candidate_code(ex, base["code"]), "<c>", "exec"); compiles = True
            except SyntaxError:
                compiles = False
            except Exception:
                compiles = None
        subtypes.append(dict(sample_id=r["sample_id"], task=task, model=model,
                             predicted_syntax=r["predicted_syntax"], compiles_after_normalization=compiles,
                             exception_type=base["exception_type"], failure_stage=base["failure_stage"]))
    syn_summary = Counter((s["predicted_syntax"], s["compiles_after_normalization"]) for s in subtypes)
    # runtime subtype: timeout vs exception and Pyright recall
    rt = []
    for r in rows:
        if r["tool"] != "pyright" or not bool(r["is_test"]):
            continue
        task, _, model = c.sample_parts(r["sample_id"])
        base = db.get((task, model))
        if not base:
            continue
        rt.append(dict(sample_id=r["sample_id"], expected=base["levels"], predicted_r=bool(r["predicted_runtime"]),
                       exception_type=base["exception_type"]))
    rt_exc = [x for x in rt if x["exception_type"] not in (None, "None", "Timeout")]
    rt_to = [x for x in rt if x["exception_type"] == "Timeout"]
    def rec(items):
        pos = [i for i in items if "runtime" in i["expected"]]
        return dict(support=len(pos), detected=sum(1 for i in pos if i["predicted_r"]))
    def sub(stratum, support, detected, detail):
        return dict(stratum=stratum, support=support, detected=detected,
                    recall=(round(detected / support, 6) if support else None), detail=detail)
    e, t = rec(rt_exc), rec(rt_to)
    subtype_rows = [
        sub("syntax_expected", len(subtypes),
            sum(1 for item in subtypes if bool(item["predicted_syntax"])), str(dict(syn_summary))),
        sub("runtime_exception_expected", e["support"], e["detected"], "exception_type not Timeout"),
        sub("runtime_timeout_expected", t["support"], t["detected"], "exception_type Timeout"),
    ]
    c.write_csv(OUT / "RQ3-subtype-static.csv", subtype_rows)
    print(json.dumps({"metrics": out, "syntax_subtypes": {str(k): v for k, v in syn_summary.items()},
                      "runtime_subtypes": subtype_rows, "exceptions": len(exc)}, indent=2))


if __name__ == "__main__":
    main()
