# RQ EVIDENCE REGISTRY (read-only during parallel editing)

**Baseline:** 25 PDF pages. **Target:** 15-18 pages, scientific integrity first.
**Rule:** section editors may cut prose, but must not change numbers, units,
denominators, labels, model names, captions' meaning, or citations. Displays
are owned by the main agent; editors may propose removal, not delete.

## RQ1 (candidate level: 113 tasks, 1,243 candidates; 900 Correct, 343 failing)
- Always-Correct comparator: 900/1,243 (72.41%); 11/14 general-purpose SLMs below it.
- Runtime: no SLM exceeds 26/79; 32/79 Runtime positives named by none of the 14.
- Wrong unanimity: 4 failing candidates approved by all 14; 14 correct candidates rejected by all 14.
- Self-detection: 5.19 pp worse than peer detection.
- Displays: Table 6 (reliability/alerting), Table 7 (six cases), Figures 1-2 (consensus, alert trade-off).
- Authoritative: `analysis/rq1_writing/RQ1-CLAIM-EVIDENCE-LEDGER.md`.

## RQ2 (same 1,243 candidates; four retained checkpoints, not replications)
- Exact: base 575/1,243 (46.26%) to Best 971/1,243 (78.12%); other 797 and 915.
- Best: false alarms 556/900 to 130/900; missed 24/343 to 95/343; recall 93.0% to 72.3%.
- Transitions Best: 469 corrected, 73 regressed; 433 false alarms, 33 retypes, 3 newly exact; binary 5 new/76 lost.
- Best misses 95/343; Weighted misses 65/343 with lower exact; two checkpoints below the 72.41% floor.
- Displays: Table 8 (conditions), Table 9 (transitions), Table 10 (cases), Figure 3 (precision-recall, removal candidate).
- Authoritative: `analysis/rq2_writing/RQ2-CLAIM-EVIDENCE-LEDGER.md`.

## RQ3 (three units, never merged)
- Candidate/tool: compile 17/17 composite Syntax, 0 FP; Pyright 7/79 Runtime, 20/1,164 FP, 7/62 exceptions, 0/17 timeouts.
- Offline means over 20 detectors: SLM-only recall 0.712; OR 0.722 (+1.0 point, +6.3 false alerts); AND recall 0.066.
- Paired feedback: 24,835 valid pairs; 1,631 corrected, 1,896 regressed; 565 new/212 lost alerts; 1,639/831 false alarms.
- Conditional: 170/1 compile-Syntax; 49/8 Pyright-Runtime; 1/136 false Pyright; 9/83 missing warning.
- Revision: direct 5,962 evaluable, 472/255, +3.64 pp; agentic 5,957, 533/145, +6.51; hosted 1,084, 67/4, +5.81; 542 tasks; no iteration-only control.
- Cases: S1 compiler, S4 oracle namespace, S2 retained Runtime, R1 import repair, R3 static-clean functional failure.
- Displays: Table 11 (tools/combinations), Table 12 (revision), Figure 4 (feedback transitions).
- Authoritative: `analysis/rq3_evidence_investigation/final_verification/`.

## Units
- RQ1/RQ2: candidate (1,243).
- RQ3 feedback: detector-candidate pair (24,835 valid of 24,860).
- RQ3 revision: model-task run (5,962/5,957/1,084; 542 tasks).
- Offline combination: mean over 20 detector conditions, not pooled programs.

## Factual blockers (do not edit through)
1. Methods says detector receives normalized code; Threats/RQ3 say raw generation. Source must decide.
2. Setup says all inference temperature 0.0; detection corpus was generated at 1.0. Do not change without evidence.
3. Hosted MiMo version appears as V2.5 and V2.6 in different places. Do not harmonize by guess.
4. Compile signal covers raw-input grammar, not all output-contract violations; do not promote to a syntax oracle.

## Editing rules
- No em dash, no `\texttt`, no repository paths.
- Preserve one authoritative statement per caveat; remove repeated disclaimers.
- Do not narrate table rows; state pattern, decisive contrast, inference, qualification.
- Keep the strongest numbers; drop numbers already in a nearby display unless needed for the inference.
- Do not delete the only documentation of a design choice.
