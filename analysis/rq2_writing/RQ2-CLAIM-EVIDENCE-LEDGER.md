# RQ2 CLAIM-EVIDENCE LEDGER

**Section:** `sqj/sections/05_results_rq2.tex`
**Date:** 2026-11-24
**Primary sources:** `analysis/rq2_evidence_investigation/RQ2-final-validated-evidence.md`,
`tables/RQ2-conditions-validated.csv`, `RQ2-transitions-validated.csv`,
`RQ2-bootstrap-validated.csv`, `RQ2-cases-validated.csv`,
`reliability/RQ2-per-class.csv`, `audit_statistics/RQ2-statistical-validation.md`.

| ID | Claim | Numerator / denominator | Source |
|---|---|---|---|
| L1 | Exact agreement rises from base to best | 575/1,243 to 971/1,243; other checkpoints 797 and 915 | conditions |
| L2 | The best checkpoint is only 5.71 points above the always-correct rule | 971 - 900 = 71; 71/1,243 = 5.71 | conditions |
| L3 | Two checkpoints remain below the always-correct rule | 797/1,243 and 846/1,243 versus 900/1,243 | conditions |
| L4 | Macro-F1 does not follow exact agreement | base 0.3790; Best 0.5255; Weighted 0.5466; Balanced MF1 0.3580 | conditions |
| L5 | Alert precision rises while recall falls | 319/875 to 248/378; 319/343 to 248/343 | conditions |
| L6 | False alarms fall and missed failures rise | 556/900 to 130/900; 24/343 to 95/343 | conditions |
| L7 | Clustered intervals exclude zero | exact +31.9 [24.9, 39.1]; recall -20.7 [-29.8, -12.5] | bootstrap |
| L8 | Candidate-level inference would overstate precision | ICC 0.3995; design effect 4.995; effective n 248.8 | clustering |
| L9 | The agreement gain is mostly withdrawn alarms | 469 corrected; 433 false alarms, 33 retypes, 3 newly exact | transitions/crosswalk |
| L10 | Binary alerts and exact corrections differ | 5 newly signalled, 76 cleared; 60 of 76 exact, 16 mislabelled | transitions/crosswalk |
| L11 | The same trade appears in all four checkpoints | recall loss 12.0 to 23.9 points | bootstrap |
| L12 | The change is broad | 93/113 tasks; all 11 generators; largest 10.87%; top five tasks 11.3% | concentration |
| L13 | Runtime is not recovered | 26/79 base; 22/79 Best; 26/79 Weighted; 11/79 and 12/79 balanced | per-class |
| L14 | Syntax is design-dependent | Weighted 12/17 with 50 FP; balanced 0/17, precision undefined | per-class |
| L15 | Functional recall falls and Correct recall rises | 237/272 to 181-212/272; 344/900 to 621-770/900 | per-class |
| L16 | Four verified cases illustrate the shifts | C01R, C03, C05, C06 | cases |
| L17 | Measurement is stable within these conditions | 6,215 condition-candidate cells unanimous; one `range` prediction | label sensitivity |
| L18 | The answer is bounded | four non-replicated checkpoints; no ablation; one family; 113 tasks | final evidence |

**Bounding limits:** four retained runs, not replications; no label-only or
rationale-only ablation; raw detector input versus normalized oracle; two
balanced checkpoints lack local training provenance; one out-of-vocabulary
prediction; EvalPlus-derived oracle only.
