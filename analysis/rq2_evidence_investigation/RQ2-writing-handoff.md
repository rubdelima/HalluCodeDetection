# RQ2 writing handoff

For the writing phase. Contains only validated findings and recommendations; no manuscript prose.
Source of truth for every number: `RQ2-final-validated-evidence.md`, `tables/` and
`synthesis/RQ2-claim-ledger-validated.csv`.

## 1. Validated findings

1. **Exact agreement rises, sensitivity falls.** 575/1,243 (46.3%) to 971/1,243 (78.1%) for the
   best variant; alert precision 0.3646 to 0.6561; alert recall 0.9300 to 0.7230; missed failures
   24/343 (7.0%) to 95/343 (27.7%). Task-clustered intervals exclude zero.
2. **The gain is withdrawn false alarms, not new detection.** Of 469 exact corrections, 433 clear a
   false alarm, 33 retype a flagged failure and 3 fix a missed failure exactly. The binary alert
   view adds 5 newly signalled failing candidates while clearing 76.
3. **Regressions are lost detections.** 60 of 73 regressions are failures the base detected and the
   fine-tune clears; 76 alerts are lost in total on failing candidates.
4. **Macro-F1 does not follow exact agreement.** 0.3790 to 0.5255 (best) or 0.5466 (weighted); one
   variant is below the base at 0.3580.
5. **Runtime is the persistent weakness.** Recall 0.3291 (base), 0.2785 (best), 0.3291 (weighted),
   0.1392 and 0.1519 (balanced); no variant exceeds the base.
6. **Syntax behavior is design-dependent.** The weighted variant keeps 12/17 syntax recall with 50
   false positives; both balanced variants emit no syntax (precision undefined).
7. **The trade is broad.** Corrections cover 93 of 113 tasks and all 11 generators; the largest
   generator accounts for 10.87% and the top five tasks for 11.3%.
8. **The trivial floor is 72.41% exact and 0.2100 macro-F1.** The best variant adds 5.71 points of
   exact agreement over answering `{correct}` everywhere, and two of the four fine-tunes remain
   below that floor (64.12% and 68.06%).
9. **Measurement notes.** Replicas are unanimous for these five conditions; one candidate carries
   an out-of-vocabulary `range` prediction with no effect; training provenance is verified for two
   fine-tunes and absent for the two balanced ones.

## 2. Candidate argument structure

1. **Start from the operating point, not the leaderboard.** Fine-tuning does not raise a general
   capability score; it moves the boundary between accusing and clearing. Lead with the paired
   change on the same 1,243 candidates.
2. **Show the mechanism split.** 433 clears against 3 new exact detections is the crux. Use the
   binary-alert view only to show that the alert direction is the same (5 in, 76 out), never as if
   it were the exact-set count.
3. **Price the trade.** False alarms fall from 556 to 130 of 900; missed failures rise from 24 to 95
   of 343. Keep the two denominators explicit; do not combine them.
4. **Name the persistent weakness.** Runtime recall does not move; two variants abandon syntax;
   functional recall falls while correct recall rises.
5. **Ground it in three or four cases.** One withdrawn false alarm (RQ2-C01R), one lost detection
   (RQ2-C05), one shared runtime miss (RQ2-C06), optionally one new detection (RQ2-C03).
6. **Bound the claim.** One model family, four non-replicated checkpoints, no ablation of training
   ingredients, one oracle. The result is about behavior under this oracle, not deployment.

## 3. Recommended tables

**Table 1 (main).** Five conditions plus the always-correct reference row: Exact, Macro-F1, alert
precision, alert recall, false alarms of 900, missed failures of 343. Source
`tables/RQ2-conditions-validated.csv`. Caption must state n=1,243, 900 correct, 343 failing, and that
the reference row has undefined alert precision.

**Table 2 (transitions).** Exact corrected, exact regressed, net; then cleared false alarms, lost
detections, newly signalled failures, cleared alerts. Source `tables/RQ2-transitions-validated.csv`.
Caption must state that the first block is exact-set and the second binary alert, with disjoint
stopping rules.

**Table 3 (cases).** RQ2-C01R, C02, C03, C05, C06: reference, base label, fine-tuned labels,
mechanism. Source `tables/RQ2-cases-validated.csv`.

Optional supplementary table: clustered intervals (`tables/RQ2-bootstrap-validated.csv`) and
label sensitivity (`tables/RQ2-label-sensitivity-validated.csv`).

## 4. Recommended figures

**Figure 1.** Paired transition diagram or two stacked bars, one per analysis: exact-set changes
(withdrawn false alarm, retyped failure, newly exact failure, lost detection, new false alarm) and,
separately, binary-alert changes on failing and correct strata. Do not put both analyses in one
stacked total. Data: `tables/RQ2-transitions-validated.csv` and `tables/RQ2-crosswalk-validated.csv`.

**Figure 2.** Precision versus recall for the five conditions, annotated with each condition's
retention objective and denominators. Data: `tables/RQ2-conditions-validated.csv`.

**Figure 3 (optional).** Case panel with one code excerpt, the base and fine-tuned labels, and one
verified failing input for RQ2-C01R, RQ2-C05 and RQ2-C06.

## 5. Wording constraints (binding)

- Do not describe internal mechanisms (propensity, evidence use, reasoning, threshold). Describe
  labels and counts.
- Do not combine changes on the 900 correct and the 343 failing strata under one denominator.
- Do not present McNemar p-values as decisive; cite the clustered intervals and label them
  exploratory.
- Do not call C01 a clean false syntax alarm; use RQ2-C01R or state the contract caveat.
- Do not quote the empty-input evidence line for C03.
- Do not say C06 improves exact agreement; all five conditions are wrong there (base functional,
  four fine-tunes correct, reference runtime).
- Do not attribute gains to teacher rationales, weighting or balancing; no ablation exists.
- Do not describe the four variants as replications or as a causal comparison of designs.
- Do not mention repaired data, previous versions or historical decisions in the article.
- Every percentage carries numerator and denominator and the candidate unit.

## 6. Corrections required in the existing draft (`../rq2_writing/RQ2-draft.md`)

The draft is not to be edited in this phase; when writing resumes it needs:

1. the trivial-baseline macro-F1 (0.25 should be 0.2100);
2. the generator breadth sentence (11 of 11, not 10 of 11; 10.9%, not 18.1%);
3. the binary-alert distinction in section 2 (5 newly signalled versus 3 newly exact; 76 cleared
   versus 60 lost detections);
4. the C01 replacement and the contract caveat;
5. the C03 artifact caveat;
6. the C04 qualifier;
7. the C06 sentence;
8. removal of mechanism language (propensity, better evidence use);
9. the clustered-interval framing instead of McNemar as proof.

## 7. Decisions for the researcher

1. Primary emphasis: paired change in exact agreement (with the trade) or alert behavior
   (precision versus recall). Both are validated; the first is closer to the existing RQ1 metric.
2. Fine-tuned variants: one treatment with a range across designs, or four rows. The second is
   defensible because the four are different designs, but it invites causal reading.
3. C04: keep with the qualifier or replace with a non-fenced case.
4. Whether to report the training-provenance limitation in RQ2 or only in the data-availability
   statement.

## 8. Blocked or not evaluable

- Rationale-only contribution: not evaluable without an ablation.
- Balanced-model training verification: no local trial, metric or checkpoint record.
- Causal effect of any individual training ingredient: not identifiable from these runs.
- Deployment or real-world validation claims: outside the evidence.
