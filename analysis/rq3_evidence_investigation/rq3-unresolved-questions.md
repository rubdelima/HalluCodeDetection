# RQ3 unresolved questions

Blocking issues: none for the three settings as analysed. The items below limit interpretation or
require a decision before writing.

## Non-blocking, affecting interpretation

| ID | Issue | Evidence | Consequence |
|---|---|---|---|
| U1 | Grammar-versus-contract boundary for Syntax | this dossier: 16 grammar + 1 contract; RQ2 audit: 14 + 3 | Do not quote a contract rate; report the whole-label caveat |
| U2 | Phase 5 compiles raw text, Phase 7 reports `compile_ok` on normalized code | disagreement on Mbpp/638 and Mbpp/249 (2 of 1,243) | 40 conditional cells cross the two pipelines; disclose |
| U3 | Timeouts have no stored failing input | 17 of 79 runtime positives | Pyright's runtime recall is a lower bound for the exception subset only |
| U4 | 21 MBPP tasks absent from the cached release | 231 direct, 236 agentic, 42 hosted runs not evaluable | Paired revision rates are over 542 of 563 tasks |
| U5 | No iteration-only control | Phase 6 design | Revision gains are protocol effects, not tool effects |
| U6 | Feedback prompt bundles diagnostics and instructions | Phase 7 prompt path | The effect is of the feedback block; no single sentence is isolated |
| U7 | Phase 4 has three replicas per candidate; some local models are unstable | RQ2 audit: 0 to 14.9% instability | Majority was used for compatibility; row-level sensitivity is a reported alternative |
| U8 | Six Phase 7 error rows and six empty predictions | Phase 7 files | Counted separately; do not read as negative predictions |
| U9 | Fine-tuned detectors do not appear in Phase 6 | cohort design | Revision claims apply to base models only |
| U10 | Multiplicity | 20 detectors × several contrasts | All tests exploratory and unadjusted |
| U11 | Six-agent fan-out failed | orchestration log | Workstreams ran sequentially; core metrics independently recomputed |

## Decisions for the researcher

1. Whether RQ3 leads with the tool-validity table or the feedback trade-off. The evidence supports
   the order "standalone tools, then feedback, then revision".
2. Whether to report the union analysis at all, given that it adds only 0.8 to 2.1 recall points;
   it is a negative result and may be best placed as a short subsection.
3. Which five cases to keep; S1 or S5, S4, S3, R3 and R2 or R1 are recommended.
4. How to phrase the revision result without implying that static tools caused the gain.

## Not observable from available records

- Per-run prompts, timestamps and decoding parameters for Phases 4, 5 and 7.
- The exact failing input for the 17 timeouts.
- Token counts, prices or wall-clock latency for Phase 6; only cycle counts and tool execution time.
- Model-internal reasons for adopting or rejecting a diagnostic.
