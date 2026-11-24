"""A4.1 - Ground-truth label inventory over the frozen Phase-1 corpus.

Answers: distribution of each label, co-occurrence matrix, exception_type
profile, failure_stage profile, tc_ok/tc_fail sanity, and the timeout split.

Usage: uv run python sqj/revisao/scripts/a4_01_label_inventory.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from a4_lib import BASE, LEVELS, OUT, iter_jsonl, level_names, load_rows, pct, table  # noqa: E402


def main() -> None:
    rows = load_rows()
    n = len(rows)
    print(f"FILE            {BASE}")
    print(f"ROWS            {n}")
    print(f"MODELS          {len({r['model'] for r in rows})}")
    print(f"TASKS           {len({r.get('task_id') for r in rows})}")
    print(f"BENCHMARKS      {Counter(r['benchmark'] for r in rows)}")
    dup = Counter((r["model"], r["benchmark"], r["benchmark_id"]) for r in rows)
    print(f"DUPLICATE KEYS  {sum(v - 1 for v in dup.values() if v > 1)}")
    print(f"ROWS PER MODEL  {dict(Counter(r['model'] for r in rows))}")
    print()

    # --- label distribution -------------------------------------------------
    single = Counter()
    multi: list[frozenset[str]] = []
    label_counts = Counter()
    for r in rows:
        lv = level_names(r)
        multi.append(lv)
        label_counts.update(lv)
        single[tuple(sorted(lv))] += 1

    print("== Marginal label frequency (multilabel) ==")
    print(table(
        ["label", "rows", "share of 6193"],
        [(lab, label_counts.get(lab, 0), pct(label_counts.get(lab, 0), n)) for lab in LEVELS]
        + [("(any non-correct)", sum(1 for s in multi if s - {"correct"}), "")],
    ))
    print()

    print("== Exact label-set combinations ==")
    combo_rows = sorted(single.items(), key=lambda kv: -kv[1])
    print(table(
        ["label set", "rows", "share"],
        [(", ".join(k) or "(empty)", v, pct(v, n)) for k, v in combo_rows],
    ))
    print()

    print("== Co-occurrence matrix (rows = label present, cols = label also present) ==")
    mat = defaultdict(int)
    for s in multi:
        for a in s:
            for b in s:
                mat[(a, b)] += 1
    headers = ["present ->"] + list(LEVELS)
    body = []
    for a in LEVELS:
        body.append([a] + [mat.get((a, b), 0) for b in LEVELS])
    print(table(headers, body))
    print()

    # --- vocabularies -------------------------------------------------------
    print("== exception_type ==")
    for k, v in Counter(r.get("exception_type") for r in rows).most_common():
        print(f"  {str(k):45s} {v}")
    print()
    print("== failure_stage ==")
    for k, v in Counter(r.get("failure_stage") for r in rows).most_common():
        print(f"  {str(k):45s} {v}")
    print()
    print("== (failure_stage, exception_type) x label set ==")
    cross = Counter(
        (r.get("failure_stage"), r.get("exception_type"), tuple(sorted(level_names(r))))
        for r in rows
    )
    print(table(
        ["failure_stage", "exception_type", "label set", "rows"],
        [(str(a), str(b), ", ".join(c) or "(empty)", d) for (a, b, c), d in cross.most_common()],
    ))
    print()

    # --- tc_ok / tc_fail sanity --------------------------------------------
    print("== tc_ok / tc_fail sanity ==")
    zero_ok = sum(1 for r in rows if r["tc_ok"] == 0)
    zero_fail = sum(1 for r in rows if r["tc_fail"] == 0)
    both_zero = sum(1 for r in rows if r["tc_ok"] == 0 and r["tc_fail"] == 0)
    print(f"  tc_ok == 0            {zero_ok}")
    print(f"  tc_fail == 0          {zero_fail}  (perfect solution expected)")
    print(f"  tc_ok == tc_fail == 0 {both_zero}")
    bad = [r for r in rows if r["tc_ok"] == 0 and r["tc_fail"] == 0]
    if bad:
        print(f"  example both-zero     {bad[0]['model']} / {bad[0]['task_id']} / "
              f"{sorted(level_names(bad[0]))} / {bad[0].get('failure_stage')}")
    print()

    # --- timeout ------------------------------------------------------------
    def is_timeout(r: dict) -> bool:
        return (r.get("exception_type") or "").lower() in {"timeout", "timeouterror"} or any(
            "timeout" in str(ev).lower() for lv in r.get("levels") or [] for ev in lv.get("evidences") or []
        )

    to_rows = [r for r in rows if is_timeout(r)]
    to_labels = Counter(tuple(sorted(level_names(r))) for r in to_rows)
    print("== timeout ==")
    print(f"  rows with timeout signal        {len(to_rows)}")
    print(f"  their label sets                {dict(to_labels)}")
    print(f"  all also labelled runtime?      {all('runtime' in level_names(r) for r in to_rows)}")
    print(f"  exception_type == 'Timeout'     {sum(1 for r in rows if r.get('exception_type') == 'Timeout')}")
    print(f"  evidence contains 'Timeout'     "
          f"{sum(1 for r in rows if any('timeout' in str(e).lower() for lv in r['levels'] for e in lv['evidences']))}")
    print("  timeout rows by model/task:")
    for (m, t), c in Counter((r["model"], r.get("task_id")) for r in to_rows).most_common():
        print(f"    {m:55s} {t:20s} {c}")
    print()

    # --- what would change if timeout were its own class -------------------
    print("== counterfactual: timeout as a separate class ==")
    if to_rows:
        print(f"  runtime = {label_counts['runtime']} -> {label_counts['runtime'] - len(to_rows)} (no other labels)")
        print(f"  new class timeout = {len(to_rows)}")
        print(f"  rows whose label set becomes empty (were runtime-only): "
              f"{sum(1 for r in to_rows if level_names(r) == {'runtime'})}")
    print()

    # --- failure_stage='syntax': how many are really syntax? ---------------
    syn = [r for r in rows if r.get("failure_stage") == "syntax"]
    print("== failure_stage == 'syntax' ==")
    print(f"  rows                            {len(syn)}")
    print(f"  label sets                      {dict(Counter(tuple(sorted(level_names(r))) for r in syn))}")
    print(f"  exception_type values           {dict(Counter(r.get('exception_type') for r in syn))}")
    print()

    # --- per-model label profile -------------------------------------------
    per_model = defaultdict(Counter)
    for r in rows:
        per_model[r["model"]].update(level_names(r))
    print("== per-model label counts ==")
    models = sorted(per_model)
    print(table(
        ["model", "rows"] + list(LEVELS),
        [[m, sum(per_model[m].values()) and sum(1 for r in rows if r["model"] == m)]
         + [per_model[m].get(lab, 0) for lab in LEVELS] for m in models],
    ))

    payload = {
        "rows": n,
        "label_counts": dict(label_counts),
        "combos": {"+".join(k) if k else "": v for k, v in single.items()},
        "exception_type": dict(Counter(r.get("exception_type") for r in rows)),
        "failure_stage": dict(Counter(r.get("failure_stage") for r in rows)),
        "timeout_rows": len(to_rows),
        "syntax_stage_rows": len(syn),
    }
    (OUT / "a4_01_label_inventory.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT / 'a4_01_label_inventory.json'}")


if __name__ == "__main__":
    main()
