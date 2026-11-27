#!/usr/bin/env python3
"""E08 - revision cycles, stopping decisions and tool-call overhead (Phase 6)."""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rq3_common as c

OUT = c.ROOT / "analysis/rq3_evidence_investigation/revision"


def tf(round_row):
    raw = round_row.get("tool_feedback")
    if isinstance(raw, dict):
        return raw
    try:
        return json.loads(str(raw).replace("'", '"'))
    except Exception:
        return {}


def main():
    protocols = {"direct": c.PHASE6_DIRECT, "agentic": c.PHASE6_AGENTIC, "hosted": c.PHASE6_HOSTED}
    hist, stops, overhead, traj = [], [], [], []
    for name, path in protocols.items():
        rows = [json.loads(l) for l in path.open()]
        by_model = defaultdict(Counter)
        for r in rows:
            rounds = r.get("rounds") or []
            n = len(rounds)
            by_model[r["model"]][n] += 1
            decision = rounds[-1].get("decision") if rounds else None
            capped = n >= 5
            # edits and warnings
            hashes = []
            compile_ok = []
            pyright_ok = []
            compile_s = pyright_s = 0.0
            for rd in rounds:
                hashes.append(c.sha(rd.get("code") or ""))
                f = tf(rd)
                compile_ok.append(bool(f.get("compile_ok")))
                pyright_ok.append(bool(f.get("pyright_ok")))
                compile_s += float(f.get("compile_seconds") or 0)
                pyright_s += float(f.get("pyright_seconds") or 0)
            changed = len(set(hashes))
            final_same = bool(hashes) and hashes[-1] == hashes[0]
            warning_gone = any(not compile_ok[i] and compile_ok[-1] for i in range(len(compile_ok))) or \
                           any(not pyright_ok[i] and pyright_ok[-1] for i in range(len(pyright_ok)))
            submitted_with_warnings = bool(rounds) and (not compile_ok[-1] or not pyright_ok[-1])
            traj.append(dict(protocol=name, model=r["model"], task_id=r["task_id"], cycles=n,
                             unique_code_versions=changed, final_equals_initial=final_same,
                             last_decision=decision, capped=capped,
                             compile_ok_last=compile_ok[-1] if compile_ok else None,
                             pyright_ok_last=pyright_ok[-1] if pyright_ok else None,
                             warning_disappeared=warning_gone,
                             submitted_with_warnings=submitted_with_warnings,
                             compile_seconds=round(compile_s, 4), pyright_seconds=round(pyright_s, 4)))
        for m, cnt in sorted(by_model.items()):
            for k in range(1, 6):
                hist.append(dict(protocol=name, model=m, cycles=k, rows=cnt.get(k, 0)))
        stops.append(dict(protocol=name, rows=len(rows),
                          capped=sum(1 for r in rows if len(r.get("rounds") or []) >= 5),
                          single_cycle=sum(1 for r in rows if len(r.get("rounds") or []) == 1),
                          last_decision_submit=sum(1 for r in rows if (r.get("rounds") or [{}])[-1].get("decision") == "submit"),
                          last_decision_revise=sum(1 for r in rows if (r.get("rounds") or [{}])[-1].get("decision") == "revise")))
        overhead.append(dict(protocol=name, rows=len(rows),
                             mean_compile_seconds=round(sum(x["compile_seconds"] for x in traj if x["protocol"] == name) / len(rows), 6),
                             mean_pyright_seconds=round(sum(x["pyright_seconds"] for x in traj if x["protocol"] == name) / len(rows), 6),
                             total_tool_seconds=round(sum(x["compile_seconds"] + x["pyright_seconds"] for x in traj if x["protocol"] == name), 2),
                             tool_calls=sum(2 * x["cycles"] for x in traj if x["protocol"] == name)))
    c.write_csv(OUT / "RQ3-cycle-histogram.csv", hist)
    c.write_csv(OUT / "RQ3-stop-decisions.csv", stops)
    c.write_csv(OUT / "RQ3-tool-call-counts.csv", overhead)
    c.write_csv(OUT / "RQ3-trajectories.csv", traj)
    print(json.dumps({"stops": stops, "overhead": overhead}, indent=1))


if __name__ == "__main__":
    main()
