# Review Assessment

*Manuscript: "Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback" (target: Software Quality Journal, special issue on AI and agentic-based automation for software testing)*

## Synopsis of the paper

The manuscript treats a small language model's (SLM) judgment of a generated Python program as a validation signal that arrives before the reference tests run. Using EvalPlus candidates (563 tasks, 6,193 candidates), it measures that signal against execution-derived labels (Syntax, Runtime, Functional, Correct) on a task-held-out cohort of 1,243 candidates from 113 tasks. It asks three questions:

- **RQ1:** How well do 14 general-purpose SLMs detect and diagnose failures?
- **RQ2:** What does fine-tuning a Gemma 4 E4B model on teacher rationales change? Four retained checkpoints are compared with the base.
- **RQ3:** What do compiler and Pyright diagnostics add, standalone, as fixed combinations, as input feedback, and inside single-agent and dual-agent revision loops?

The headline findings are that an always-Correct rule matches 72.41% of reference label sets (Table 4). Runtime failures are rarely named. Specialization cuts false alarms (556→130 of 900) while raising missed failures (24→95 of 343) (Table 5). Static feedback corrects 1,631 exact judgments and regresses 1,896 (Fig. 2). Revision is net positive within its cohorts (Table 8).

## Summary of Review

The study is built on a sound base: a task-disjoint split, an execution oracle, paired transition counts, and unusually candid reporting of the paper's own limits. I recomputed the pooled alert counts (8,486 alerts, 3,455 supported), the Table 5 deltas, the Table 6 decomposition and the Fig. 2 totals, and they reconcile.

The main problem is that the paper has no single thesis and some headline conclusions outrun the evidence. The RQ2 interpretation ("a trade, not an improvement") is not supported by the analysis provided. Several RQ3 results may reflect measurement artefacts rather than properties of static analysis. The revision experiment is only loosely connected to the detection question. I found no Fatal issue, but the Major issues below directly affect the central claims.

## Strengths

- **Clean evaluation unit and split.** Candidates are matched across all conditions, and the split is by task (Table 3). Clustering is acknowledged with an ICC of 0.3995 and a design effect of 4.995 (Sec. 5.2.1).
- **Useful baseline and reporting.** The always-Correct rule and the separation of false alarms from missed failures prevent exact-set accuracy from being read as validation quality (Tables 4–5).
- **Transition-level analysis.** Corrected versus regressed counts (Table 6, Fig. 2) are more informative than aggregate deltas. The caution that the 5/76 and 3/60 pairs are different quantities is well made.
- **Candor.** The paper states the missing label-only ablation, the missing iteration-only control, and the aggregation mismatch between feedback and no-feedback.
- **Concrete cases.** MBPP/427, HumanEval/1 and MBPP/238 make the mechanisms visible.

## Weaknesses

### Major: Headline claims outrun the evidence, and the thesis is diffuse

- The abstract concludes that "Detecting and repairing failures require different evidence." No direct evidence found in the manuscript. Detection and revision run on different cohorts, metrics and protocols, and the detector is not in the revision loop at all (Sec. 4.6.2).
- The claim that agreement "is by itself no evidence of a correct verdict" (Sec. 1) rests on 18 wrong unanimous verdicts (Sec. 5.1.4). The number of unanimous verdicts is not reported, so the error rate of unanimity cannot be judged.
- The "small" qualifier does little analytic work. The 552B and 309B hosted comparators sit on the same frontier (Fig. 1), so the finding concerns execution-free validation generally rather than SLMs specifically. "SLM" also stretches to 35B (Sec. 4.1).

### Major: The RQ2 interpretation is unsupported in both directions

- The base (E4B IT) is the extreme high-recall, low-precision point in the roster (93.0% recall, 556 false alarms). Moving away from it is the expected effect of any shift toward predicting Correct. The paper cannot say whether specialization changed the operating point or improved discrimination.
- A crude derived check shows the stakes. Using alert recall minus false-alarm rate from Tables 4–5, the base scores 31.2, the Best checkpoint 57.9 and Weighted 56.9. The strongest SLM in Table 4 (Muse Glimmer) scores 51.3 and GPT-OSS 50.6. On this view a 4B-class specialized model beats every general SLM and both hosted comparators, which is the opposite of the "trade, not improvement" framing. This is a single-threshold summary and needs task-clustered intervals. It still shows the current narrative is not established.
- False alarms are not decomposed by predicted label. The MBPP/238 case (Sec. 5.2.3) suggests part of the base's 556 false alarms are format-driven Syntax alerts on fence-less responses, which a fine-tuned model could learn away without improving code reasoning.
- The Optuna search size and how the four checkpoints were "retained" are not reported.

### Major: RQ3 conclusions are exposed to measurement artefacts

- **Circular compile result.** The Syntax label is defined by compilation failure (Table 1), so compile "detecting" 17/17 with no false alerts (Table 7) is close to tautological. Sec. 5.3.1 also states that one of the 17 compiles under the current extractor, so the archived 17/17 is not reproducible with the present pipeline.
- **Pyright configuration.** The HumanEval/1 example shows Pyright flagging `List` as undefined because the harness-supplied imports were absent. The 136 regressions on unsupported Runtime diagnostics (Sec. 5.3.3) may be dominated by this setup artefact. No breakdown by diagnostic group is given.
- **Avoidable confound.** The feedback versus no-feedback comparison differs in aggregation (Sec. 4.6.1). Because reruns are identical calls, using one response in the baseline would remove this confound at almost no cost.
- **Missing uncertainty.** The −1.07 pp mean change and the 1,631/1,896 counts have no task-clustered intervals, although Sec. 3.6 promises them. Pairs are clustered by task and by detector.
- **Heterogeneous average.** The "20 detectors" are never enumerated; by arithmetic they are 14 SLMs, 2 hosted models and 4 specialized checkpoints. Means across that set (Table 7, Sec. 5.3.2) do not describe SLMs.

### Major: The revision experiment cannot support its stated reading

- There is no iteration-only control, so net gains of +3.64 and +6.51 pp (Table 8) belong to an undifferentiated bundle of diagnostics, instructions and retries. Fresh temperature-1.0 samples would also produce fail-to-pass and pass-to-fail transitions on their own.
- Initial and final outcomes come from different extraction versions with unknown sensitivity (Sec. 5.3.4, Threats). Because a delivery-contract mismatch counts as Syntax (Sec. 3.2), a formatting fix would register as a "correction".
- Single-agent versus dual-agent differences are confounded by stopping rules (985 versus 405 runs hitting the cap). This section adds length without answering a detection question.

### Major: The evaluation framing is weaker than the paper's own recommendations

- The abstract and Sec. 1 emphasize that most SLMs fall below the always-Correct floor, yet Sec. 5.1.1 concedes that exact-set rewards silence. The headline therefore leans on a metric the paper itself discredits.
- Table 4 has no confidence intervals, and some rankings differ by a few candidates (Gemma 4 31B clears the rule by 5).
- The paper calls for risk-sensitive evaluation but supplies no cost-sensitive analysis, even a parametric one. It also never argues for a deployment scenario. Function-level EvalPlus tests are cheap to run, so a reviewer will ask why the validator is needed. Cost and review effort are explicitly unmeasured (Sec. 5.1.3).

### Major: The diagnosis construct is partly non-identifiable from reading code

- Runtime and Functional manifestations of one defect depend on the input. This is visible in 25 candidates carrying both labels, 17 of 79 Runtime positives being timeouts, and the Runtime failure on a plus-suite input in MBPP/391.
- The paper's own numbers show Functional acting as the default for any detected failure: on the 54 Runtime-only candidates, 435 of 756 judgments say Functional (Sec. 5.1.2). "Runtime is the systematic weakness" is therefore partly a label-schema finding. The breakdown also does not add up: 147+435+152 = 734, leaving 22 of 756 judgments unaccounted for.
- Unanimous errors such as HumanEval/103 (951/951 tests pass, all 14 say Functional) are not manually audited against test adequacy.

### Minor: Configuration and reliability language

- Quantization and backends differ across models, and reasoning modes were disabled only "where the runtime exposed the option" (Secs. 4.1 and 6). Cross-model rankings are therefore confounded.
- At temperature 0, all 6,215 RQ2 cells are unanimous (Sec. 5.2). "Judged three times" adds nothing, and run-to-run reliability is never measured, so "reliably" in the title is undefined.
- Parse-failure and empty-prediction rates per model are not reported (Sec. 3.3).

### Minor: Presentation and references

- The front matter still contains placeholders (p. 1). Internal jargon ("Phase 5", "archived", "retained", "Best") leaks into the text. The "16 contrasts" (Sec. 5.2.1) are undefined.
- Table 7 precision (0.483) is not the ratio of the reported mean TP and FP (243.85/552.0 = 0.442). It is presumably a mean of per-detector ratios and needs a note.
- The Qwen Team (2026) reference is titled "Qwen3.8-Max" while the study uses a 27B model. The MiMo URL points to an "-RL" variant. Kowalczuk et al. is dated 2027 but published online in November 2026.
- Caveats repeat across Methods, Results, "bounded answer" paragraphs and Threats, which dilutes the argument.
- Related work frames the gap as a conjunction ("jointly, on matched candidates", Sec. 1), which is a fragile novelty claim.

## Suggestions for Improvement

1. **Pick one thesis and cut to match.** A defensible version: *execution-free validators of generated code sit on a recall–false-alarm frontier. Specialization moves a small model on or beyond that frontier, and static feedback is not a free improvement.* Make binary detection the primary endpoint and per-category diagnosis secondary. Remove or soften the "detecting and repairing require different evidence" and "agreement is no evidence" claims unless you add the missing denominators.
2. **Use existing data first, new runs only where cheap.**
   - Add task-clustered CIs to Table 4 and to the feedback deltas.
   - Add a recall-versus-false-alarm comparison with informedness or ROC-style analysis. If logprobs exist, add a threshold or prior-shift control on the base.
   - Decompose false alarms by predicted label.
   - Report unanimous-verdict counts and their accuracy.
   - Add expected-cost curves over a range of miss-to-false-alarm cost ratios.
3. **Fix the RQ3 controls, then rerun.** Use a single-response no-feedback baseline. Rerun Pyright with the harness imports and report effects by diagnostic group. Treat compile-versus-Syntax as a sanity check rather than a finding. Re-evaluate initial and final candidates with one extractor. If no iteration-only control is possible, demote revision to an exploratory appendix or remove it, since it is not tied to the SLM detector.
4. **Clarify the motivating scenario.** State when a pre-test validator is useful (absent, slow or costly tests, or triage before agentic repair) and tie the evaluation to that setting. Define "reliable" or change the title.
5. **Clean up the manuscript.** Enumerate the 20 detectors, reconcile the 756-judgment breakdown, state how Table 7 precision is computed, consolidate repeated caveats into Threats, remove internal jargon, and fix the Qwen, MiMo and Kowalczuk references.

## References

*(Only works from the manuscript's own reference list are cited.)*

- Liu, J., Xia, C.S., Wang, Y., Zhang, L. (2023). Is your code generated by ChatGPT really correct? Rigorous evaluation of large language models for code generation. *NeurIPS 36* (EvalPlus oracle).
- Hsieh, C.-Y., et al. (2023). Distilling step-by-step! *Findings of ACL 2023* (rationale-supervision precedent; the missing label-only arm).
- Dolcetti, G., et al. (2026). Helping LLMs improve code generation using feedback from testing and static analysis. *Discover Artificial Intelligence, 6*, 314 (novelty framing).
- Chen, X., Lin, M., Schaerli, N., Zhou, D. (2024). Teaching large language models to self-debug. *ICLR* (iteration-only control).
- Qwen Team (2026, August). Qwen3.8-Max: A new bar for coding and cowork (model-citation mismatch).
- Xiaomi MiMo Team (2026). MiMo-V2.6-Flash (variant ambiguity in URL).
- Kowalczuk, V., et al. (2027). CodeTransBenchmark. *Empirical Software Engineering, 32*, 55 (date and relevance).
