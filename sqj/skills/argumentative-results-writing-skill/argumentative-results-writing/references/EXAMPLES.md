# Worked Examples: From Reporting Data to Establishing Arguments

All numerical values and cases in this file are **fictional teaching examples**. Never copy them as findings into a real manuscript. These examples show distinct rhetorical patterns, not paragraph templates.

## Example A. Model benchmark with class imbalance

**Observed data (invented):** Dataset has 800 negative and 200 positive cases. The always-negative rule achieves 80% accuracy but 0% positive recall. Model P has 83% accuracy and 45% positive recall; Model Q has 79% accuracy and 70% positive recall. Their precision and uncertainty are unknown.

**Weak exposition:**

> Table 1 presents the results of the models. Model P achieved 83% accuracy and 45% recall. Model Q achieved 79% accuracy and 70% recall. The baseline achieved 80% accuracy.

**Better argumentative Results prose:**

> Overall accuracy favors Model P, but this ranking reverses when the evaluation focuses on detecting positive cases. The always-negative baseline reaches 80% accuracy despite missing every positive instance. Model P exceeds that accuracy by three percentage points while detecting 45% of positive cases; Model Q has lower overall accuracy but detects 70% of them. The comparison shows why accuracy alone does not establish which model serves the detection objective more effectively. Precision and uncertainty are needed before drawing a stronger conclusion about the operational trade-off.

**Why it works:** It puts a contrast first, uses a baseline that reveals the measurement problem, states what is and is not established, and does not invent why the models behave differently.

**Do not overclaim:** Do not assert that Q is 'more reliable' across all costs without precision, specificity, deployment prevalence, and error-cost assumptions.

## Example B. Controlled experiment with uncertainty and heterogeneity

**Observed data (invented):** Intervention reduced mean processing time by 10 ms compared with a control, 95% CI [2, 18] ms, with effect concentrated in low-load settings. In a high-load subgroup the estimate is 1 ms, 95% CI [-12, 14] ms.

**Weak exposition:**

> Figure 2 shows processing times. The intervention improved processing time by 10 ms. The low-load group improved the most and the high-load group was not significant.

**Better argumentative Results prose:**

> The intervention shortened mean processing time in the overall sample by an estimated 10 ms (95% CI, 2 to 18 ms), but the evidence is not uniform across operating conditions. The reduction was concentrated in the low-load stratum. Under high load, the estimated difference was only 1 ms, and the interval extended from a 12 ms slowdown to a 14 ms improvement. Thus, the aggregate benefit should not be presented as established for high-load operation.

**Why it works:** It contrasts aggregate and stratum effects and uses uncertainty to calibrate the claim.

**Do not overclaim:** Without an interaction analysis or adequate design, do not claim high load definitively 'eliminates' the effect.

## Example C. Qualitative thematic findings with a negative case

**Observed material (invented):** Six of nine interviewed professionals described a notification system as interruptive. Two described it as useful for urgent tasks. One described an adaptation over time. Quotations must come from actual transcripts in real studies; the teaching examples below are paraphrases, not fabricated 'direct quotes'.

**Weak exposition:**

> Participants had different opinions about notifications. Some liked them, and others did not. The theme of interruptions appeared frequently.

**Better argumentative Results prose:**

> Participants described notifications primarily as interruptions to planned work rather than as neutral status updates. Six of the nine interviewees linked notification frequency to unplanned task switching, although two emphasized its value when a message required immediate action. This contrast suggests that perceived usefulness depends on whether the message changes a near-term decision. One participant also reported adjusting notification settings over time, showing that the experience was not necessarily static. These accounts characterize participants' reported experiences; they do not establish a measured productivity effect.

**Why it works:** A theme is substantiated by denominators, contrasting accounts, a potential interpretive condition, and a boundary separating perception from measured performance.

**Do not overclaim:** Do not create direct quotations that cannot be found in the transcript or assert population prevalence from an unrepresentative interview sample.

## Example D. Negative or null finding

**Observed data (invented):** The estimated treatment difference is 0.3 units, 95% CI [-4.2, 4.8] units. The minimum practically important difference is 2 units.

**Weak exposition:**

> The treatment did not affect the outcome, as the difference was not significant.

**Better argumentative Results prose:**

> The study did not provide a precise estimate of the treatment effect. The observed difference was 0.3 units, but the 95% confidence interval ranged from a 4.2-unit reduction to a 4.8-unit increase. Because both potentially meaningful benefit and harm remain compatible with these data, the result does not establish that the treatments are equivalent.

**Why it works:** It reports what the evidence can exclude and avoids mistaking lack of statistical significance for evidence of no effect.

## Example E. Quantitative pattern plus a code-level case

**Observed data (invented):** Among 40 programs confirmed to raise a runtime exception, 15 were labeled 'functionally incorrect' by every evaluated detector. One selected example fails because a tuple has a different length than the unpacking statement expects. Another functionally wrong example is correctly detected by all systems.

**Weak exposition:**

> Fifteen programs were not detected by the models. One program had an error unpacking a tuple. This demonstrates the limitations of language models.

**Better argumentative Results prose:**

> The detectors frequently identified a program as defective without identifying how it failed. For 15 of the 40 programs that raised an exception, every evaluated system instead assigned a functional-error label. In one such program, a tuple-unpacking statement expected more elements than the executed branch returned, producing an exception before a value could be checked for correctness. This trace illustrates the specific diagnostic confusion counted in the aggregate result; it does not, by itself, explain why the detectors made that choice. A contrasting program with a wrong return value was correctly classified by every system, indicating that the shared error was not simply a failure to recognize all defective code.

**Why it works:** Numeric pattern, case trace, scope clarification, and counterexample support a specific diagnostic claim.

**Do not overclaim:** A selected program is not proof of a universal model mechanism. If the actual ground truth permits multiple simultaneous failure labels, the aggregation must reflect that.

## Example F. Avoiding forced five-sentence paragraphs

**Observed data (invented):** A calibration procedure reduced median deviation from 4.1 to 2.7 units on the same devices.

**Good compact result:**

> Calibration reduced the median absolute deviation from 4.1 to 2.7 units across the paired devices (Figure 4). The improvement was consistent in direction for 18 of 22 devices, although four showed no reduction.

This is already useful. It has a comparison, unit, evidence, and exception. **Do not add** 'These findings underscore the critical importance of calibration strategies for reliable measurement systems' merely to make the paragraph look complete.

## Example G. Revising headings

**Descriptive labels:**
- 'Performance Evaluation'
- 'Results for Model A'
- 'Analysis of Figure 3'

**More informative alternatives, if supported:**
- 'Aggregate accuracy masks lower detection of rare events'
- 'Benefit is concentrated in the lower-noise condition'
- 'Evaluators disagree most on borderline cases'

**Caution:** If a venue mandates neutral headings, use descriptive headings but retain the substantive claim in the opening sentence. If the claim is not established, keep the heading neutral.

## Example H. An argument map across three result blocks

**Research question (fictional):** Does an automated reviewer recognize invalid cases reliably?

- **Block 1, measurement context:** The benchmark contains many valid cases, so a high accuracy baseline can arise without any failure recognition.
- **Block 2, primary contrast:** Recall and false alarm rate expose differences hidden by accuracy.
- **Block 3, explanation of diagnostic boundary:** Shared failures and case traces reveal conditions in which the reviewer's output omits or misidentifies the actual failure.

The logic is cumulative. No block is 'Figure 1 then Figure 2 then Table 3' simply because those assets exist.

## Example I. Independent review questions for a paragraph

Paragraph:

> 'Model X is much safer because it has higher accuracy.'

A critical reviewer should ask:
1. Is the outcome actually safety, or classification performance under a benchmark?
2. Is the comparison on the same cases and operational threshold?
3. Is accuracy meaningful given prevalence?
4. What are false negatives and false positives?
5. Is the observed difference stable under uncertainty?
6. Is there evidence of real-world safety impact?

Possible revision if the evidence supports only a descriptive difference:

> 'Model X achieved higher accuracy on the benchmark, but the available measures do not establish a corresponding reduction in safety-critical errors.'
