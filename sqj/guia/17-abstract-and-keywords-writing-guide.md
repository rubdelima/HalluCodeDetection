# Abstract and Keywords: Evidence-Preserving Academic Revision Guide

**Manuscript:** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*  
**Target:** *Software Quality Journal* (Springer Nature), special collection on AI and agentic-based automation for software testing  
**Language of final manuscript:** Academic English  
**Primary task:** Polish and integrate the **author-approved abstract** below using the academic-writing, clarity, and anti-generic-prose skills already installed in the local agent. Preserve scientific content.  
**Authorized editing scope:** Abstract and Keywords only. Do not rewrite Results, Methodology, Introduction, Conclusion, references, or experimental claims. This is a writing-editing assignment, not an invitation to redesign the study.

## 1. Purpose and author decisions

The author has already approved the **scientific content** of the abstract. The remaining task is **stylistic and rhetorical refinement**, not new argument discovery. A successful revision makes the five-part abstract read like a coherent, concise empirical argument about **the reliability of AI-based automated code validation**, not a generic summary of a study on language models.

Preserve these editorial decisions:

- **Structured abstract with explicit labels:** `Background`, `Objective`, `Methods`, `Results`, `Conclusions` (unless the current authoritative journal instructions explicitly disallow them). Labels should be typographically compatible with the actual Springer LaTeX template.
- **150–250 English words** as a working submission target, including section labels unless journal instructions specify counting differently. Count and report the final words. The upper limit is not a target to fill.
- **No numerals, statistical test results, percentages, benchmark task counts, sample-size inventories, or model-parameter counts in the abstract.** This is a deliberate author preference. Explain results through their *scientific meaning* rather than replacing figures with imprecise adjectives such as “dramatic,” “remarkable,” or “significant.”
- **No citations, references to tables/figures/RQs by number, formulas, or claims of statistical significance.** Do not list the three RQs literally; their scientific content must nevertheless remain covered.
- **No em dashes or en dashes as sentence punctuation.** Prefer clearly connected clauses, commas, colons, or separate sentences. Hyphenation inside standard compound terms (e.g., `AI-generated`, `static-analysis`) is permitted.
- **Keywords:** six concise English phrases, finalized below; do not introduce broad or unrelated terms solely for search visibility.
- **No generic venue declaration.** The text must naturally address testing automation through false alarms, undetected failures, feedback reliability, and regressions. Never write “suitable for this special issue” or similar self-promotion.
- **The goal is a real abstract, not a second Introduction or a miniature Methods section.** Give more space to what the evidence teaches than to benchmarks, prompting arrangements, and configuration counts.

The current manuscript PDF may contain an old placeholder abstract, even when the research sections are newer. **Use the approved draft in Section 2 as the immediate writing base, not the placeholder text in an older PDF.** Before final integration, inspect the current live LaTeX source to ensure accuracy and to avoid replacing newer author edits. When sources conflict, flag rather than silently harmonize them.

## 2. Author-approved abstract: content baseline

**This text is the scientific-content baseline. Improve the prose, but do not change the substance without the author's permission.**

> **Background:** Automated validation of AI-generated code requires more than identifying plausible defects. Incorrect judgments can either approve faulty implementations or reject programs that satisfy their specifications, raising concerns about the reliability of small language models (SLMs) as code validators.
>
> **Objective:** We investigate whether SLMs can reliably detect and diagnose code failures, and whether supervised specialization and static-analysis feedback improve their suitability for automated validation.
>
> **Methods:** We conduct an empirical study using execution-verified Python programs from EvalPlus. We compare general-purpose and specialized detectors, examine their decisions against static-analysis diagnostics, and evaluate iterative code revision with tool feedback.
>
> **Results:** SLMs exhibit distinct detection behaviors, with stronger failure coverage often accompanied by more false alarms. Runtime failures remain particularly difficult to diagnose, while agreement among detectors does not guarantee correct judgments. Supervised specialization reduces false alarms but also allows previously detected failures to go unnoticed. Static-analysis feedback can correct model judgments, yet it also introduces incorrect decisions. Iterative revision improves the overall correctness of generated programs while still producing regressions and leaving functional defects unresolved.
>
> **Conclusions:** Our findings indicate that reliable automated code validation cannot be inferred from classification accuracy, model agreement, or the absence of static-analysis warnings. Detecting failures, diagnosing their causes, and improving code through revision require distinct forms of evidence. SLMs can assist validation workflows, but their decisions alone do not establish functional correctness.

**Approved keywords:** `Small Language Models; Automated Software Testing; Code Failure Detection; Code Validation; Static Analysis; AI-Generated Code`.

The draft is a **starting point**, not a template for mechanical synonym replacement. Keep the research claims and ordering; adjust syntax, progression, redundancy, and clarity where the change demonstrably improves academic writing.

## 3. Scientific facts and limits that must survive revision

This manuscript is a **function-level Python study with EvalPlus-derived execution outcomes**, not an evaluation of deployed testing agents, live repositories, or industrial acceptance gates. The reference is whether programs pass the **available** tests, not a mathematical proof of global correctness.

### RQ1: detection reliability

The general-purpose SLM detectors differ in the balance between catching failing programs and raising alarms against passing candidates. **Runtime failure diagnosis is a systematic weak point** in the evaluated models. Agreement across models is not a reliable correctness certificate: the study contains cases of unanimous incorrect verdicts. Distinguish **flagging a program as defective** from **assigning the correct failure category**. Do not write that SLMs are uniformly incapable of failure detection or that all model agreement is wrong.

### RQ2: specialized detectors

The evaluated supervised fine-tuning procedure increases exact label-set agreement for the reported checkpoints and substantially reduces false alarms; however, it **also reduces failure-alert recall and leaves more actual failures undetected**. The empirical finding is a *trade-off in decision behavior*, not an unqualified improvement in reliability. Crucially, training combines execution-derived labels with teacher-generated rationales, and the experiment has **no matched label-only ablation**. Never claim rationales alone caused the improvement or the recall loss.

### RQ3: static analysis, feedback, and revision

Compiler and selected Pyright diagnostics have limited, distinct coverage. The mere absence of a warning is not evidence of functional correctness. Feeding static diagnostics to a detector **both fixes and worsens judgments**; better ability to raise alerts can coexist with more false alerts and worse exact label-set agreement. In the evaluated iterative revision protocols, more failing programs become correct than correct programs regress, **but regressions occur and functional failures remain**. The revision protocols provide multiple opportunities to change code and static diagnostics together; **there is no matched iteration-only control**. Therefore, do not state that the net improvement was caused by static analysis alone, or that a tool-assisted loop is necessarily safe for individual models.

### Overall synthesis

A model's **ability to flag a defect**, **assign the right category**, **avoid false rejection**, and **repair a program** are distinct competencies. A single aggregate classification score cannot tell a testing workflow whether the model should approve, reject, or revise a candidate. That conclusion is grounded in the observed trade-offs. It does **not** establish an optimal decision policy, measured deployment costs, or the safety of fully autonomous release decisions.

## 4. What each abstract label must accomplish

| Label | Rhetorical job | Content priority | Failure to avoid |
|---|---|---|---|
| **Background** | Make the testing/validation decision concrete | A mistaken decision either lets a defect pass or rejects passing code | Sweeping claims that AI is revolutionizing software engineering |
| **Objective** | State the empirical question, not a promotional promise | Reliability of failure judgment, specialization, and static feedback | Listing RQ1/RQ2/RQ3 or claiming to introduce a new testing architecture |
| **Methods** | Identify the independent evidence and broad comparisons | Execution-based reference, held-out Python code, general versus specialized models, tool feedback/revision | Sample-size catalogs, training hyperparameters, percentages, or statistical methods |
| **Results** | Present the distinguishing findings from all three RQs | RQ1 error profiles and Runtime difficulty; RQ2 precision/recall trade-off; RQ3 correction/regression trade-off | Generic “performed well”/“showed limitations” prose; inventing causal explanations |
| **Conclusions** | State what changes in our understanding of automated validation | Accuracy, agreement, and tool silence cannot independently certify useful decisions | Repeating Results in different words, untested deployment recommendations, or nebulous future optimism |

Keep the labeled abstract **compact and connected**. Do not force one sentence per idea or one quantitative magnitude per finding. `Methods` may be concise; `Results` and `Conclusions` must earn their space by communicating genuine findings. An acceptable polished abstract may be shorter than the approved baseline if no substantive content is lost.

## 5. How to make the writing genuinely scholarly, not generic

### Argue through precise relationships, not evaluative adjectives

Prefer sentences that identify **what changed, relative to what, and what countervailing effect appeared**. For example, “Specialization reduces false alarms but increases missed failures” is scientifically more useful than “Fine-tuning significantly improves performance.” The latter falsely suggests uniform benefit and invites an unwarranted significance claim.

Likewise, “Static feedback corrects some judgments while making others incorrect” is a specific finding. “Static analysis provides valuable complementary insights” merely asserts generic benefit. The abstract should not describe every experimental table; it should preserve the scientifically distinguishing **tensions** found in the data.

### Avoid AI-slop and rote academic boilerplate

Remove or rewrite formulations that pile up abstract virtues, broad impact claims, or redundant synonyms. Specific examples to avoid unless immediately substantiated:

- “The rapid advancement of artificial intelligence has transformed the software development landscape.”
- “This research highlights the critical importance of robust, efficient, reliable, and scalable validation.”
- “The findings offer valuable insights for future intelligent testing ecosystems.”
- “Our comprehensive study sheds light on the complex interplay between various approaches.”
- “These results pave the way for more trustworthy and effective solutions.”

Do **not** respond to the anti-slop requirement by making the text unnaturally terse, using obscure vocabulary, or replacing standard technical terminology. The objective is **transparent scientific prose that is specific to this study**. Natural, conventional wording is allowed whenever it precisely communicates the claim.

### Avoid unsupported rhetorical upgrades

- Do not turn “some correct programs are falsely rejected” into “costly disruption of production pipelines”; costs or production outcomes were not measured.
- Do not turn “the tested models struggle with Runtime failures” into “SLMs cannot reason about runtime behavior”; the latter is a mechanism not established by the experiment.
- Do not turn “four specialized configurations have lower failure-alert recall” into “fine-tuning inherently makes detectors conservative”; this was not a mechanism ablation.
- Do not turn “iterative revision has a positive net outcome” into “static feedback directly improves functional correctness”; the design has no iteration-only control.
- Do not turn “tool warnings can mislead” into “compiler and Pyright are generally unreliable”; their operational scopes differ from execution tests.
- Do not call benchmark-passing code “proven correct.” Use “passes the available tests” where the distinction matters.

### Keep argumentative continuity

The `Results` sentences should progress from **baseline judgment risk** (RQ1), to **what adaptation changes** (RQ2), to **what tool evidence and revision change** (RQ3). The `Conclusions` should then explain the **shared consequence for validation decisions**. Do not reintroduce the study aim after the results, or end with an empty slogan such as “more research is needed.”

## 6. Revision procedure for the local academic-writing agent

1. **Read the actual manuscript.** Inspect the latest title, Introduction, RQ1–RQ3 Results, Conclusion, and relevant threat statements. Check that the author-approved abstract agrees with the live study. If the current LaTeX is ahead of this guide, do not overwrite newer author edits; report the difference.
2. **Read applicable local writing skills.** In particular, use the project's academic-writing, argumentation, and AI-slop/clarity review skills. Apply their transferable prose standards but **do not let an automated prose score override empirical facts or the author's decisions**. Do not import stylistic requirements that conflict with journal rules or the approved structure.
3. **Annotate claims privately or in a short revision log.** Mark each sentence with its function (background, objective, method, RQ1 finding, RQ2 finding, RQ3 finding, cross-RQ conclusion). Every substantive empirical claim must correspond to Results evidence; remove claims that cannot be supported.
4. **Polish by structural editing before local phrasing.** Check the subject and causal relationships of each sentence, transitions across labels, and duplication between the final Results sentence and Conclusions. Then improve diction, rhythm, and sentence length. Avoid wholesale paraphrasing that changes which results are emphasized.
5. **Inspect causal verbs and scope words.** Flag `caused`, `proved`, `ensures`, `guarantees`, `always`, `universally`, and `autonomous` when applied to evidence that supports only the evaluated conditions. Preserve “can,” “in the evaluated protocols,” or equivalent only where scientifically needed; do not hedge every clause reflexively.
6. **Apply the author's number restriction.** Remove any numeric quantities that appear in a candidate revision, including seemingly harmless phrases such as “563 tasks,” “20 detectors,” “4-bit,” or “five cycles.” Name EvalPlus if useful, because it locates the evaluation scientifically without taking over the abstract.
7. **Count words and verify format.** Aim for 150–250 words, preserve the five explicit labels, ensure all six keywords are present in their intended order, ensure no external citations, and review the text for em-dash punctuation. Check whether the live Springer template supports the labeled form without stylistic inconsistencies.
8. **Return both the revision and a compact accountability note.** Provide: (a) a fully revised structured abstract ready for LaTeX integration; (b) the six final keywords; (c) total abstract word count; (d) a short change log naming genuinely improved wording or structure; and (e) any scientific inconsistency discovered, with its exact location, instead of silently fixing source results.

The revision log is **not part of the manuscript** and should not be inserted in the LaTeX abstract.

## 7. LaTeX integration: editing boundaries

Use the project's current Springer LaTeX template and its actual `abstract`/`keywords` commands. Format the labels as supported by the template, for example bold inline section names within `\begin{abstract}` when permitted. **Do not assume custom commands are supported** and do not alter the document class, bibliography style, figure files, or section organization to make the abstract compile.

Use consistent capitalization for the six keywords:

`Small Language Models; Automated Software Testing; Code Failure Detection; Code Validation; Static Analysis; AI-Generated Code`

This set intentionally balances the subject (SLMs, AI-generated code), the task (failure detection, validation), and the methods/venue-aligned topic (software testing, static analysis). Avoid replacing these with `Hallucinations`, `Agentic AI`, `Autonomous Testing`, or `Software Quality Assurance` solely for topical appeal: the study examines executable failure outcomes and tool-assisted revision, not a general hallucination detector or a production agentic testing system.

## 8. Acceptance checklist

The final revised abstract **passes** only if all of the following are true:

- The first sentence identifies a specific problem in accepting or rejecting generated code, not general enthusiasm for AI.
- The objective concerns **evaluating judgment reliability**, not comparing generator pass rates or claiming a new algorithm.
- The methods name the reference evidence and broad comparison design without filling the abstract with sample sizes or statistical jargon.
- The Results communicate **three distinct, correctly scoped discoveries**: RQ1 detection/diagnostic trade-offs and Runtime difficulty, RQ2 fewer false alarms alongside more missed failures, RQ3 tool feedback's corrections/regressions and positive-but-imperfect revision protocols.
- The final inference directly answers why **accuracy, model agreement, and tool warnings do not suffice as guarantees of validation reliability**.
- No claim attributes the revision improvement to static tools alone or attributes fine-tuning outcomes to rationales alone.
- The abstract does not imply generalization to repository-level validation or real-world autonomous deployment.
- It contains no numbers, percentages, confidence intervals, test statistics, citations, em-dash punctuation, or generic impact slogans.
- It preserves `Background`, `Objective`, `Methods`, `Results`, and `Conclusions` labels and stays within the manuscript's 150–250 word target.
- It preserves **exactly six relevant keywords** and makes no unauthorised changes to another manuscript section.

**Stop when these conditions are met.** Do not start a new literature review, reanalyse the experiments, introduce experiments, generate supplementary sections, or prolong the task through unnecessary rounds of writing audits. The purpose is to **finish the abstract** cleanly and defensibly.
