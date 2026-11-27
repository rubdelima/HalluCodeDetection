# EVIDENCE PRESERVATION

Each retained finding maps to a surviving prose location and, where applicable, a display. Removed displays are marked; no supplement exists.

## RQ1

| Finding | Surviving location | Display |
|---|---|---|
| Always-Correct 900/1,243 (72.41%); 11/14 below | RQ1 §5.1.1 | Table 5 |
| Exact agreement conflates detection with diagnosis | RQ1 §5.1.1 | Table 5 |
| Runtime 26/79 maximum; 32/79 named by none; 0/14 unanimous | RQ1 §5.1.2 | Table 5 |
| 147 Runtime, 435 Functional-only, 152 Correct clearances | RQ1 §5.1.2 | Table 5 |
| 17 timeouts and no stored failing input | RQ1 §5.1.2 | prose |
| Alert precision 40.71%, recall 71.95%; 8,486 alerts | RQ1 §5.1.3 | Table 5, Figure 1 |
| Gemma 4 E4B IT 319/343 at 556/900; Muse Glimmer 68/900 at 202/343 | RQ1 §5.1.3 | Table 5, Figure 1 |
| 4/14 failing approved and 14/14 correct rejected | RQ1 §5.1.4 | prose |
| Self-detection 218/343 (63.56%), -5.19 pp | RQ1 §5.1.4 | prose |
| Cases MBPP/780, MBPP/427, HumanEval/103 | RQ1 §5.1.2, §5.1.4 | prose; case table removed |
| Consensus 43/272 Functional named by all | RQ1 §5.1.2 | prose; consensus figure removed |

## RQ2

| Finding | Surviving location | Display |
|---|---|---|
| Exact 575 to 971; other 797 and 915 | RQ2 §5.2.1 | Table 6 |
| 5.71 points above no-failure rule; two below it | RQ2 §5.2.1 | Table 6 |
| False alarms 556 to 130; missed 24 to 95; recall 93.0 to 72.3 | RQ2 §5.2.1 | Table 6 |
| Macro-F1 0.5466 Weighted vs 0.5255 Best | RQ2 §5.2.1 | Table 6 |
| Bootstrap +31.9 [24.9, 39.1]; recall -20.7 [-29.8, -12.5] | RQ2 §5.2.1 | Table 6 |
| ICC 0.3995; design effect 4.995; 16 exploratory contrasts | RQ2 §5.2.1 | prose |
| 469 corrected, 73 regressed; 433/33/3 | RQ2 §5.2.2 | Table 7 |
| 5 new/76 lost alerts; 60 exact/16 mislabelled | RQ2 §5.2.2 | Table 7 |
| 93/113 tasks, 11 generators | RQ2 §5.2.2 | prose |
| Runtime 22/79; Functional/Correct recall ranges; Syntax 12/17 with 50 FP | RQ2 §5.2.3 | Table 6 |
| Cases Mbpp/238, Mbpp/391, Mbpp/794 | RQ2 §5.2.3 | prose; case table removed |
| Best misses 95, Weighted 65 | RQ2 §5.2.4 | Table 6 |
| Four non-replicated runs, one family, no ablation | RQ2 §5.2.4 | prose |

## RQ3

| Finding | Surviving location | Display |
|---|---|---|
| Compile 17/17 composite Syntax, 0 FP; 15/1/1 caveat | RQ3 §5.3.1 | Table 8 |
| Pyright 7/79, 20/1,164; 7 exceptions, 0/17 timeouts | RQ3 §5.3.1 | Table 8 |
| Union +1.0 recall, +6.3 false alerts; conjunction 0.756/0.066 | RQ3 §5.3.1 | Table 8 |
| 24,835 valid of 24,860; 19 ties, 6 missing | RQ3 §5.3.2 | prose |
| 1,631 corrected, 1,896 regressed; 1,639/831 false alarms | RQ3 §5.3.2 | Figure 2 |
| 12/20 improve, 8 decline; Qwen 2.5 Coder 7B -25.3 pp | RQ3 §5.3.2 | Figure 2 |
| Conditional 170/1, 1/136, 9/83 | RQ3 §5.3.3 | prose |
| Cases HumanEval/103 and HumanEval/1 | RQ3 §5.3.3 | prose |
| Revision 472/255 +3.64; 533/145 +6.51; 67/4 +5.81; 542 tasks | RQ3 §5.3.4 | Table 9 |
| GLM +91, Gemma 3 4B -97 | RQ3 §5.3.4 | prose |
| Static-clean HumanEval/100 still Functional | RQ3 §5.3.4 | prose |
| No iteration-only control | RQ3 §5.3.4 and Threats | prose |

## Removed displays

| Removed | Why safe | Where the information survives |
|---|---|---|
| RQ1 consensus figure | Prose reports the decisive consensus counts | RQ1 §5.1.2 and §5.1.4 |
| RQ2 precision-recall figure | Table 6 carries every operating point | RQ2 §5.2.1, Table 6 |
| Pyright diagnostic-groups table | Five groups are short enough to inline | Methodology and Setup |
| RQ1 case table | Prose keeps the three cases used in the argument | RQ1 §5.1.2 and §5.1.4 |
| RQ2 case table | Prose keeps the three cases with task and transition | RQ2 §5.2.3 |

No claim was deleted solely because its display was removed.
