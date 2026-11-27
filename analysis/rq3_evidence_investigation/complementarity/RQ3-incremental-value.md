# RQ3 SLM-tool complementarity (offline decision combinations)

Fixed predictions only: Phase 4 (no feedback) majority labels and Phase 5 compile/Pyright signals on
the same 1,243 held-out candidates. This is a post hoc OR/AND analysis, not a new inference run and
not the same as the feedback experiment.

## 1. Binary any-failure coverage (mean over detectors in each block)

| Block | Detectors | Rule | TP | FP | FN | Precision | Recall |
|---|---|---:|---:|---:|---:|---:|---:|
| general local | 11 | SLM only | 233.9 | 308.9 | 108.6 | 0.471 | 0.683 |
| general local | 11 | tool only | 26.0 | 14.0 | 316.5 | 0.650 | 0.076 |
| general local | 11 | OR | 236.6 | 315.1 | 105.9 | 0.467 | 0.691 |
| general local | 11 | AND | 23.4 | 7.8 | 319.1 | 0.750 | 0.054 |
| HF Gemma | 3 | SLM only | 293.0 | 542.0 | 50.0 | 0.353 | 0.854 |
| HF Gemma | 3 | OR | 294.7 | 545.3 | 48.3 | 0.353 | 0.859 |
| fine-tuned | 4 | SLM only | 250.5 | 213.8 | 92.5 | 0.547 | 0.730 |
| fine-tuned | 4 | OR | 257.5 | 222.8 | 85.5 | 0.542 | 0.751 |
| hosted | 2 | SLM only | 245.5 | 142.0 | 97.5 | 0.633 | 0.716 |
| hosted | 2 | OR | see CSV | | | | |

The union adds 0.8 to 2.1 recall points depending on the block, with a small precision loss; the
intersection is precise but very insensitive. Tools alone cover only 26 of 343 failing candidates
(7.6% recall).

## 2. Class-specific coverage (candidate level, pooled view)

- **Syntax (17 positives):** compilation covers all 17; the average detector covers about 8 to 13
  depending on the model. Union is dominated by the tool.
- **Runtime (79 positives):** Pyright covers 7; detectors cover 24 to 26 on average; union adds only
  the 7 Pyright positives that the detector misses in some models, and 54 runtime positives are
  missed by both.
- **Functional (272 positives):** neither compilation nor Pyright predicts functional behaviour;
  the combination is undefined rather than zero, and no OR/AND rule is claimed for this class.

## 3. Where the union does not help

The union of an already approval-heavy detector with a weak runtime tool cannot add much: Pyright's
7 true positives are often already found by the detector, and its 20 false positives add alerts.
For the best-performing detectors the OR rule is close to the detector alone; for conservative
detectors the tool adds a few true alerts and a comparable number of false ones. Case S3 documents
the one configuration where Pyright uniquely contributed a runtime detection.

## 4. Interpretation boundary

These are offline combinations of preserved signals. They do not show that a deployed system using
both would behave this way, and they do not measure the effect of showing diagnostics to the model;
that is setting 2 (see `feedback/`). `tools/` never predicts Functional.
