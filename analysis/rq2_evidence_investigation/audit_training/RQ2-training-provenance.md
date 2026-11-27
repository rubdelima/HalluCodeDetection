# S6. Training provenance

Read from `data/results/evalplus/optuna_trials.db`, `data/results/evalplus/trained_models.jsonl`
and the phase-3 configuration files. No training was run. Tables `RQ2-training-trials.csv`,
`RQ2-retained-mapping.csv`, `RQ2-trained-models-log.csv`, `RQ2-verifiable-vs-documented.csv`.

## 1. Surviving artifacts

| Artifact | Content |
|---|---|
| `data/results/evalplus/optuna_trials.db` | 2 studies (`hallucination_detection`, `hallucination_detection_macro_f1_weighted`), 29 trials: 21 COMPLETE, 5 PRUNED, 1 FAIL, 2 still RUNNING (interrupted searches, not reconciled) |
| `data/results/evalplus/trained_models.jsonl` | 21 records with LoRA settings, optimizer, loss strategy, run path, saved flag and validation metrics |
| `config_phase3_balanced.yaml`, `config_phase3_accuracy_retrain.yaml` | study names, targets, ratios, result and model directories |
| `/mnt/ssd/HalluCode/{models,checkpoints}` | **absent on this machine**; every recorded run path points there |

## 2. Retained models

| Public id | Study / trial | Validation metrics | Hyperparameters | Status |
|---|---|---|---|---|
| `trained/gemma-4-e4b-best` | `hallucination_detection`, trial 14, COMPLETE, run `8a59793f` | accuracy 0.6665 (matches the documented 66.65); macro-F1 not recorded | r=16, alpha=16, dropout 0.05, lr 1e-4, 3 epochs, bias none, standard loss | directly verified from trial + log; checkpoint absent |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | `hallucination_detection_macro_f1_weighted`, trial 6, COMPLETE, run `1c41671b` | accuracy 0.6315, macro-F1 0.5239 (matches the documented 52.39) | r=8, alpha=8, dropout 0.05, lr 1e-4, 3 epochs, bias none, label-weighted loss, weight 3.0 | directly verified; checkpoint absent |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | none found | none found | documented in AGENTS.md only | **not available** locally; no trial, metric or checkpoint |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | none found | none found | documented in AGENTS.md only | **not available** locally; no trial, metric or checkpoint |

The two balanced identifiers (`8e34f894`, `c0c9e44c`) appear only in `AGENTS.md`; the Optuna
database and the training log end with the weighted study. Their reported validation figures
(67.21 accuracy / 43.81 macro-F1; 69.70 / 37.65) are therefore documented only and cannot be
reproduced from artifacts on this machine.

## 3. What this supports and what it does not

- Supported: the evaluation of stored predictions; the identity of the four retained detectors; the
  verified settings and validation metrics of the two non-balanced fine-tunes.
- Not supported: re-running the balanced fine-tunes; verifying that the balanced designs were
  implemented as documented; isolating which training ingredient produced the observed differences.
- The two RUNNING trials confirm interrupted searches. They are not evidence of a completed run and
  must not be read as retained candidates.

## 4. Consequence for the RQ2 argument

The argument in this dossier rests on stored detector predictions, not on training quality. The
incomplete provenance limits reproducibility and causal attribution, not the comparison itself. The
manuscript must distinguish verified training facts from documented settings, and must not claim
that a specific ingredient (weighting, balancing, rationale supervision) caused the observed trade.

## 5. Deliverables

`RQ2-training-trials.csv`, `RQ2-retained-mapping.csv`, `RQ2-trained-models-log.csv`,
`RQ2-verifiable-vs-documented.csv`, `scripts/S6_training_provenance.py`.
