# RQ3 positive and negative tool evidence

Derived from the pooled conditional cells in `RQ3-conditional-reliability.csv` and the cases in
`cases/`. Each cell counts detector-candidate judgments (20 detectors).

## 1. Positive evidence (static signal matches the reference)

- **Compilation on syntax:** 300 judgments where the reference includes syntax and compile fails:
  138 corrected versus 4 regressed. The compiler text is the clearest positive signal in the study.
- **Pyright on runtime:** 140 judgments where the reference includes runtime and Pyright raises a
  mapped diagnostic: 49 corrected versus 8 regressed. The effect is real but small because Pyright
  covers only 7 of 79 runtime candidates.

## 2. Negative evidence (static signal contradicts the reference)

- **Pyright false alert:** 320 judgments where the reference has no runtime but Pyright raises one:
  1 correction versus **136 regressions**. A wrong static warning is actively harmful.
- **Absent Pyright warning on a runtime positive:** 1,436 judgments: 9 corrected versus 83
  regressed. Silence is not protection; models sometimes lose a correct runtime diagnosis after
  seeing no warning.

## 3. Detector-side failure modes

- **Over-alerting after feedback:** `qwen2.5-coder:7b` moves from 253 to 688 false alarms and from
  0.519 to 0.918 alert recall, with exact agreement falling 25.3 points. The diagnostics are the
  same for every model on a candidate, so this is a model-specific response to the same evidence.
- **Under-alerting after feedback:** `qwen3.8:27b` gains 6.4 exact points while its alert recall
  drops 5.8 points; its improvement is partly more approval, not better failure detection.
- **No signal, still regressed:** the 22,945 "no Pyright diagnostic, reference non-runtime" cells
  still contain 1,672 regressions versus 1,572 corrections. Feedback changes behaviour even when no
  warning is present, through the surrounding instruction and the compile status text.

## 4. What cannot be concluded

The data show that the response to identical diagnostic text differs by detector. They do not
establish why (internal threshold, instruction following, prompt sensitivity), and no mechanism is
claimed. The evidence supports reporting observed conditional outcomes, not a theory of tool trust.
