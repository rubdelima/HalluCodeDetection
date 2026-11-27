# HalluCodeDetection: SQJ Publication, Writing, LaTeX, and Compliance Playbook

**Document:** `02-sqj-writing-guide.md`  
**Version:** 1.0 | 23 November 2026  
**Target:** *Software Quality Journal* (SQJ), Springer Nature, **Original Paper**  
**Special collection:** *Artificial Intelligence and Agentic-Based Automation for Software Testing*  
**Manuscript title (do not change without author approval):** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*  
**Companion scientific policy:** `01-research-strategy.md` (read it before editing any manuscript section)  
**Manuscript for comparison:** `main.pdf` (old, not an authoritative source for revised numerical results)  
**Advisor-review target:** 25 November 2026  
**Special collection submission deadline:** 15 January 2027 (verify immediately before submission)

> **Mandatory agent instruction:** Open and reread the live publisher pages **at the beginning of a revision cycle and immediately before submission**. Treat their latest text as authoritative. This file is a dated operational interpretation, not a replacement for the publisher's guidelines. Distinguish `JOURNAL REQUIREMENT`, `SPECIAL-ISSUE REQUIREMENT`, `PUBLISHER RECOMMENDATION`, `PROJECT RULE`, and `TO VERIFY`. If instructions conflict, apply the more specific current official instruction, then flag the contradiction for human review. Do not silently infer new rules. Record date, page URL, and relevant heading in the compliance report.

## 0. Official sources and reading protocol

1. **Journal-specific instructions:** https://link.springer.com/journal/11219/submission-guidelines — read the entire page: Editorial Procedure; Types of Papers; Manuscript Submission; Title Page; Text; References; Tables; Artwork and Illustrations; Supplementary Information; Research Data; Ethics; Authorship; Compliance; Competing Interests; and After Acceptance.
2. **Special issue call:** https://link.springer.com/collections/fhbcieibih — verify deadline, status, scope, editors, and how to select the collection during submission.
3. **Journal aims and scope:** https://link.springer.com/journal/11219/aims-and-scope — general scope, distinct from the special issue.
4. **Pre-submission checklist:** https://link.springer.com/pre-submission?journalId=11219 — supplementary checklist (do not confuse with binding journal instructions).
5. **Springer Nature LaTeX template support:** https://www.springernature.com/gp/authors/campaigns/latex-author-support — obtain the latest official template rather than copying a random template from an old paper.
6. **Publication models and OA:** journal's `Fees and funding` page and https://www.springernature.com/br/open-science/oa-agreements/brazil/capes — check eligibility and institutional authorization; do not promise CAPES coverage automatically.
7. **Relevant policies linked from the journal instructions:** research-data policy, AI-image policy, competing interests, authorship, ethics.

**Verification routine:** for each rule you apply, record `{publisher_url, heading, effective_retrieval_date, literal requirement paraphrase, implementation, evidence, status}`. Recheck the live pages before upload. Do not invent a page limit, a required graphical abstract, a prescribed minimum number of citations, an obligatory agent framework, or a particular statistical test. If not specified, say `Not specified in inspected journal instructions`.

## 1. Scope and editorial positioning

### 1.1 What the publisher actually seeks

- `JOURNAL SCOPE`: SQJ covers software quality academically and practically, including methods/tools to measure or achieve quality, metrics, testing, and other quality-assurance techniques.
- `SPECIAL-ISSUE SCOPE`: The call centers on AI for software-testing tasks, AI-enhanced intelligent automation, and integration with conventional automation; agentic AI is an emphasized direction, **not a mandatory architecture**. Original, unpublished contributions are judged on relevance, significance, technical quality, scholarship, and presentation. At least two independent reviewers evaluate submissions.
- `IMPORTANT LIMIT`: The call does **not** say that benchmarking code classifiers alone is automatically a new testing technique. The manuscript must explicitly articulate the tested *role* of pre-execution failure judgments in an automated validation process, including failure modes, false warnings, and how outputs from static tools change decisions.

### 1.2 Approved HalluCodeDetection angle

**Overall research objective:** Determine under which conditions an SLM can contribute to automated validation of generated code, considering its ability to detect failures and risk of false or misleading judgments.

**Central empirical claim to investigate, not presume:** SLM-based judgments may provide evidence complementary to deterministic code analysis, yet could also produce false positives or become less reliable after receiving inconclusive tool feedback.

**Three approved RQs (scientific content must follow the accompanying strategy):**

- **RQ1 — Reliability:** How reliably can SLMs detect different types of failures in AI-generated code?
- **RQ2 — Specialization:** To what extent does specialized fine-tuning improve the reliability of code-failure detection?
- **RQ3 — Static analysis and feedback:** How do static-analysis tools complement SLM-based failure detection, and how does their feedback affect automated code validation?

Original code-generation rankings and comparisons to larger models are *dataset/background characterization*, not standalone RQs. Iterative revision with static feedback is a carefully qualified RQ3 component, **not proof of a causal tool-feedback effect** unless a matched no-tool iteration control exists.

**Five operational outcomes** are `Delivery Mismatch`, `Syntax Error`, `Runtime Error`, `Functional Error`, and `Performance Failure` (verified timeout-based). Follow strategy document for precedence/coexistence. Do not casually call all five semantic hallucinations. Report updated results only from the revised and traceable corpus; old results are historical context, not facts to reprint.

### 1.3 The fit argument: honest and specific

**Describe the target validation workflow:** a generated code candidate is received, its delivery contract assessed, static checks performed as appropriate, an SLM may provide a failure judgment without executing tests, and offline benchmark execution supplies reference labels. Explain whether the method could prioritize validation, highlight risk, or assist revision **only as a possible use**, unless actual workflow benefit was measured.

**Do not:**
- claim the paper develops a novel end-to-end testing platform;
- describe the EvalPlus test suites as large-scale industrial testing;
- say the SLM *replaces* tests or proves program correctness;
- say Pyright is an oracle for Runtime/Functional/Performance failures;
- invent agent planning, memory, autonomy, tool selection, or self-healing components;
- claim a causal impact of feedback when iteration and feedback changed together;
- claim rationale-based training is better than label-only supervision without having run the ablation;
- infer that all timeouts prove asymptotic inefficiency without per-case evidence.

The paper is an **empirical investigation of validation reliability**, with a discussion of implications for testing automation. State the gap between the controlled benchmark and deployed testing systems as a threat to external validity.

## 2. Mandatory journal submission requirements

| Classification | Publisher rule / detail | Agent implementation and check |
|---|---|---|
| JOURNAL REQUIREMENT | **LaTeX manuscript with Springer Nature class `sn-jnl`** explicitly required in the journal-specific SQJ Submission Format paragraph | Use `\\documentclass{sn-jnl}` from the current official template. Compile and inspect output. |
| JOURNAL REQUIREMENT | Supply **all editable source files** for every submission/revision; PDF and LaTeX source plus figures and needed style/Bib files | Create a complete self-contained submission package; avoid locally installed missing fonts/styles. |
| JOURNAL REQUIREMENT | Original submission, not concurrently submitted anywhere else, co-author approval | Explicit pre-submission sign-off. |
| JOURNAL REQUIREMENT | Paper type: **Original Paper** (or Editorial, which does not fit this study) | Select Original Paper; do not submit as a systematic mapping/review (SQJ explicitly does not accept systematic reviews/maps). |
| JOURNAL REQUIREMENT | **Single-blind** peer review | Names and affiliations may appear; do **not** anonymize as if the venue were double-blind. |
| JOURNAL REQUIREMENT | **Title** concise and informative | Preserve the advisor-approved title unless authors change it. |
| JOURNAL REQUIREMENT | Title page includes author names, institution/department, city/state/country, designated corresponding author and active email, ORCIDs if available | Populate from verified information; do not invent institutional email, grants, ORCID, or co-authors. |
| JOURNAL REQUIREMENT | **Abstract: 150–250 words**, no undefined abbreviation, no citations | Count automatically. Define SLM etc. locally at first mention as needed. |
| JOURNAL REQUIREMENT | **Keywords: 4–6** | Choose substantive terms representing study, validation, static analysis and code generation; do not keyword stuff. |
| JOURNAL REQUIREMENT | **No citations in abstract or conclusion** (journal additional note) | Scan `\\cite`, `\\citet`, `\\citep`, and textual citations in those sections. |
| JOURNAL REQUIREMENT | **Headings decimal, maximum 3 levels** | Structure sections/subsections/subsubsections only; no deep nesting. |
| JOURNAL REQUIREMENT | Define abbreviations at first mention | Audit SLM, LLM, SQJ, EM, F1, FPR, etc.; figures/tables should be understandable independently. |
| JOURNAL REQUIREMENT | **Author Contributions and Competing Interests information must also be provided in the submission interface**, which supersedes manuscript-only entry for published metadata | Prepare accurate declarations AND enter them in the portal. |
| JOURNAL REQUIREMENT | **Statements and Declarations**, including Competing Interests and other applicable declarations | Provide truthful human-verified entries: funding, contributions, data/code availability, ethics/consent where applicable. |
| JOURNAL REQUIREMENT | **Data Availability Statement for original research** | Specify actual repository/DOI or access restrictions. A proposed release is not a live release. |
| JOURNAL REQUIREMENT | Cite references in **author–year** style; alphabetize reference list; journal/book names italicized; full DOI URLs when available | Follow official supplied BibTeX/bibliography style and check rendered PDF and `.bbl`. Journal encourages APA 7 author listing (up to 20). |
| JOURNAL REQUIREMENT | Figures/tables numbered and referenced consecutively | Scan LaTeX refs/captions; ensure each visual has an in-text reason to exist. |
| JOURNAL REQUIREMENT | AI tools cannot be authors; **LLM use in research documented in Methods**; mere copyediting has a specific exception | Explicitly document experimental LLM use, rationale generation, code generation and detection; human authors accountable for all claims. |
| SPECIAL-ISSUE REQUIREMENT | Deadline **15 Jan 2027**; collection open for submissions as inspected 23 Nov 2026 | Recheck live call and submission channel; distinguish advisor deadline 25 Nov 2026 from submission deadline. |
| SPECIAL-ISSUE REQUIREMENT | Original, unpublished, theme-relevant research; no overlapping simultaneous submission | Explain fit concretely in cover letter and introduction. |
| JOURNAL POLICY | Publication normally free under subscription route; OA optional with APC | Don't assert CAPES waiver is automatic; verify eligible journal, article type and corresponding author. |

**Important source nuance:** the page's SQJ-specific paragraph explicitly requires LaTeX and `sn-jnl`, while one generic 'Text Formatting' paragraph also says Word files are accepted. **Apply the more specific SQJ LaTeX instruction** and flag this as an apparent template/generic-text inconsistency; do not use the generic Word option as permission to ignore the class requirement.

**Not found as a universal journal requirement in inspected page:** a fixed maximum page count, specified number of figures, graphical abstract, minimum bibliography count, number of RQs, specific test benchmark, mandatory multi-agent design, mandated code-repository platform. Do not invent these.

## 3. Detailed figures and illustration rules

The following are from the SQJ's **Artwork and Illustrations Guidelines**, not aesthetic suggestions made up for this manuscript.

### 3.1 File formats and submission

- **Submit figures electronically.** Identify the graphic software used in an appropriate source/production note when needed.
- **Preferred vector format: EPS**; **preferred halftone format: TIFF**; Office artwork is also accepted. In the author's LaTeX workflow, vector PDF may be practical for compiling; **PDF is not listed as the journal's preferred vector interchange format**. Preserve a clean editable original and an EPS export where feasible. Test the actual submission interface, and do not claim PDF is formally preferred.
- **Embed vector-fonts.** When exporting EPS/PDF, verify fonts are embedded or outline text only if necessary, preserving legibility/searchability.
- **Recommended naming pattern:** `Fig1.eps`, `Fig2.eps`, etc. Avoid opaque names in the final upload package.
- In ordinary cases, **include the figures in the manuscript body**; submit separately if manuscript upload size causes problems.

### 3.2 Resolution and visual legibility

| Art kind | Official minimum resolution (if raster) | Practical instruction |
|---|---:|---|
| Black/white line art (plots, flowcharts, line diagrams) | **1200 dpi** for scanned/bitmap art | Prefer true vector output, readable line weight >= **0.1 mm / 0.3 pt** |
| Halftones (photos/continuous-tone) | **300 dpi** | Use TIFF with sufficient pixel dimensions; not normally needed for HalluCodeDetection |
| Combination of halftone + line art / extensive lettering | **600 dpi** | Avoid rasterizing textual charts at low resolution |
| Color art | **RGB, 8 bits per channel** | Ensure informative in grayscale if printed in monochrome |

- Use **Helvetica or Arial** for chart lettering if possible; final letter size commonly **2–3 mm (~8–12 pt)**, consistent throughout a figure. This is an artwork recommendation, not a command to change the paper's body font.
- No excessive contrast effects, outline lettering, faint text or ornamental shading. Ensure the visualization works at final print size.
- Maintain a **minimum 4.5:1 contrast ratio** for figure lettering.
- Do not encode a distinction in color alone; use hatches, line patterns, markers or annotations (accessibility). Test visually in black and white.
- Do not insert article-like **titles and captions inside graphics**. Captions belong in the LaTeX source, outside the image.
- The journal's general dimensions are **84 mm for two-column text areas or 174 mm for single-column**, max height **234 mm** in large-format journals; **119 mm**, max height **195 mm** for small-format. These are general artwork sizing examples; inspect the chosen `sn-jnl` layout and use its *actual* column width rather than assuming SQJ uses a particular one.

### 3.3 Numbering, multipart figures, captions

- **Arabic numeral sequence**, first referenced in manuscript order, e.g., Fig. 1, Fig. 2.
- Multipart figures use lowercase labels `(a)`, `(b)`, `(c)` and explain each in caption.
- Continue numbering across appendices in the same article; only online supplementary figures have their own series.
- Captions start with **Fig. N** in bold as managed by template; **no punctuation after numeral or terminal punctuation** according to SQJ text. *Allow the official LaTeX caption mechanism to style the prefix; do not hardcode `Fig.` or boldface in `\\caption` and create duplicate numbering.*
- Caption needs what is displayed, units, sample sizes, normalization and important labels; specify if percentages are per-task or per-code. Cite a source if adapted/reproduced, and obtain permissions when needed.
- Verify actual caption rendering under the official class; journal's punctuation rules may require publisher's caption configuration, not manual markup.

### 3.4 HalluCodeDetection-specific visualization standards (PROJECT RULE)

**Plot selection must be dictated by the RQ, not decorative variety.** Recommended useful charts, to be chosen after data audit:

| Visualization | Scientific purpose | Required annotations/limitations |
|---|---|---|
| Five-category outcome distribution | Characterize corrected corpus and distinguish delivery failure from code failures | Candidate count, task coverage, missing models, label overlap; never treat nonexclusive classes as partition without explicit reduction |
| Per-class precision–recall plots | Show reliability/fault tradeoff, not recall alone | Absolute TP/FP/FN, CI if available; prevalence, threshold or fixed prompting setting |
| Confusion matrices | Explain how a detector confuses failure categories and correct cases | State multilabel-to-primary-label reduction and precedence, support counts, normalization direction, consistent order |
| Static vs SLM overlap / upset diagram | Additional detections and false alarms, RQ3 | Use identical sampled candidates; indicate which cells are gold positives and which are false alarms; don't conflate overlap with causality |
| Base vs trained detector | Specialization gain and redistribution of error types | Matched test data, confidence intervals when calculated, majority-class baseline, no claim that rationales specifically caused gains |
| Feedback effects | Cases that change judgment after tool messages | Separate corrected, newly wrong, still wrong; identify diagnosis type; tool warning is not a benchmark oracle |
| Revision outcomes (supporting) | Illustrate revisions under fixed protocol | Changes from initial code are observed; no effect attribution exclusively to tool feedback without no-feedback revision arm |

**Never put invented numbers in graphics.** If classification was changed, regenerate all affected figures. The old manuscript's numbers are not authoritative for revised categories. Give explicit source-script/hash for each published figure.

## 4. Table rules and their application

**Official rules:** Arabic numbering, consecutive references in text, descriptive caption, source attribution when reproducing material, lowercase superscript footnotes (or asterisks for statistical information) below table body.

**Project guidance:**
- Tables must answer a RQ or support a factual methodological decision; avoid broad leaderboard-only tables as the paper's centerpiece.
- Report both **counts and proportions**, denominators/support, **units** (candidate, task, test case) and definitions of percentages. Distinguish per-model versus pooled results; explain weighting.
- Distinguish `0` (a measured zero), `NA` (not applicable), and `ND` (not detectable/undefined). Never use a dash that obscures which.
- Label intervals as 95% CIs only if actually computed; identify bootstrap clustering by task, number of resamples and contrasts.
- Define abbreviations in the caption/footnote (TP, FP, FN, TN, FPR, macro-F1, exact-set accuracy, etc.).
- Prefer a compact summary in main paper plus detailed per-model tables as online supplementary material if scientific conclusions remain checkable.
- Do not use color as the sole encoding of significance; mark significance with symbols and explain.
- Do not claim statistical significance based only on visual point estimates.

## 5. LaTeX build, citations, and reproducibility workflow

### 5.1 Official template

Use the most recent verified Springer Nature template. A **minimal conceptual skeleton** follows; it is **illustrative**, not an independently certified replacement for the downloaded template. Keep the actual official class options, metadata macros, bibliography backend and declarations compatible with the version downloaded.

```latex
\documentclass{sn-jnl}
% Insert ONLY compatible packages required by the current official template.
\begin{document}
\title{Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback}
% Populate author, affiliations, email, and ORCID using the official template's macros.
\abstract{...} % 150--250 words; no citations
\keywords{Small language models, Code generation, Software validation, Static analysis, Failure detection}
\maketitle
\section{Introduction}
\section{Background and Related Work}
\section{Study Design}
\section{Experimental Setup}
\section{Results}
\section{Discussion}
\section{Threats to Validity}
\section{Conclusion}
% Statements and Declarations per current official template.
% Bibliography commands and style per current template and journal requirements.
\end{document}
```

**Critical:** Some official `sn-jnl` versions define front matter inside a `document` environment and may provide different commands for `abstract`, keywords, `\maketitle`, and headings. **Do not copy the skeleton verbatim if it conflicts with the actual example file.** The authoritative file is the downloaded Springer Nature template. Test compilation early and repeatedly.

### 5.2 Package/engine discipline

- Do not keep the old `template/sbc2019` class or JSERD formatting in the submission source.
- Use the LaTeX engine required by the downloaded template and chosen packages. If using `fontspec`, use XeLaTeX/LuaLaTeX; otherwise do not inject it casually. Do not convert fonts through a workaround that changes scientific symbols or ruins metrics.
- Keep figures vector, embed relevant fonts, avoid overfull boxes, missing citations, undefined refs, and figures clipped at layout margins.
- Use `\label`/`\ref` or `\autoref` consistently with package/class constraints. Never manually hardcode figure and table numbers in Results.
- Keep custom macros small and scoped. Do not override journal margins, font size, line spacing, bibliography style or caption styling merely for aesthetic reasons.
- Run compiler in a clean environment; preserve logs and record template version.
- A compiled PDF is necessary but **not sufficient**; also inspect every page at actual print scale.

### 5.3 References and BibTeX hygiene

Official: author–year citations; alphabetized bibliography; cite only work cited in paper and published/accepted work; include full DOI URLs when available. Journal encourages APA 7 author-group rules. Use official template bibliography package and style if available; reconcile style differences against the journal instructions rather than inventing a hybrid format.

**Agent checks:**
1. Each empirical claim that depends on prior literature has a real, directly supporting source.
2. No invented BibTeX keys, titles, venues, years or DOI values. Check publisher landing pages for references central to the motivation.
3. Authors' names, volume, pages and URL/DOI must agree with actual publication records.
4. Unsupported release/model-card claims are identified as software/vendor documentation, not peer-reviewed findings.
5. No bibliography entry unused; no citation undefined; no references in Abstract or Conclusion.
6. Explain why a cited study matters to our gap instead of writing one-paper-per-paragraph catalog prose.

## 6. Academic prose style: project writing rules, not publisher mandates

**Language:** English, professional software-engineering empirical-research register. Use precise nouns, measurable verbs, and explicit referents. Prefer straightforward, active construction when it clarifies who performed each step; passive voice is acceptable for procedures.

**Nonnegotiable PROJECT STYLE:** **Do not use em dashes (—) or en dashes (–) as sentence punctuation in paper prose.** Rewrite with commas, colons, semicolons or separate sentences. Hyphens in compounds (`task-level`, `tool-assisted`) are fine; mathematical minus signs and LaTeX ranges are not subject to this prose ban. This prohibition is an author preference, **not an SQJ publisher requirement**.

Avoid typical machine-generated academic padding:
- ungrounded multi-benefit sequences (`lower requirements, local deployment, lower costs, enhanced privacy`) not actually measured;
- empty scope endings (`understanding whether`, `assessing reliability`, `beyond generation performance alone`);
- introduction-style conclusions that restate contributions without discussing findings;
- claims that all SLMs are smaller/cheaper/safer or that model parameter counts map cleanly to inference cost;
- `significant` without a statistical definition, an effect size and uncertainty;
- `novel`, `first`, `comprehensive`, `robust`, `generalizable` without evidence;
- theatrical contrast or generic value judgments (`transformative`, `revolutionary`, `crucial`, `seamless`).

**Strong sentence pattern:** Observable result → measurement/comparison → bounded interpretation, e.g., `Under the selected Pyright diagnostic mapping, X/Y execution-observed failures were flagged, whereas detector Z identified ... at the cost of ... false positives.` Fill numbers only from revised audited data.

**Paragraph discipline:** one argument per paragraph; begin with a relevant claim, support it with a citation or observed measurement, and explain implications or limitations. Avoid a final sentence that merely repeats that the topic is important.

**Define terms:** Distinguish *failure* (test-observed outcome), *fault/defect* (cause), *hallucination* (claim about generated artifact), *warning/diagnostic* (static signal), *delivery mismatch* (response contract) and *performance failure* (timeout under prescribed limit). Do not collapse them into one label. `Correct` means *passed available EvalPlus tests*.

## 7. Section-by-section editorial contract

### 7.1 Title and Abstract

- Preserve advisor-approved title exactly unless user changes it.
- Abstract 150–250 words (official requirement), one paragraph unless template states otherwise.
- Include in compact order: concrete problem; validation-oriented gap; what was empirically compared; benchmark/scale (verified corrected numbers); 2–3 most important measured findings; constraint/limitation and practical implication.
- No references/citations or undefined acronyms. Avoid presenting hypothesis as finding and avoid old numbers after corrections.

### 7.2 Introduction

**Suggested five-paragraph architecture (PROJECT RULE, not editorial mandate):**
1. Real problem: generated code may pass lexical/static checks but fail behavior; static warnings and model judgments cover different classes of evidence.
2. Why current validation components are insufficient: runtime or functional defects, false warnings, and expense of treating every model prediction as credible.
3. Empirical gap: assessment of *reliability including false alarms* and *interaction with tools*, rather than rankings of generation pass rates.
4. What we measured: EvalPlus function-level Python candidates, offline execution reference, SLM pre-execution predictions, specialized detector, static analyzer, tool-provided feedback; explicitly distinguish evaluation from deployment.
5. Three concrete contributions and RQs; no extra fourth RQ by stealth.

### 7.3 Background / Related Work

- Distinguish testing-based ground truth, static analysis, model judgment, and rationale supervision.
- In the next dedicated related-work phase, support each comparison with verified bibliographic evidence.
- Current manuscript's references are starting leads, **not automatically verified**.
- End by naming a specific unevaluated comparison or confound, not a sweeping `few studies examine ...` claim unless a review supports it.

### 7.4 Study Design / Methodology

- Declare unit(s): `task`, `generated candidate`, and `test case`; clustering for dependence.
- Describe provenance of corrected corpus, missing/invalid response handling, temperature 0.0 and updates to GPT-OSS completion coverage; **verify all counts**.
- Present all five failure types as *operational outcomes* with rules for precedence, coexistence, missing ground truth, and timeouts.
- Distinguish delivery-contract evaluation from Python parser/compiler failure.
- Define training and test splits by task; rationale models and labels; safeguard against test contamination.
- Distinguish detector input (code + specification, no execution evidence) from *offline* EvalPlus reference execution.
- Distinguish diagnostic warning presence from actual program failure.
- State measured outcomes and statistical analysis; do not treat duplicate generated rationales as independent cases.

### 7.5 Experimental Setup

- Report exact software versions, model identifiers/quantization, task splits, inference settings, prompts, generation extraction, sandbox timeouts, CPU/GPU/environment and all static tool settings relevant to interpretation.
- Document selected Pyright rule mapping with version and rationale; run under consistent Python target settings.
- Show precisely how 67 reported timeouts and 23 affected tasks were detected and audited, if those counts remain valid in the final corpus.
- Record run completeness per model, including incomplete models and handling of the missing fraction.
- Describe the chosen five-outcome detector protocol; old 4-class predictions cannot be presented as 5-class detector scores without a validated transformation or new inference.
- For training, credit prior rationale-supervision method, document choice and admit that no label-only experiment isolates rationale benefit.

### 7.6 Results: RQ1–RQ3

**RQ1 Reliability:** counts of positives/negatives, precision/recall, false-positive analysis, per-class detection, self-detection where comparable. Code-generation performance as data characterization. Do not compare scores computed under incompatible label definitions.

**RQ2 Specialization:** base vs specialized, exact matched subset, per-class tradeoffs, selection objective and class balance; avoid saying rationales caused gains. Explain inherited methodological support separately from empirical evidence.

**RQ3 Tools and feedback:** static-only vs model-only vs combinations vs model with tool messages; quantify marginal true detections and extra false alarms. Treat tool warnings as limited static evidence. Revised-loop results remain observational if no no-tool iterative arm.

Every Results subsection should use sequence `Result; Evidence (table/figure & denominator); Contrast; Bounded interpretation; Caveat`. Do not repeat complete method paragraphs or append generic claims.

### 7.7 Discussion, Threats, Conclusion

**Discussion:** tie specific patterns to deployment decisions: when an SLM judgment is informative, when false alerts make it risky, when Pyright should take precedence for syntax, and when feedback harms performance. Delineate that a triage gate is *potential* unless implemented and evaluated. Include negative and null findings.

**Threats:**
- **Construct:** test-suite-bounded Correct, delivery-vs-syntax, timeout-vs-runtime, static warning-vs-execution failure, multilabel ambiguity.
- **Internal:** incomplete generations, old versus new inference temperature, parser/normalization, teacher-generated rationale hallucinations, model/hyperparameter selection, feedback/iteration confounding.
- **Conclusion:** few positive errors in some classes, clustering/correlation, CI uncertainty, multiple comparisons, imbalanced labels and selection effects.
- **External:** function-only Python EvalPlus benchmark, no repository context, limited models/configurations, no evidence of adoption in real development pipelines.

**Conclusion:** A concise synthesis of *audited* findings and what they imply for the three RQs, emphasizing limits as appropriate. **No citations** under explicit SQJ instruction. Do not write a second Abstract or introduce novel claims.

## 8. Manuscript-level consistency checks

The writing agent must generate a `COMPLIANCE_REPORT.md` with at least these columns:

| Check | Source classification | Evidence/file location | PASS/FAIL/PENDING | Required human action |
|---|---|---|---|---|
| Venue/call/deadline validated today | SPECIAL ISSUE | Official call URL | | |
| Official template `sn-jnl` | JOURNAL | source `.tex`/build | | |
| Full editable source package, PDF | JOURNAL | manifest | | |
| Abstract word count 150–250; no citations | JOURNAL | counts/source | | |
| Keywords 4–6 | JOURNAL | `.tex` | | |
| Author-year citation and DOI formatting | JOURNAL | `.bbl`/PDF | | |
| Max 3 decimal heading levels | JOURNAL | parsed `.tex` | | |
| Figure format/resolution/embedded fonts | JOURNAL | `Fig*`/reports | | |
| Figure contrast/accessibility and captions | JOURNAL | visual inspection | | |
| All tables/figures cited in numeric order | JOURNAL | source/PDF | | |
| Single-blind; correct author metadata | JOURNAL | title page | | |
| Author contributions and interests in portal | JOURNAL | submission-stage confirmation | | |
| Statements, funding, actual data availability | JOURNAL | declarations | | |
| Five-category taxonomy operational and auditable | PROJECT | Study Design | | |
| Changed label set reflected in all scores | PROJECT | metric manifest | | |
| No fabricated or outdated results | PROJECT | source trace table | | |
| No causal claims without iteration control | PROJECT | RQ3/Discussion | | |
| No rationale-specific benefit claim absent label-only | PROJECT | RQ2/Threats | | |
| Code/test interpretation correctly scoped | PROJECT | every section | | |
| No em dash used as prose punctuation | PROJECT | lint output | | |
| Human review and co-author approval | JOURNAL | approval log | | |
| Special-issue submission route selected correctly | SPECIAL ISSUE | portal screenshot/confirmation | | |

**Do not mark `PASS` based solely on prose assertions.** Each item needs a reproducible check, linked evidence, or a human signoff. Maintain an `OPEN_QUESTIONS.md` for anything not known; never fill with guesses.

## 9. Automated QA suggestions (optional local commands)

These are internal examples; adjust to the actual repository layout. They do not replace publisher review.

```bash
# Journal format/class and title checks
rg -n '\\documentclass(\[[^]]+\])?\{sn-jnl\}' --glob '*.tex' .
rg -n '\\title\{' --glob '*.tex' .

# Source citation / reference violations or stale venue text
rg -n 'JSERD|ASE Journal|\bsbc2019\b|Software Engineering for and with Trustworthy' --glob '*.tex' .
rg -n '\\(cite|citet|citep|parencite|textcite)\b' --glob '*.tex' .

# En/em dash occurrences in prose (review manually; ignore math and paths)
rg -n '[—–]' --glob '*.tex' .

# Figure and table references; verify source order and PDF manually
rg -n '\\(begin\{figure\}|begin\{table\}|caption\{|label\{|ref\{)' --glob '*.tex' .
```

**Suggested QA script:** parse the abstract environment according to the actual `sn-jnl` template, strip LaTeX commands for word-count approximation, check 150–250 words; parse keywords count; check citations in Abstract/Conclusion; check heading depth; compile and scan log for undefined citations/references, overfull boxes, missing graphics, bad encodings; run `pdffonts`/`pdfinfo`; render page images for visual review; validate every reported numerical cell against a locked results manifest.

If the user explicitly requests a software QA/lint script in a later phase, implement it against the **actual repository**, not against assumed file names.

## 10. Submission process and integrity safeguards

1. Obtain written approval from all authors for authorship, order, content and submission.
2. Confirm that the work is not concurrently submitted or substantially overlapping with another submission.
3. Confirm the **specific collection** is selected when submitting through the participating journal; the call says submission is through the participating journal, not a separate conference portal.
4. Attach source LaTeX, bibliography/style sources where needed, figure files, compiled PDF, and supplementary material with referenced `Online Resource` labels.
5. Enter Author Contributions and Competing Interests accurately **in submission interface**, not manuscript alone; enter funding accurately.
6. Provide data availability statement with actual repository/version/access description and constraints. Ensure publication rights for any reused artifacts.
7. Add transparent description of the LLMs used in the *research methodology*; LLMs cannot be listed as authors. Distinguish this from AI-assisted copyediting exemption; human authors retain responsibility.
8. Confirm figure copyrights and rights for any reused published material; original regenerated plots from own data generally avoid reproduced-figure permissions, provided data rights permit use.
9. Review metadata and proof PDF before final submission; save portal confirmation and submission ID.
10. If an editor requests clarification of fit, explain the testing-automation relevance via pre-execution failure judgments, conventional static-tool complementarity and audited error costs. Do **not** claim a full agentic solution exists.

## 11. Editorial severity and stop rules

**BLOCKING BEFORE ADVISOR REVIEW (25 NOV):** claims contradict revised taxonomy, stale numbers masquerading as final, contradictory RQs, misleading feedback causality, unsupported rationale-specific advantage, unreconciled statement of corrected model coverage, invalid source citations.

**BLOCKING BEFORE EXTERNAL SUBMISSION:** wrong LaTeX class, missing editable files, missing author consent, missing data statement, unverified bibliography, missing declarations, unusable figures, unverified collection route, unknown provenance of any major result.

**NICE TO HAVE:** additional experiments such as label-only ablation, matched no-tool iteration and real-repository dataset. They are important scientifically but **not falsely represented as completed**; flag as limitations or deferred study. A reviewer's eventual judgment of contribution strength cannot be guaranteed through formatting.

## 12. Final autonomous-agent instruction (copy into task prompt)

> Read `01-research-strategy.md`, `02-sqj-writing-guide.md`, and the source manuscript. Open live SQJ guidelines, aims/scope, and special issue call before edits. Rewrite the paper **only around the approved three RQs**. Do not start new experiments or import obsolete table values from the pre-revision PDF. Keep the exact advisor title. Maintain the distinction between delivery mismatch, syntax, runtime, functional and timeout-based performance failures. Do not claim the benchmark tests real repositories, that Pyright is a universal oracle, that teacher rationales are causally beneficial, or that tool feedback caused improvements without a matched no-tool loop. Use the official Springer Nature `sn-jnl` template; implement source/figure/table/citation/declaration rules above; avoid em dashes in manuscript prose. For every significant claim, indicate its underlying revised result or verified reference. Produce a compiled manuscript, source package, `COMPLIANCE_REPORT.md` and `OPEN_QUESTIONS.md`. Cite the official guidelines in the report and recheck them before final submission. When evidence is missing, report it instead of fabricating.

---

## Official source index (checked 23 November 2026)

- SQJ Submission Guidelines: https://link.springer.com/journal/11219/submission-guidelines
- SQJ Aims and Scope: https://link.springer.com/journal/11219/aims-and-scope
- Special Collection (status, deadline, scope, review): https://link.springer.com/collections/fhbcieibih
- Springer Nature LaTeX Support: https://www.springernature.com/gp/authors/campaigns/latex-author-support
- SQJ Pre-Submission Checklist: https://link.springer.com/pre-submission?journalId=11219
- Springer Nature CAPES agreement: https://www.springernature.com/br/open-science/oa-agreements/brazil/capes

**Source provenance:** Sections 1–2, 3–5, 8–10 paraphrase and operationalize official SQJ guidance consulted directly on 23 Nov 2026. Project-specific restrictions and editorial style rules are explicitly labeled as project decisions. Scientific claims and numerical quantities refer to the current project context and must be revalidated from the revised corpus; they are not editorial regulations.
