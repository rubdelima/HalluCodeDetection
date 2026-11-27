# HalluCodeDetection — RQ2 Argumentative Writing and LaTeX Integration Guide

**Audience:** The manuscript **WRITING agent only**. This is not a prompt for the exploration agent.  
**Language of manuscript and all agent artifacts:** English.  
**Target:** *Software Quality Journal* (SQJ), special collection on AI and agentic automation for software testing.  
**Research question:** **RQ2 — To what extent does specialized fine-tuning improve the reliability of code-failure detection?**  
**Stage:** Scientific investigation completed; write using the **validated** RQ2 dossier.  
**Output:** Argument-driven RQ2 subsection in Markdown and integrated LaTeX, supported by publication-ready displays.  
**Strict task boundary:** Write, edit, format, cross-check citations against the approved evidence, and compile. **Do not undertake new scientific analysis.**

## 0. Execution command for the writing agent

> **Execute this guide as an editorial and writing task.** Read the complete validated evidence and writing handoff before drafting. Launch five disjoint writing/presentation subagents **in parallel** (W01–W05). Their output files must not overlap. After they finish, launch W06 for an independent manuscript-level editorial and evidence check, then W07 to integrate the approved material into the actual LaTeX RQ2 section and run final checks. Subagents may themselves delegate bounded *writing* or *formatting* work, but must not delegate analyses or launch training/inference. Do not edit the LaTeX until all sections and display choices have passed the editorial check. Produce a precise delivery report describing files changed, labels/figures included, LaTeX compile status, and unresolved **editorial** issues. Stop when RQ2 is complete; do not rewrite RQ1 or RQ3.

The existing RQ2 draft is **a starting editorial artifact, not a numerical authority**. All its obsolete values and unsupported interpretations must be corrected using the validated handoff. When in doubt about a scientific fact, mark it `NEEDS_EXPLORER` in the internal checklist and omit it from the manuscript until the exploration agent resolves it. Never manufacture a plausible answer.

## 1. Source hierarchy and preflight

Read in this order:

1. `analysis/rq2_evidence_investigation/RQ2-final-validated-evidence.md` — **primary, superseding authority** for all substantive claims, denominators and constraints.
2. `analysis/rq2_evidence_investigation/RQ2-writing-handoff.md` — **approved argumentative sequence**, tables, figures, cases, and editorial corrections.
3. `analysis/rq2_evidence_investigation/synthesis/RQ2-claim-ledger-validated.csv` — traceable support for every claim. Follow its pointers, but do not derive new findings.
4. `analysis/rq2_evidence_investigation/tables/RQ2-conditions-validated.csv`, `RQ2-transitions-validated.csv`, `RQ2-crosswalk-validated.csv`, `RQ2-bootstrap-validated.csv`, `RQ2-cases-validated.csv`, and `RQ2-label-sensitivity-validated.csv` — **approved, machine-readable display data**.
5. Approved case evidence in `analysis/rq2_evidence_investigation/audit_cases/` and `cases/` — check the *revised* case packets, not superseded anecdotes.
6. `analysis/rq2_writing/RQ2-draft.md` and its review — use for prose ideas and continuity; **not** for historical metric values.
7. The current manuscript `.tex`, its `\label`, `\ref`, figure and BibTeX conventions; the approved `02-sqj-writing-guide.md` and the universal `argumentative-results-writing` skill.

**If a file is absent:** Search for it at its real location inside this checkout, report the mismatch, and continue with already validated sources if adequate. Do not assume the data is lost merely because a directory name differs. Do not replace validated evidence with the earlier PDF or draft. Avoid moving analysis files or altering evidence directories.

**Scientific provenance:** RQ2 concerns the Gemma 4 E4B base detector and **four retained fine-tuned checkpoints** evaluated on the **same 1,243 candidate programs**, originating from **113 held-out tasks** (11 candidates each). Three identical detector requests per candidate are unanimous within each of these five conditions, so one candidate is the primary unit. The reference contains **900 `Correct`** and **343 failing** candidates. A `Correct` reference means **passing the available benchmark tests**, not proven universal correctness. The three error labels are **Syntax**, **Runtime** and **Functional**; the detector also predicts `Correct`. Contract mismatches are under Syntax and timeouts are under Runtime in the established protocol. Do not turn either into a new detector output.

### 1.1 The role boundary is inviolable

**The WRITING agent MAY:**
- Read approved source evidence, quote its verified counts, create publication prose, captions, layouts, LaTeX tables, and **presentational plots of already validated columns**.
- Check that a number printed in text matches a number already present in approved evidence; check labels, citations, cross-references, compilation, legibility and editorial coherence.
- Select and abridge approved qualitative examples without altering the code or changing their empirical interpretation.
- Rephrase cautious scientific interpretations *within* the documented evidence.

**The WRITING agent MAY NOT:**
- Recompute classification metrics, re-label data, filter or sample candidates anew, refit confidence intervals, rerun EvalPlus, rerun training, request new model inference, inspect raw data to discover new findings, or make new statistical hypotheses.
- Invent a mechanism inside a model, a threshold change, a causal impact of rationales, or any claims about real-world deployment benefit.
- Treat the four fine-tuned checkpoints as independent repeated trainings of the same treatment.
- Quietly resolve contradictory evidence by choosing whichever figure is more compelling.
- Describe data repairs or earlier versions in the manuscript; the paper presents one coherent protocol.

If the explorer must act again, return an **explicit one-paragraph query** and the relevant file path. Do not self-assign the query.

## 2. Editorial decisions for this writing pass

Make the following decisions as the default; do not delay the draft with a new questionnaire:

- **Primary narrative:** The paired **trade-off in validation decisions**: greater exact agreement and fewer false alarms **alongside** lower failure recall and more missed failures. Exact-set accuracy is a reported metric, **not** a synonym for validation reliability.
- **Comparison design:** Show the Gemma E4B base plus **all four separately named** fine-tuned configurations. They are four retained, distinct conditions; compare them **descriptively**, not as replicate estimates or causal treatment components.
- **Reference rule:** Display the analytical always-`{correct}` rule alongside them to expose class imbalance; avoid saying this rule is a learned detector.
- **Case selection:** Prioritize **RQ2-C01R** (non-fenced false syntax alarm withdrawn), **RQ2-C05** (lost Runtime detection), **RQ2-C06** (shared Runtime diagnostic failure); use **RQ2-C03** if a newly recognized Functional failure strengthens the progression. **Exclude C04** from the main argument because its interpretation depends on underspecified empty-list behavior. C02 is optional with explicit fence/normalization caveat.
- **Scope of uncertainty:** Lead with **paired task-clustered bootstrap** results, not candidate-independent McNemar p-values. Identify all interval comparisons as exploratory and unadjusted for multiplicity.
- **Training provenance:** Do not discuss missing local files, archived trials or recovered checkpoints in the Results narrative. Put any externally relevant reproducibility limitation in the manuscript's limitations/data availability section **only when editing that section is separately authorized**; for this RQ2-only pass, create an internal note for the author. A brief Results limitation that four fine-tuned configurations are not independent training replications is justified.
- **RQ separation:** RQ1 evaluates generalist detection; RQ2 exclusively evaluates Gemma E4B base-to-specialized comparisons; RQ3 evaluates Pyright/static analysis and feedback. Do not repeat RQ1's full model roster or introduce Pyright into RQ2.

## 3. Validated numerical anchors (do not recompute)

These values are **source-controlled claims**, not a request to generate new statistics. Take full-precision display input from validated CSVs. Round consistently and keep exact numerators/denominators for key comparisons.

| Condition | Exact agreement | Macro-F1 | Alert precision | Alert recall | False alarms / 900 correct | Missed failures / 343 failing |
|---|---:|---:|---:|---:|---:|---:|
| Always `{correct}` reference | 900/1,243 = 72.41% | 0.2100 | Undefined (no positive predictions) | 0 | 0 | 343 |
| Gemma E4B base | 575/1,243 = 46.26% | 0.3790 | 319/875 = 36.46% | 319/343 = 93.00% | 556 | 24 |
| Best | 971/1,243 = 78.12% | 0.5255 | 248/378 = 65.61% | 248/343 = 72.30% | 130 | 95 |
| Weighted Macro-F1 | 915/1,243 = 73.61% | **0.5466** | 278/495 = 56.16% | 278/343 = 81.05% | 217 | 65 |
| Balanced Macro-F1 | 797/1,243 = 64.12% | 0.3580 | 239/518 = 46.14% | 239/343 = 69.68% | 279 | 104 |
| Balanced Accuracy | 846/1,243 = 68.06% | 0.3797 | 237/466 = 50.86% | 237/343 = 69.10% | 229 | 106 |

The best configuration improves exact agreement **+31.86 percentage points versus the E4B base**, but only **+5.71 points over the trivial always-correct rule**. Two fine-tuned configurations fall below the trivial rule in exact agreement. The balanced Macro-F1 configuration also falls below the base on Macro-F1. The strongest Macro-F1 among specialized checkpoints belongs to **Weighted Macro-F1**, **not** the Best exact-agreement configuration.

**Two denominators, never one:**
- False-alarm rate is measured among **900 benchmark-passing programs**: 556/900 versus 130/900 for base versus Best.
- Missed-failure rate is measured among **343 failing programs**: 24/343 versus 95/343.
- Alert precision conditions on *predicted alerts*: e.g., base 319/875 and Best 248/378.
- Alert recall conditions on *true failing candidates*: e.g., base 319/343 and Best 248/343.
- Do not combine the correct and failing strata to make one purported "validation error rate" without an explicitly approved measure.

### 3.1 Paired transitions: two noninterchangeable views

For **Best** versus base:

**Exact label-set agreement** across the same 1,243 candidates:
- 469 previously wrong exact-set decisions become exact-set correct.
- 73 previously exact-set correct decisions become wrong.
- Of the 469 corrections, **433** remove false alarms on reference-correct programs, **33** fix the precise type of an already signalled failure, **3** correctly detect an exact-set failure previously missed.
- Among the 73 regressions, **60** are failures correctly detected by base but not by Best. This is an **exact-set** regression characterization.

**Binary alert presence** over the failing stratum:
- **5** failing candidates are newly signalled by Best; only **3** of the 5 become exact-set correct.
- **76** failing candidates lose an alert; **60** of those were correctly detected by base, while **16** already had incorrect error types.
- Therefore failing-candidate alerts fall by 71 net (319 to 248). These 5/76 numbers **cannot** be swapped with the 3/60 exact-set values.

In the correct stratum, **433** false alarms are cleared and **7** are newly introduced, so false alarms fall by **426 net** (556 to 130). Use `RQ2-transition-crosswalk.csv` only to *present these audited totals*; do not derive an alternative new result.

| Variant | Exact corrected | Exact regressed | False alarms cleared | Exact detections lost | New failing alerts | Cleared failing alerts |
|---|---:|---:|---:|---:|---:|---:|
| Best | 469 | 73 | 433 | 60 | 5 | 76 |
| Weighted Macro-F1 | 407 | 67 | 364 | 39 | 10 | 51 |
| Balanced Macro-F1 | 321 | 99 | 290 | 70 | 6 | 86 |
| Balanced Accuracy | 373 | 102 | 340 | 74 | 11 | 93 |

### 3.2 Cluster-aware uncertainty

Task-clustered paired bootstrap: **113 tasks, 10,000 resamples, seed 20261124**, percentile confidence intervals. These intervals come from the **validated file**, not a new calculation:

| Condition vs base | Exact agreement change (pp), 95% CI | Alert recall change (pp), 95% CI |
|---|---|---|
| Best | +31.9 [24.9, 39.1] | -20.7 [-29.8, -12.5] |
| Weighted Macro-F1 | +27.4 [21.2, 33.9] | -12.0 [-20.5, -4.3] |
| Balanced Macro-F1 | +17.9 [11.1, 24.5] | -23.3 [-33.5, -13.8] |
| Balanced Accuracy | +21.8 [14.7, 28.8] | -23.9 [-34.5, -14.0] |

Precision and missed-rate intervals are also provided in the validated bootstrap table. **All above intervals exclude zero** for the assessed contrasts; the analysis is exploratory, comprises sixteen unadjusted comparisons, and does not isolate the causal effect of training ingredients. The **McNemar p-values are descriptive only**, not valid task-clustered evidence. It is acceptable, often preferable, **not to print the McNemar p-values at all** in the main RQ2 prose.

### 3.3 Failure class nuances

- **Runtime** recall: base **26/79 (0.3291)**; Best **22/79 (0.2785)**; Weighted **26/79 (0.3291)**; the balanced variants **11/79 (0.1392)** and **12/79 (0.1519)**. None exceeds the base.
- **Syntax**: only **17 positive candidates**; Weighted identifies **12/17** but produces **50 Syntax false positives**; both balanced variants **never predict Syntax**, so their Syntax precision is **undefined**, not zero, while recall is zero.
- **Functional** and `Correct` class contrasts must be copied from the approved per-class file if included; never infer them from binary alert totals. Multilabel coexistence between Runtime and Functional is preserved.
- Timeouts are a Runtime subtype and should not be described as Python exceptions. The validation dossier notes that inputs for **17 timeouts** are not stored; do not claim code-level mechanisms for them without verified packets.

## 4. Argumentative architecture (guide the reader from decision quality to failure risk)

Use **four logical movements**, which may be subsections or coherent groups of paragraphs. Do not force a five-sentence paragraph template or duplicate the same number in three places.

### Movement A — Agreement improves while failure sensitivity declines

**Question:** Why is the attractive accuracy gain not a complete indicator of detector reliability?

**Evidence sequence:** paired same-candidate base/retained-checkpoint performance → 72.41% always-correct reference → Best versus Weighted discrepancies in Exact and Macro-F1 → alert precision and recall opposite movements → clustered intervals.

**Desired synthesis:** Within this validation cohort, fine-tuned checkpoints produce higher exact agreement but lower sensitivity to failing programs. This is **observed output behavior**, not evidence that the models internally "raise a threshold," "trust the code more," or "reason differently." Do not assert that specialization *improves* detection unconditionally.

### Movement B — What was corrected and what was sacrificed?

**Question:** Which *paired* decisions account for the change?

**Evidence sequence:** 469 exact corrections and 73 regressions for Best → 433 cleared false alarms versus only 3 newly exact failing detections → separate binary 5 newly signalled versus 76 cleared → false alarms and missed failures with different denominators → breadth across tasks/generators as supporting observation (93 of 113 tasks; all 11 generators; largest generator 10.87%).

**Desired synthesis:** The improvement in exact agreement is primarily associated with removal of alarms on benchmark-passing candidates; its cost is more failing candidates classified without an alert. Be careful not to say the transition tally demonstrates a psychological or model-internal mechanism.

### Movement C — Persistent category-level limitations and qualitative cases

**Question:** Which failure categories remain difficult, and can examples expose the diagnostic consequences?

**Evidence sequence:** Runtime recall never rises → two configurations suppress Syntax predictions → one example of a corrected false warning, a lost Runtime warning, and a shared misdiagnosis; optionally a newly recognized Functional failure.

**Desired synthesis:** The metric changes have observable code-level consequences. Case examples illustrate the *types* of shifts found in aggregate; they do not prove prevalence by themselves.

### Movement D — Answer RQ2 with bounded implications

**Question:** To what extent is fine-tuning useful for automated failure validation, and what remains unproven?

**Evidence sequence:** compare four retained operating outcomes; discuss different priorities (fewer false alarms vs missed failures) without inventing application-level costs; infer a **context-dependent selection implication**, not a deployment recommendation or causal conclusion.

**Desired synthesis:** Specialized detectors can substantially reduce unwarranted alerts under the benchmark, but they trade away part of the base detector's failure recall. Where missing defective code is costly, exact agreement alone is insufficient to select a model. This is an evidence-limited interpretation, not a tested industrial workflow.

### 4.1 Writing style rules

- Begin major paragraphs with an **empirical claim or contrast**, not with "Table X shows ..." or "Figure Y presents ...".
- After the claim, provide the smallest decisive set of measurements, connect them logically, then state only the conclusion licensed by them.
- Interpret comparisons, not an invented internal learning process. Write **"Best emits fewer alerts"**, not **"Best becomes more confident that code is correct"**.
- Use natural rhetorical variety; don't repeat "These findings highlight...", "This suggests that..." or "Taken together..." as default closings.
- Avoid generic textbook motivation or claims about general LLM advantages. Keep references to the actual generated-code validation setting.
- No **em dash**, no hype, no "first study," no "robustly generalizes," no unsupported statistical significance language.
- Cite figures/tables near their first substantive use, not only in captions. Every figure or table must earn its space by adding a distinct evidentiary purpose.
- Keep the Results section empirically argumentative, not a long review of related work or a speculative Discussion.
- Treat relevant failures and negative results with equal prominence as improvements.

**Bad example (do NOT copy):** "Table 4 shows that Best has 78.1% accuracy, Weighted has 73.6%, and Balanced Accuracy has 68.1%. Figure 5 shows their precision and recall. The fine-tuned models are therefore more reliable."

**Acceptable structure, illustrating reasoning only:** "The ranking by exact agreement does not carry over to failure recall: Best has the highest exact-set score, whereas Weighted retains more of the base model's failure alerts. This matters because a validation component that misses defective candidates can look strong on a cohort dominated by benchmark-passing programs. [Insert the verified paired comparison and references.]"

The model must write **original phrasing**, rather than copy examples or the original draft mechanically.

## 5. Qualitative evidence and how to write case studies

Qualitative examples must make a quantitative pattern **comprehensible**, not simply decorate a table. Include only source-verified task context, excerpt, erroneous behavior, and labels.

| Case | Source fact | Legitimate use | Editorial restriction |
|---|---|---|---|
| **RQ2-C01R**, MBPP/238, `qwen2.5-coder:32b` | Non-fenced solution passes 105/105 tests; base says `syntax`, all four fine-tunes say `correct` | Clean example of **withdrawn false syntax alert** under the benchmark | Use this instead of the superseded fenced C01; don't call every fence a harmless syntax false alarm |
| **RQ2-C05**, MBPP/391, Devstral | Genuine `IndexError` reference; base says `runtime`, all four fine-tunes say `correct` | **Lost detection** after specialization | Don't speculate that fine-tunes failed to simulate a particular input unless packet proves it |
| **RQ2-C06**, MBPP/227, `qwen2.5-coder:32b` | `AttributeError` reference; base says `functional`, all four fine-tunes say `correct` | **Shared Runtime blind spot / diagnostic changes** | **None of the five gets the true class**; suppression of an incorrect Functional alert is not correct Runtime detection |
| **RQ2-C03**, MBPP/794, GLM-4.7 Flash | Functional reference, 50 failures; base says `correct`, Best and Weighted say `functional` | **Counterexample: a newly recognized failure** | Only cite authenticated failing inputs `aabAbbbc` and `accddbbjjj`; exclude the spurious empty-input evidence line |
| **RQ2-C02**, MBPP/592, Qwen3 Coder | 106/106 tests; base `functional`, four fine-tunes `correct`, response fenced | Optional secondary false alert example | Must disclose raw-text versus normalized-code asymmetry if discussing why the base warned |
| **C04**, HumanEval/35 | Oracle passes candidate, but `max([])` raises on empty list not excluded in specification | **Omit by default** | Do not use as a clean hallucinated failure or clean false alarm |

**Case presentation standard:**

1. Open with the **error behavior** or judgment contrast that matters.
2. Include a short, exact **code excerpt** from the audited case packet; do not silently fix code formatting or fabricate a failing input.
3. Identify the **reference behavior** (pass count, exception or wrong result) and the **base versus retained-checkpoint labels**.
4. Explain what this case shows **and cannot show**; a single case cannot prove a general mechanism or prevalence.
5. Link back to the relevant aggregate figure/table. If space is tight, use 2–3 examples in the main paper and put additional verified cases in supplement.

No image is required for a code excerpt. Prefer a small LaTeX `lstlisting`/`verbatim` or concise case table if it communicates the contrast more clearly. Do not use generic illustrations of models or software as "figures."

## 6. Tables and figures: concrete editorial plan

Produce **only supported, publication-purposeful displays**. The source package already contains validated CSVs. Selecting display dimensions and formatting is editorial work; computing new scientific metrics is not.

### 6.1 Mandatory display candidate: performance and risk table

Build a table with six rows: always-`{correct}` reference; Gemma E4B base; Best; Weighted Macro-F1; Balanced Macro-F1; Balanced Accuracy.

Columns: `Exact`, `Macro-F1`, `Alert precision`, `Alert recall`, `False alarms / 900`, `Missed failures / 343`.

Source: `tables/RQ2-conditions-validated.csv`.

Caption must state **1,243 candidate programs from 113 tasks**, exact-set agreement and the positive meaning of an alert. Explain that baseline alert precision is **undefined** because the always-correct rule raises no alerts. Consider marking base and rule distinctly, and do not automatically bold every highest value as if all objectives pointed the same way.

### 6.2 Recommended display: paired-decision transitions

A table or figure should distinguish:
- **Exact-set transitions:** previously wrong → exact correct, previously exact correct → wrong, plus subtypes such as 433 withdrawn false alarms and three newly exact failing detections.
- **Binary alert transitions:** 5 failing candidates newly signalled and 76 cleared for Best; 433 false alarms removed and seven newly added in correct candidates.

Source: `tables/RQ2-transitions-validated.csv` and `tables/RQ2-crosswalk-validated.csv`.

**Never** put exact-set and binary transitions into one stacked bar with a single shared denominator. Use separate panels or one clearly labeled grouped table. If the main performance table plus prose adequately presents the contrast, reduce rather than add a redundant graphic.

### 6.3 Optional figure: Precision × Recall

Plot the five observed conditions with **no extrapolated curve**. Include the base and four fine-tuned configurations; omit the always-correct rule from the plot (precision undefined) or mark it in a separate note, **not** as a normal point at (0,0). Source: `tables/RQ2-conditions-validated.csv`.

Label axes `Failure-alert recall` and `Failure-alert precision`. Describe comparison as *retained configurations*, not a full optimization curve or calibrated precision–recall sweep. Use visual differentiation that prints in grayscale.

### 6.4 Recommended qualitative display

Choose either a **compact case table** (case ID, failure evidence, base decision, fine-tuned decisions, interpretive role) or one **short code excerpt panel**, ideally using RQ2-C01R, C05 and C06. If RQ2-C03 is added, distinguish new failure recognition from exact-set improvements. Source: `tables/RQ2-cases-validated.csv` and approved packets.

### 6.5 Presentational quality

- Use only validated values from canonical CSV columns; never guess missing confidence intervals, counts or support.
- Standardize precision (e.g. 1 decimal for percentages, 3 decimals for F1) and numerator/denominator annotation.
- Use suitable Springer single/double-column sizing; avoid illegible font or overfull tables.
- Prefer vector PDF for plotted scientific displays, with accessible labels; no decorative graphics.
- Caption must define what is measured and the denominator, not offer unsupported interpretation.
- Every table/figure requires a LaTeX `\label` and citation in relevant prose; do not use duplicate labels or break the existing figure numbering.
- If two elements answer the same question without adding information, keep the stronger one.
- Record the link from each display to its validated CSV or case packet in the internal evidence map.

## 7. Multi-agent execution plan (maximum safe parallelism)

Use **seven specialized subagents**, with a primary parallel wave of **five**. No subagent may edit another's draft file. The lead must communicate common definitions and validated numbers before dispatch. Each task is a **writing or presentation** task, not a data investigation.

### Wave 1: W01–W05 concurrently

**W01 — Core reliability narrative**

Write **Movement A** in English Markdown. Build an argument around the difference between exact agreement and failure-alert sensitivity. Incorporate the trivial rule, four separate configurations, and task-clustered interval framing. Do not summarize all rows mechanically. Output `analysis/rq2_writing/parallel/W01-reliability.md`, followed by an evidence-reference checklist. Do **not** change the manuscript.

**W02 — Paired decisions and differential risk**

Write **Movement B**, explaining why 469 exact corrections do not mean 469 newly detected defects. Maintain separate exact-label and alert-presence counts; include denominators of 900 correct and 343 failing. Interpret the risks as outcomes of observed labels, not latent model mechanisms. Output `.../W02-paired-decisions.md` and a list of evidence table citations.

**W03 — Category weaknesses and qualitative cases**

Write **Movement C**, combining Runtime, Syntax and representative case packets. Use verified code excerpts; explain the lost detection in C05 and shared blind spot in C06, plus C01R as a corrected false alarm. Optionally show C03 as a counterexample. No fresh selection or ad hoc execution. Output `.../W03-categories-cases.md` and the chosen code excerpt locations.

**W04 — Bounded answer and scope**

Draft **Movement D** and a brief RQ2 response. Articulate utility conditional on validation priorities, without assuming deployed testing costs or causes of training gains. Describe constraints proportionally; avoid an abstract conclusion resembling an introduction. Output `.../W04-rq-answer.md` plus a claim/support outline.

**W05 — Displays, captions, publication layout**

Prepare **publication-ready LaTeX table snippets and/or plotted figures** from the validated display CSVs. This role may *format and plot existing numbers*, not calculate new results or select data anew. Prepare source→display mapping, captions with denominators and labels, and a recommendation for what should go into main text versus supplement. Output `.../W05-display-plan.md`, `.../tables/`, and `.../figures/`. Do **not** insert into the manuscript or modify evidence CSVs.

### Wave 2: W06 independent editorial reviewer

After all five finish, W06 reviews the **combined proposed narrative and displays** independently, cross-checking statements with the **already validated** dossier. Its purpose is *editorial verification*, not scientific discovery. Produce `analysis/rq2_writing/parallel/W06-editorial-review.md` with PASS/REVISION/BLOCKER for:

- scientific claim matches a previously validated finding;
- exact-set and binary alert counts are kept apart;
- 900/343 denominators are maintained;
- trivial baseline 72.41% and Macro-F1 0.2100 are correct;
- no out-of-date drafts, MacNemar-as-proof, causality or speculation;
- valid case IDs and no C04 mischaracterization;
- class supports, undefined precision, and bootstrap qualifications are correct;
- non-repetitive argumentative flow, without table narration;
- no overlap or contradictions with RQ1/RQ3;
- all figures/tables have a distinct function and fully grounded caption.

If an issue is **editorial**, return it to its responsible writing subagent for correction. If **evidential**, tag `NEEDS_EXPLORER` and do not invent a resolution. A second review pass may be delegated if needed, but do not create a new research team.

### Wave 3: W07 final integrator and LaTeX editor

Only after W06 approval, W07:

1. Determine the **existing RQ2 section boundaries** in the actual source. Preserve its `\label`, numbering and references; inspect before editing. If RQ2 exists in `main.tex` or an `\input{...}` file, edit that actual source rather than creating a disconnected alternative.
2. Integrate W01–W04 as **one coherent argument**, not four pasted essays. Remove repeated denominators when understood, redundant claims and prefabricated endings; retain essential evidence close to the corresponding claim.
3. Insert the approved tables/figures and case excerpts from W05, ensuring captions, numbering and references are consistent.
4. Keep the rest of the manuscript intact. No changes to RQ1/RQ3, methods, ground-truth algorithms, training scripts or other evidence files.
5. Update only the references required by RQ2 and only using existing verified BibTeX entries; never fabricate bibliographic metadata.
6. Compile using the project's real compiler/build commands, preserving the appropriate engine. If compilation is impossible because dependencies/assets are absent, report exact blocker and do not claim success.
7. Run mechanical checks: unresolved refs, missing figures, duplicate labels, overfull boxes, undefined citations, no em dashes in newly authored text, no old figures contradicting corrected values, and no numeric strings copied from the obsolete draft.
8. Deliver the diff (or change summary) and a manuscript-ready RQ2 with an internal claim-to-evidence map.

The lead agent gives final sign-off **only** after verifying W06 decisions, W07 integration boundaries and output paths.

## 8. Suggested deliverable layout

```text
analysis/rq2_writing/
  parallel/
    W01-reliability.md
    W02-paired-decisions.md
    W03-categories-cases.md
    W04-rq-answer.md
    W05-display-plan.md
    W06-editorial-review.md
    tables/
    figures/
  RQ2-final-argument-map.md
  RQ2-final-writing-review.md
  RQ2-latex-integration-report.md

# And the existing real .tex file containing RQ2 is updated in place,
# only after the writing and editorial verification have passed.
```

If the repository already follows a different conventional structure for draft or figure assets, preserve it. Paths above are suggested artifact names, not evidence that they already exist.

## 9. Non-negotiable final editorial acceptance gates

### Evidence fidelity

- [ ] No number is taken solely from the superseded original PDF or obsolete RQ2 draft.
- [ ] Every central numerical statement appears in the validated report, tables or claim ledger.
- [ ] Candidate count = 1,243; task count = 113; correct = 900; failing = 343.
- [ ] All five observed Gemma conditions plus the analytical always-correct reference are correctly distinguished.
- [ ] Base→Best: Exact 575→971; false alarms 556→130; missed failures 24→95; alert recall 319/343→248/343.
- [ ] Best exact corrections 469, regressions 73; 433 corrected false alarms, 33 error retypings, three newly exact detections.
- [ ] Best binary changes: five newly signalled failures versus 76 lost failing alerts; do not confuse with 3/60 exact-set figures.
- [ ] Trivial baseline: exact 900/1243 = 72.41%; Macro-F1 0.2100; alert precision undefined.
- [ ] Clustered bootstrap uses 10,000 resamples grouped by 113 tasks; never treat 1,243 candidates as independent inferential units.
- [ ] Missing RQ2 train provenance is not invented; no label-only or rationale ablation is implied.
- [ ] No trained checkpoint is misdescribed as an independently replicated experiment.

### Scientific reasoning

- [ ] The section **answers RQ2**, not merely ranks four models.
- [ ] Every major paragraph advances a defensible comparison, tension or exception.
- [ ] Improvement in exact-set agreement is not asserted as unconditional improvement in failure detection.
- [ ] Both kinds of undesirable decisions, false alarms and released failures, receive meaningful attention.
- [ ] Qualitative cases include a withdrawn false alarm and a missed Runtime failure; include a shared blind spot or a verified newly detected error when useful.
- [ ] A case is not used to infer population prevalence without the aggregate evidence.
- [ ] No unsupported internal mechanism, threshold, reasoning, confidence or causal explanation.
- [ ] No claims that EvalPlus passing means universal program correctness.
- [ ] The conclusion is bounded to one family, held-out Python tasks, this oracle, and the four retained training configurations.
- [ ] Absence of tool-feedback effects in RQ2 (belongs to RQ3).

### Presentation and build

- [ ] The main table includes all conditions and the properly annotated trivial reference.
- [ ] Each displayed visual has a unique argument and verified numbers, with distinguishable denominators.
- [ ] Approved case IDs and code excerpts are exact; C01 superseded and C04 omitted or carefully qualified.
- [ ] No explanatory em dashes, boilerplate summaries, excessive `Table X shows` openings or unexplained abbreviations.
- [ ] Stable LaTeX labels, correct inline `\ref`/`\cite`, no missing assets, compilation attempted and status accurately reported.
- [ ] Only RQ2 and its necessary presentation assets are modified; no RQ1/RQ3 rewrite.

## 10. Required terminal report from the writing agent

Return a concise structured message identifying:

1. The actual `.tex` path changed and the exact section boundary edited.
2. The final RQ2 narrative outline and the central scientific answer in **two or three sentences**, in the agent's own words.
3. Which tables and figures were added, their filenames and which approved CSVs/packets support them.
4. The selected qualitative case IDs and what each illustrates.
5. W01–W07 deliverables and their review status, including any delegated children.
6. Whether the LaTeX successfully compiled, with the command and resulting PDF path if produced.
7. Remaining **editorial** issues, or explicit `NEEDS_EXPLORER` items requiring scientific follow-up.

**Stop.** Do not proceed to RQ3, change the abstract or conclusion, or request more analyses unless the author separately approves that next step.
