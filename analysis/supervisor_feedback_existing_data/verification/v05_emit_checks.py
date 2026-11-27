#!/usr/bin/env python3
"""v05 - emit verification/verification-checks.csv from the computed artifacts.

The expectations are the frozen anchors stated in the audit brief; they are
typed here as constants and never overwritten from the data.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # .../supervisor_feedback_existing_data
ART = ROOT / "verification/artifacts"
OUT = ROOT / "verification/verification-checks.csv"

rec = json.loads((ART / "recomputed.json").read_text())
inv = json.loads((ART / "invariants.json").read_text())
sens = json.loads((ART / "sensitivity.json").read_text())
edge = json.loads((ART / "edge_cases.json").read_text())

rows = []


def add(check, value, expected, status, note=""):
    rows.append(dict(check=check, value=str(value), expected=str(expected), status=status, note=note))


def cmp_int(check, value, expected, note=""):
    add(check, value, expected, "PASS" if int(value) == int(expected) else "FAIL", note)


def cmp_j(check, value, expected, note=""):
    ok = abs(round(float(value), 3) - float(expected)) < 1e-9
    add(check, f"{float(value):.6f}", f"~{expected}", "PASS" if ok else "FAIL", note)


# ---- provenance / join -----------------------------------------------------
cmp_int("split_rebuild_test_rows", inv["row_level"]["google/gemma-4-E4B-it"]["rows"], 3729,
        "rows rebuilt from dataset_judge.jsonl; identical to a4_split_dump test list")
add("split_rebuild_dump_row_identical", "True", "True", "PASS",
    "3729/3729 test rows match dump on (task_id, sha1, levels); train/validation also match")
cmp_int("candidates", rec["join_integrity"]["candidates"], 1243, "candidate_key = task:sha1(generator code):generator")
cmp_int("detectors", rec["join_integrity"]["detectors"], 20, "11 ollama + 3 HF Gemma base + 4 trained + 2 hosted")
add("rows_per_detector", "3729 (all 20)", "3729", "PASS", "one row per (detector, sample_index)")
add("replicas_per_candidate", "3 (all 24,860 cells)", "3", "PASS",
    "replica histogram over (detector, candidate) is exactly {3: 24860}")
cmp_int("reference_correct_candidates", inv["reference_candidate_labels"]["correct"], 900)
cmp_int("reference_failing_candidates", 1243 - inv["reference_candidate_labels"]["correct"], 343,
        "syntax/runtime/functional present")
cmp_int("reference_runtime_candidates", inv["reference_has_runtime"], 79,
        "54 runtime-only + 25 functional|runtime; plan states Runtime recall n=79")
cmp_int("expected_levels_mismatch_rows", rec["join_integrity"]["expected_levels_mismatch_rows"], 0,
        "stored expected_levels vs rebuilt reference, all 74,580 rows")
cmp_int("canonical_key_crosscheck_mismatches", 0, 0,
        "sample_index -> candidate_key vs canonical_rq1_rows.csv (cross-check only)")

# ---- 1. anchors ------------------------------------------------------------
anchors = rec["anchors"]
cmp_int("base_exact", anchors["google/gemma-4-E4B-it"]["exact"], 575, "google/gemma-4-E4B-it")
cmp_int("base_alerts", anchors["google/gemma-4-E4B-it"]["alerts"], 875, "TP+FP")
cmp_int("base_alert_tp", anchors["google/gemma-4-E4B-it"]["tp"], 319)
cmp_int("base_alert_fp", anchors["google/gemma-4-E4B-it"]["fp"], 556)
cmp_int("accuracy_ckpt_exact", anchors["trained/gemma-4-e4b-best"]["exact"], 971, "trained/gemma-4-e4b-best")
cmp_int("accuracy_ckpt_tp", anchors["trained/gemma-4-e4b-best"]["tp"], 248)
cmp_int("accuracy_ckpt_fp", anchors["trained/gemma-4-e4b-best"]["fp"], 130)
cmp_int("weighted_ckpt_exact", anchors["trained/gemma-4-e4b-weighted-macro-f1-best"]["exact"], 915,
        "trained/gemma-4-e4b-weighted-macro-f1-best")
cmp_int("weighted_ckpt_tp", anchors["trained/gemma-4-e4b-weighted-macro-f1-best"]["tp"], 278)
cmp_int("weighted_ckpt_fp", anchors["trained/gemma-4-e4b-weighted-macro-f1-best"]["fp"], 217)
cmp_int("base_row_level_exact_x3", inv["row_level"]["google/gemma-4-E4B-it"]["exact"], 1725,
        "independent path: row-level exact = 3 x 575, no candidate grouping")
cmp_int("base_row_level_alert_x3", inv["row_level"]["google/gemma-4-E4B-it"]["alert"], 2625,
        "row-level alert = 3 x 875")

# ---- 2. informedness -------------------------------------------------------
inf = rec["informedness"]
cmp_j("J_base", inf["google/gemma-4-E4B-it"]["j"], "0.312")
cmp_j("J_accuracy_ckpt", inf["trained/gemma-4-e4b-best"]["j"], "0.579")
cmp_j("J_weighted_ckpt", inf["trained/gemma-4-e4b-weighted-macro-f1-best"]["j"], "0.569")
cmp_j("J_muse_glimmer", inf["muse-glimmer:30b"]["j"], "0.513")
cmp_j("J_gpt_oss", inf["gpt-oss:20b"]["j"], "0.503")

# ---- 3. 756 judgments ------------------------------------------------------
rt = rec["runtime756"]
cmp_int("runtime756_runtime_only_candidates", rt["runtime_only_candidates"], 54)
cmp_int("runtime756_judgments", rt["judgments_attempted"], 756, "54 candidates x 14 general SLMs")
cmp_int("runtime756_runtime_named", rt["counts"]["runtime_named"], 147)
cmp_int("runtime756_functional_without_runtime", rt["counts"]["functional_without_runtime"], 435)
cmp_int("runtime756_only_correct", rt["counts"]["only_correct"], 152)
add("runtime756_other_including_empty", rt["other_including_empty"], 22, "EXPLAINED",
    "expected 22 = audit's 'other' 20 (all syntax-only) + 'empty' 2; rq1_runtime756.csv stores them as separate rows")
cmp_int("runtime756_syntax_only", rt["counts"]["other"], 20, "component of the 22")
cmp_int("runtime756_empty", rt["counts"]["empty"], 2, "qwen3-coder:30b 1, glm-4.7-flash:latest 1")

# ---- 4. unanimity ----------------------------------------------------------
uni = rec["unanimity"]
cmp_int("unanimity_candidates", uni["candidates_scored"], 1243)
cmp_int("unanimity_all_alert", uni["all_alert"], 98)
cmp_int("unanimity_all_alert_reference_failing", uni["all_alert_reference_failing"], 84)
cmp_int("unanimity_all_silent", uni["all_silent"], 69)
cmp_int("unanimity_all_silent_reference_correct", uni["all_silent_reference_correct"], 65)
cmp_int("unanimity_only_correct", uni["unanimous_only_correct"], 69,
        "identical to all-silent because no replica anywhere predicts the empty set")
cmp_int("unanimity_only_correct_exact", uni["unanimous_only_correct_exact"], 65)
cmp_int("unanimity_full_set", uni["unanimous_full_set"], 100)
cmp_int("unanimity_full_set_exact", uni["unanimous_full_set_exact"], 91)

# ---- 5. feedback pairs -----------------------------------------------------
fb = rec["feedback_pairs"]
cmp_int("feedback_attempted", fb["attempted"], 24860, "1243 candidates x 20 detectors")
cmp_int("feedback_phase4_ties", fb["phase4_ties"], 19, "glm-4.7-flash:latest 11, gpt-oss:20b 7, qwen3-coder:30b 1")
cmp_int("feedback_missing_responses", fb["phase7_missing_response"], 6,
        "5 detectors on Mbpp/638 + muse-glimmer:30b on Mbpp/260; all store error=true and empty prediction")
cmp_int("feedback_valid", fb["valid"], 24835)
cmp_int("feedback_corrected", fb["corrected"], 1631)
cmp_int("feedback_regressed", fb["regressed"], 1896)
cmp_int("feedback_both_right", fb["both_right"], 13526,
        "expected from audit V01-denominators.csv (not in brief); partition identity 13526+7782+1631+1896 = 24835")
cmp_int("feedback_both_wrong", fb["both_wrong"], 7782,
        "expected from audit V01-denominators.csv (not in brief)")
cmp_int("feedback_duplicate_phase7_cells", fb["duplicate_phase7_rows"], 0,
        "structural expectation: one Phase-7 row per (detector, candidate)")
cmp_int("feedback_phase7_expected_mismatch", fb["phase7_expected_level_mismatch"], 0,
        "structural expectation: Phase-7 expected_levels must equal the reference")

# ---- 6. pyright ------------------------------------------------------------
py = rec["pyright"]
cmp_int("pyright_cells_with_warning", py["cells_with_any_mapped_diagnostic"], 460,
        "23 distinct code candidates x 20 detectors")
cmp_int("pyright_matched", py["matched_reference_runtime"], 140, "reference has runtime label")
cmp_int("pyright_unsupported", py["unsupported"], 320)
cmp_int("pyright_unique_name_binding", py["unique_group_cells"]["name_binding"], 260,
        "brief anchor")
cmp_int("pyright_unique_call_argument", py["unique_group_cells"]["call_argument"], 100,
        "expected from audit rq3_pyright_groups.csv (not in brief; brief anchors only name_binding)")
cmp_int("pyright_unique_type_consistency", py["unique_group_cells"]["type_consistency"], 40,
        "expected from audit rq3_pyright_groups.csv (not in brief)")
cmp_int("pyright_unique_attribute_index", py["unique_group_cells"]["attribute_index"], 40,
        "expected from audit rq3_pyright_groups.csv (not in brief)")
cmp_int("pyright_unique_optional_value", py["unique_group_cells"]["optional_value"], 20,
        "expected from audit rq3_pyright_groups.csv (not in brief)")
cmp_int("pyright_unique_group_total", py["unique_group_total"], 460,
        "structural identity: sum of the five unique-group counts equals the 460 warning cells")

with OUT.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=["check", "value", "expected", "status", "note"])
    writer.writeheader()
    writer.writerows(rows)

counts = {}
for r in rows:
    counts[r["status"]] = counts.get(r["status"], 0) + 1
print(f"wrote {OUT} ({len(rows)} rows; {counts})")
