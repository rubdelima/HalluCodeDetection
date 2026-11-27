#!/usr/bin/env python3
"""S6 - what training provenance is verifiable from surviving artifacts."""
from __future__ import annotations
import csv, json, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DB = ROOT / "data/results/evalplus/optuna_trials.db"
TRAINED = ROOT / "data/results/evalplus/trained_models.jsonl"
OUT = ROOT / "analysis/rq2_evidence_investigation/audit_training"
RETAINED = {
    "trained/gemma-4-e4b-best": "8a59793f",
    "trained/gemma-4-e4b-weighted-macro-f1-best": "1c41671b",
    "trained/gemma-4-e4b-balanced-macro-f1-best": "8e34f894",
    "trained/gemma-4-e4b-balanced-accuracy-retrained": "c0c9e44c",
}
PARAMS = ("lora_r", "lora_alpha", "lora_dropout", "learning_rate", "num_epochs", "bias",
          "optimizer", "classification_loss_strategy", "classification_loss_weight", "model_name", "use_qlora")


def main():
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    studies = {sid: name for sid, name in db.execute("select study_id, study_name from studies")}
    params = {}
    for tid, name, value in db.execute("select trial_id, param_name, param_value from trial_params"):
        params.setdefault(tid, {})[name] = value
    attrs = {}
    for tid, key, value in db.execute("select trial_id, key, value_json from trial_user_attributes"):
        attrs.setdefault(tid, {})[key] = json.loads(value) if value not in (None, "null") else None
    trials = []
    for tid, num, state, sid in db.execute("select trial_id, number, state, study_id from trials order by trial_id"):
        trials.append(dict(trial_id=tid, number=num, state=state, study=studies.get(sid),
                           run_path=(attrs.get(tid, {}) or {}).get("run_path"),
                           val_acc=(attrs.get(tid, {}) or {}).get("val_acc"),
                           val_macro_f1=(attrs.get(tid, {}) or {}).get("val_macro_f1"),
                           **{f"param_{k}": params.get(tid, {}).get(k) for k in PARAMS}))
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "RQ2-training-trials.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(trials[0])); w.writeheader(); w.writerows(trials)
    # metrics log keyed by run_path (the Optuna standard study did not store validation metrics)
    log = {}
    for line in TRAINED.open():
        rec = json.loads(line)
        if rec.get("run_path"):
            log[rec["run_path"]] = rec
    # map retained ids by run_path hash
    mapping = []
    for mid, suffix in RETAINED.items():
        match = next((t for t in trials if t["run_path"] and suffix in t["run_path"]), None)
        exists = (Path("/mnt/ssd").exists())
        rec = log.get((match or {}).get("run_path", ""), {})
        mapping.append(dict(model_id=mid, documented_path_suffix=suffix,
                            matched_study=(match or {}).get("study", ""),
                            matched_trial=(match or {}).get("number", ""),
                            matched_state=(match or {}).get("state", ""),
                            val_acc=(match or {}).get("val_acc") or rec.get("val_acc") or "",
                            val_macro_f1=(match or {}).get("val_macro_f1") or rec.get("val_macro_f1") or "",
                            run_path=(match or {}).get("run_path", ""),
                            checkpoint_available_local="no (/mnt/ssd not mounted)",
                            status=("directly verified from Optuna + trained_models.jsonl" if match
                                    else "documented only (AGENTS.md); no local trial or metric record")))
    with (OUT / "RQ2-retained-mapping.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(mapping[0])); w.writeheader(); w.writerows(mapping)
    # trained_models.jsonl cross-check
    rows = [json.loads(l) for l in TRAINED.open()]
    tm = [dict(base_model=r["model_name"]["id"], saved_model=r.get("saved_model"),
               run_path=r.get("run_path"), val_acc=r.get("val_acc"), val_macro_f1=r.get("val_macro_f1"),
               val_macro_recall=r.get("val_macro_recall"), lora_r=r.get("lora_r"), lora_alpha=r.get("lora_alpha"),
               lr=r.get("learning_rate"), epochs=r.get("num_epochs"), bias=r.get("bias"),
               loss=r.get("classification_loss_strategy"), weight=r.get("classification_loss_weight"))
          for r in rows]
    with (OUT / "RQ2-trained-models-log.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(tm[0])); w.writeheader(); w.writerows(tm)
    # field status per retained id
    status = []
    for m in mapping:
        for field, value, st in (
            ("study/trial", f"{m['matched_study']} trial {m['matched_trial']}",
             "directly verified" if m["matched_trial"] != "" else "not available"),
            ("validation accuracy", m["val_acc"], "directly verified" if m["val_acc"] != "" else "not available"),
            ("validation macro-F1", m["val_macro_f1"], "directly verified" if m["val_macro_f1"] != "" else "not available"),
            ("key hyperparameters", "see RQ2-training-trials.csv", "directly verified" if m["matched_trial"] != "" else "documented only"),
            ("checkpoint / merged model", "under /mnt/ssd", "not available locally"),
            ("public id to artifact", m["documented_path_suffix"], "verified via run_path hash" if m["matched_trial"] != "" else "documented only"),
        ):
            status.append(dict(model_id=m["model_id"], field=field, value=value, status=st, source="Optuna DB / trained_models.jsonl / AGENTS.md"))
    with (OUT / "RQ2-verifiable-vs-documented.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(status[0])); w.writeheader(); w.writerows(status)
    print(json.dumps({"studies": studies, "trials": len(trials), "mapping": mapping,
                      "trained_models_rows": len(tm)}, indent=1, default=str))


if __name__ == "__main__":
    main()
