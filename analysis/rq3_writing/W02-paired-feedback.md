# W02 - Paired static feedback and detector heterogeneity (Movement B)

Component for the RQ3 Results and Discussion. Evidence root:
`analysis/rq3_evidence_investigation/final_verification/` (Sections 4.1-4.3), tables
`V01-denominators.csv` and `V01-per-detector.csv`. No new analysis was performed.

## Manuscript-ready prose

Static feedback was evaluated as a paired comparison. The same 20 detector configurations
classified the same 1,243 held-out candidates twice, first without and then with compiler and
Pyright diagnostics plus the associated reliability instructions. Of 24,860 attempted
detector-candidate pairs, 24,835 are usable. The 25 excluded pairs comprise 19 in which three
undiagnosed replicas produced no majority decision and 6 in which no feedback response was stored.
A missing response is not an empty label set. Exact-set agreement moved in both directions: on
1,631 pairs the diagnostic condition produced the reference label set and the undiagnosed condition
did not, while on 1,896 pairs the reverse occurred. Against 13,526 pairs right in both conditions
and 7,782 wrong in both, the net change is -265 exact decisions, a mean of -1.07 percentage points
across the 20 configurations.

Binary alerting moved the opposite way. Taking an alert as any of syntax, runtime or functional,
mean alert recall rose 5.15 percentage points. Among candidates that carry a reference failure,
565 pairs gained an alert and 212 lost one. Among candidates the benchmark accepts, 1,639 false
alarms appeared and 831 were removed. Both sides of that ledger are part of the result: the
condition that recovered failures also labeled more accepted programs as failing. A detector that
alerts more often reaches more failing candidates by construction, so the 565 alerts gained on
failing candidates cannot by themselves show that its label assignment became more accurate, given
that the same condition introduced 1,639 false alarms on accepted ones.

The mean is an average over detectors, not a description of any single one. Twelve configurations
improved exact agreement and eight declined, with per-detector changes from -25.3 to +6.4
percentage points. qwen2.5-coder:7b shows the trade in its extreme form: exact agreement fell from
0.623 to 0.369 (-25.3 percentage points, 95% CI -0.327 to -0.181), while alert recall rose from
0.519 to 0.918 and false alarms rose from 253 to 688. qwen3.8:27b shows the opposite pattern,
gaining 6.4 percentage points of exact agreement (95% CI 0.036 to 0.096) while alert recall fell
from 0.796 to 0.738. The four fine-tuned detectors stayed between -2.9 and +2.2 percentage points,
and the two hosted comparators changed by +0.5 and +1.0 percentage points.

These results support one bounded conclusion. Static diagnostics moved the operating point of
these detectors, that is, how often they raise a failure signal, but did not change their
reliability uniformly. Exact identification of the failing label set declined more often than it
improved, with 1,896 regressions against 1,631 corrections, and the sign of the change depended on
the detector: the range from -25.3 to +6.4 percentage points is wider than the -1.07 mean. Nothing
in this comparison identifies a threshold, a trust rule or an internal mechanism, and the 24,835
pairs are repeated observations over 1,243 candidates and 20 detector configurations rather than
independent programs.

## Claim-to-evidence trace

Internal audit of every quantitative statement above. "Copy" means the value is printed in the
validated evidence; "derived" means it follows by arithmetic from copied counts.

| # | Claim in prose | Value | Source | Type |
|---|---|---|---|---|
| 1 | attempted pairs | 24,860 | V01-denominators.csv row `all pairs`; evidence §4.1 | copy |
| 2 | usable pairs | 24,835 | V01-denominators.csv row `all pairs`; §4.1 | copy |
| 3 | excluded pairs, no-majority part | 19 (glm 11, gpt-oss 7, qwen3-coder 1); 25 total = 19 + 6 | §4.1 table; V01 n per detector (1,232 / 1,236 / 1,242) | copy, 25 derived |
| 4 | missing feedback responses | 6, empty stored response (Mbpp/638 ×5, Mbpp/260 ×1) | §4.1 table, §4.1 note | copy |
| 5 | corrected / regressed | 1,631 / 1,896 | V01 row `valid only`; §4.2 | copy |
| 6 | both right / both wrong | 13,526 / 7,782 | V01 row `valid only`; §4.2 | copy |
| 7 | net exact decisions | -265 | §4.2 ("Net -265 exact decisions") | copy |
| 8 | mean exact change | -1.07 pp | §4.2; contract §2 | copy |
| 9 | mean alert-recall change | +5.15 pp | §4.2 | copy |
| 10 | failing candidates: alerts gained / lost | 565 / 212 | §4.2; contract §2 | copy |
| 11 | accepted candidates: false alarms added / removed | 1,639 / 831 | §4.2; contract §2 | copy |
| 12 | detectors improving / declining | 12 / 8 | §4.3; V01-per-detector.csv sign of `exact_delta` | copy |
| 13 | per-detector exact range | -25.3 to +6.4 pp | §4.2 range statement; V01-per-detector.csv min/max of `exact_delta` (-0.253419, +0.064360) | copy |
| 14 | qwen2.5-coder:7b exact | 0.623 → 0.369, -25.3 pp, CI -0.327 to -0.181 | §4.3; V01 rows 0.622687 → 0.369268 | copy |
| 15 | qwen2.5-coder:7b recall and false alarms | 0.519 → 0.918; 253 → 688 | §4.3; V01 recall 0.518950 → 0.918367 | copy |
| 16 | qwen3.8:27b exact | +6.4 pp, CI 0.036 to 0.096 | §4.3; V01 +0.06436 | copy |
| 17 | qwen3.8:27b recall | 0.796 → 0.738 | §4.3; V01 0.795918 → 0.737609 | copy |
| 18 | fine-tuned band | -2.9 to +2.2 pp | §4.3; V01 trained rows (-0.028986 to +0.022544) | copy (rounding conflict, see caveats) |
| 19 | hosted comparators | +0.5 and +1.0 pp | §4.3; V01 deepseek +0.004827, mimo +0.009654 | copy |
| 20 | alert definition (syntax, runtime, functional) | class set | evidence §1; contract §2 | copy |
| 21 | unit: 1,243 candidates x 20 configurations | n/a | evidence §1, §4.1 | copy |

Sections owned by other components are deliberately absent here, by instruction: §3 (W01), §4.4
(W03), §5 (W04) and the case packets (W05). This component cites only §4.1-4.3 and the V01 tables.

## Caveats and counterexamples

- **The unit is the pair, and pairs are dependent.** The 24,835 observations come from 1,243
  candidates classified by 20 configurations. Every candidate appears up to 20 times, and
  candidates share tasks. Counts such as "1,631 corrected" describe pair transitions, not 1,631
  distinct programs, and the mean of -1.07 pp is an average over configurations, not over
  candidates.
- **Exclusions are small but not random.** The 19 no-majority pairs fall entirely in three
  configurations (glm-4.7-flash 11, gpt-oss:20b 7, qwen3-coder:30b 1), which therefore contribute
  n = 1,232, 1,236 and 1,242 instead of 1,243. The 6 missing responses cluster on two tasks
  (MBPP/638 and MBPP/260) across six configurations. Together they remove 25 of 24,860 pairs
  (0.10%), yet they are not spread evenly over the design.
- **Sensitivity of the missing-response rule.** Parsing the 6 missing responses as empty label sets
  would add 3 regressions and 3 both-wrong cells and would not change any direction. The exclusion
  is therefore a reporting decision, not a load-bearing one, and should be stated once in Methods
  rather than defended twice.
- **Exact agreement and alert recall answer different questions.** A "false alarm" here means an
  alert on a candidate that the EvalPlus tests accepted, not an alert that is semantically wrong.
  A detector could raise both its alert recall and its false alarms while its label assignment
  deteriorates; that is exactly the qwen2.5-coder:7b pattern, and it is why the exact-set and
  binary results must not be collapsed into a single "improvement" sentence.
- **The mean is negative while most detectors improve.** 12 of 20 improve and 8 worsen with a mean
  of -1.07 pp, because two large declines dominate. Reporting only the mean would misdescribe the
  typical configuration; reporting only 12/20 would hide the aggregate. Both belong in the
  paragraph, and neither is the headline by itself.
- **Counterexample to "more feedback helps the weak model".** qwen2.5-coder:7b lost the most exact
  agreement of the 20 configurations (0.623 to 0.369, -25.3 pp) while its alert recall rose to
  0.918 and its false alarms rose from 253 to 688, so neither direction alone describes it. The
  counterexample to "feedback hurts" is qwen3.8:27b, which improved exact agreement by 6.4 pp while
  its alert recall fell. Neither pair of outcomes supports a model-size or capability trend; the
  two examples were selected to bound the aggregate, not to rank detectors.
- **No mechanism is identified.** The feedback prompt bundles diagnostics with reliability
  instructions (evidence §7, qualification 2), so no sentence here may attribute the shift to the
  compiler text, to Pyright, or to a change in model trust, thresholds or reasoning. The paired
  design shows that judgments changed under the full feedback condition, nothing finer.
- **Two numbers need reconciliation before LaTeX.** The validated prose reports the fine-tuned band
  as -2.9 to +2.2 pp, while `V01-per-detector.csv` gives +0.022544 for the best fine-tuned delta,
  i.e. 2.25 pp, which rounds to +2.3. Separately, the resampling unit behind the two 95% intervals
  is not documented in the validated table. Both are W07/W08 decisions; this file keeps the
  validated wording.

## Proposed visual (optional)

**Figure B1, dumbbell chart of paired change (preferred).** One row per detector configuration,
sorted by exact-agreement change, two panels sharing rows: left panel exact-set agreement before
(square) and after (circle) joined by a segment; right panel alert recall before and after on the
same scale. Colour the segment by sign of the exact change and annotate the two contrast
configurations. Caption: "Exact-set agreement and alert recall for the same 20 detector
configurations on 1,243 held-out candidates, without and with static diagnostics; n = 24,835 valid
detector-candidate pairs. Segments span the within-detector change."

Rationale: the panel makes the sign split visible (12 up, 8 down) and shows the qwen2.5-coder:7b
divergence (exact down, recall up) as a geometry, not a sentence. If only one panel fits a single
column, keep the exact-set panel and state that the recall movement is opposite for that
configuration in the caption.

**Alternative, 2×2 transition matrix.** Rows undiagnosed exact agreement (right/wrong), columns
diagnosed (right/wrong), cells 13,526 / 1,631 / 1,896 / 7,782. Cheaper to typeset and it makes the
off-diagonal asymmetry explicit, but it hides heterogeneity, so it works only as a supplementary
panel beside B1.

## Cross-review questions

1. **W01 (boundary).** This block reports only the paired with/without comparison and does not
   import the offline OR/AND result. Confirm that the prose here does not restate the complementarity
   argument, so Movement A keeps sole ownership of it.
2. **W03 (handover).** The -265 net exact change is left unexplained here on purpose. Does the
   conditional contrast (compiler text on Syntax, Pyright text on Runtime) carry the explanation, or
   does W03 need this paragraph to end on a sharper unresolved question?
3. **W05 (cases).** S1 (compiler text corrects a missed syntax failure) and S4 (a defensible Pyright
   warning accompanies a wrong alert) illustrate the two sides of this ledger. Should the case
   forward-reference be placed after the alert paragraph or after the heterogeneity paragraph?
4. **W06 (display).** Is the dumbbell chart acceptable in a single column, or should B1 become a
   supplementary figure with the 2×2 matrix in the body?
5. **W07 (reconciliation).** Two items need a ruling: the fine-tuned band as +2.2 or +2.3 pp, and
   whether the 95% intervals for qwen2.5-coder:7b and qwen3.8:27b are candidate-level or
   detector-level resamples. If the latter is undocumented, consider dropping the intervals rather
   than mislabeling them.
6. **W07/W08 (wording).** "Regressed" is used for a right-to-wrong transition at pair level. Confirm
   the word is acceptable in the journal's usage, or replace it with "became wrong" throughout RQ3
   so the term does not drift into a causal or process meaning.
7. **W08 (LaTeX).** The prose deliberately avoids phase names, file names and repository paths, and
   uses "detector configurations" for the 20 conditions. Confirm that this matches the terminology
   fixed in the outline so the same construct is not called "models" elsewhere.
8. **All.** Should the per-detector table (V01) appear in the body next to this movement, or is the
   dumbbell chart sufficient and the table supplementary? Nothing in this block depends on the
   table being visible, but the 12/8 split and the fine-tuned band are hard to verify without it.
