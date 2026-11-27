# RQ3 paired detection with and without static feedback

Phase 4 (no feedback) and Phase 7 (compiler/Pyright text in the prompt) judged the same 1,243
candidates with the same 20 detectors. Phase 4 labels are the majority of three identical requests;
Phase 7 has one request per candidate. Sources: `RQ3-condition-metrics.csv`,
`RQ3-exact-transitions.csv`, `RQ3-alert-transitions.csv`, `RQ3-per-class-deltas.csv`.

## 1. Aggregate over all 20 detectors (24,860 paired judgments minus ties)

| Transition | Count | Share of paired |
|---|---:|---:|
| both exactly right | 13,526 | 54.4% |
| both wrong | 7,785 | 31.3% |
| corrected | 1,631 | 6.6% |
| regressed | 1,899 | 7.6% |

Net: 268 fewer exact decisions overall. The mean per-detector exact delta is -1.08 pp, while the
mean alert-recall delta is +5.06 pp: feedback makes detectors flag more, not classify better.

Alert transitions: on 343 failing candidates per detector, 565 newly flagged and 218 lost alerts; on
900 correct candidates, 1,639 false alarms introduced and 831 removed. The net effect is more
alerts in both strata, with a larger false-alarm cost than the true-alert gain.

## 2. Heterogeneity (20 detectors)

- Exact agreement improves for 12 detectors and worsens for 8; the range is +6.4 pp
  (`qwen3.8:27b`) to **-25.3 pp** (`qwen2.5-coder:7b`).
- `qwen2.5-coder:7b` collapses: exact 0.623 to 0.369, alert recall 0.519 to 0.918, false alarms
  253 to 688. This is the clearest harmful-feedback case and it dominates the aggregate.
- `qwen3.8:27b` is the opposite: exact 0.630 to 0.694 while alert recall falls 0.796 to 0.738,
  so its gain comes with fewer alerts.
- Fine-tuned detectors: weighted +2.2 pp (false alarms 217 to 182), best -0.6 pp, balanced Accuracy
  -1.0 pp, balanced Macro-F1 -2.9 pp.
- Hosted: DeepSeek +0.5 pp, MiMo +1.0 pp.

## 3. Conditional evidence (pooled cells)

| Static evidence | Reference | Cells | Corrected | Regressed |
|---|---|---:|---:|---:|
| compile fails | syntax positive | 300 | 138 | 4 |
| compile passes | syntax positive | 40 | 32 | 1 |
| Pyright diagnostic | runtime positive | 140 | 49 | 8 |
| no Pyright diagnostic | runtime positive | 1,436 | 9 | 83 |
| Pyright diagnostic | runtime negative (false alert) | 320 | 1 | 136 |
| no Pyright diagnostic | runtime negative | 22,945 | 1,572 | 1,672 |

Two readings are supported. When the static evidence is correct (compile on syntax, Pyright on
runtime), feedback helps: 138 corrections against 4 regressions and 49 against 8. The 40
"syntax positive but compile passes" cells come from two candidates (Mbpp/638, Mbpp/249): Phase 5
compiled their raw response, while Phase 7's `compile_ok` was computed on normalized code. This is
a 2-candidate (0.16%) pipeline difference, not a model effect. When Pyright
raises an alert that does not match the reference, feedback produces 136 regressions against 1
correction. Absence of a Pyright warning is not protective: among runtime-positive candidates with
no Pyright signal, 9 were corrected and 83 regressed.

## 4. Class-level deltas

Across detectors, `syntax` recall rises most (compilation text is explicit), `runtime` recall rises
modestly, and `functional` behaviour is not directly informed: its changes are collateral. The
`RQ3-per-class-deltas.csv` table gives each detector and label; no class-level effect is attributed
to a static tool for Functional.
