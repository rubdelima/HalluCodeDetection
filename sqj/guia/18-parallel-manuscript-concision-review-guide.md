# Parallel Manuscript Revision Guide: Eliminate Redundancy Without Weakening the Science

**Target manuscript:** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*  
**Venue:** *Software Quality Journal*, special collection on AI- and agentic-based automation for software testing  
**Language of manuscript and instructions to writing agents:** English  
**Baseline:** `main(2).pdf` (25 rendered pages, including references), or its corresponding current LaTeX sources  
**Editorial goal:** 15–18 **total rendered pages, including references**, preferably at most 18, without violating the journal's template, sacrificing essential evidence, or creating unsupported claims. This is the authors' preference, **not** a purported journal page limit.  
**Status:** This is an **editing and quality-control plan**, not permission to change experiments, source data, methodological definitions, or numerical results.

---

## 0. Mission, philosophy, and non-negotiable constraints

Revise the entire current manuscript in **parallel, one writing subagent per actual section source file**, then have a **main integration agent** independently review all edited sections and the compiled manuscript. The central defect to correct is not the existence of numbers but their unnecessary repeated exposition. A table is a data carrier; the prose should extract the scientific inference, explain the decisive comparison, and identify a relevant exception. Do not narrate a table row by row, list every cell again, or repeat its full contents in the RQ's closing summary and in the Conclusion.

**Do not mistake shortening for scientific quality.** Preserve the work's substantive contributions: the non-informative high-accuracy baseline, the gap between detection and category diagnosis, Runtime blind spots and misleading unanimity, the fine-tuning trade-off between false alarms and missed failures, limited complementarity of static signals, feedback-induced corrections and regressions, and net-positive but noncausally attributable iterative revision. Do not erase contradictory results, uncertainty needed for interpretation, supports/denominators needed to evaluate rare classes, or distinctions between analysis populations.

**No new independent Discussion section.** Interpretation belongs in each RQ's Results and in a conclusion with interpretive substance. Retain the approved architecture of the Conclusion (central answer; RQ1; RQ2; RQ3; cross-RQ synthesis; implications) and its `Future Work` subsection with three argued directions (repository-level validation; controlled feedback/revision ablations; specialization/uncertainty-aware validation). Paragraphs may become tighter but must remain genuinely analytical. Do not turn the Conclusion into another set of tables.

The manuscript is the empirical source of truth for what it currently states. Evidence archives, original protocols, and source code must resolve **factual discrepancies**, rather than a writing agent guessing what must be true. The PDF contains text extracted from a multi-column layout; do not mistake extraction order for the LaTeX source order.

### Absolute safeguards

1. **Preserve every scientific result and its interpretation unless it is a demonstrable duplicate or demonstrably unsupported.** Omission of a secondary numeric detail from prose is permitted when its value remains accessible in a relevant table/figure or supplement.
2. **Never silently alter numeric values, baselines, denominators, model names, labels, confidence intervals, figure contents, table contents, or citations.** If they appear inconsistent, raise a blocking issue to the main agent.
3. **Never delete the only documentation** for a methodological choice needed to understand or reproduce a comparison. Move detail to a single authoritative section or genuine supplement if appropriate.
4. **No invented experiments, unexecuted ablations, causal attributions, significance claims, cost/latency claims, or real-world deployment claims.** An iteration-only control was not run. No label-only rationale ablation was run.
5. **Do not assert that test passing proves universal correctness.** Use the already documented finite execution-derived oracle and distinguish `reference-correct` from globally correct when context requires it.
6. **Do not change LaTeX template geometry** (font, margins, spacing, font size, columns, captions, line spacing) as a shortcut to the page target.
7. **Do not erase the distinction** among tasks, candidate programs, detector–candidate pairs, rationale records, and model–task revision runs. Do not treat correlated requests as independent programs.
8. **No new structural novelty claims.** Prior work already combines models, feedback, static analysis and repair. The contribution is the matched, category-aware empirical evidence and its consequences.
9. **Do not remove necessary statistical uncertainty simply because it is numeric.** Preserve sufficient uncertainty reporting for claims of effects, particularly in designated primary tables and the Methods, but avoid repeating complete intervals throughout the prose.
10. **Avoid em dashes throughout scientific text.** Prefer simple punctuation, direct sentences, concrete subjects, and precise verbs. Reject boilerplate academic phrasing and generic benefit stacking.
11. **Make the compiled PDF and underlying LaTeX agree.** No stale captions, wrong `\ref` targets, orphaned figures, unreferenced tables, duplicate labels, broken citations, changed bibliography semantics, or missing paragraphs.
12. **Keep citations where scientific comparisons require them.** Observe verified SQJ guidelines, including abstract length and keywords, and any confirmed prohibition of citations in abstract/conclusion. Never invent or omit citations for unsubstantiated related-work claims.

---

## 1. Mandatory skill-driven editing cycle

Each writing agent, **before touching its file**, must discover and read the relevant writing skills installed in the local environment. Do not claim to have applied an unavailable skill. The repository/project may include a journal-specific skill, a general scientific writing skill, an academic structure/argumentation skill, and the `argumentative-results-writing` skill. Search skill locations and their `SKILL.md` files. Existing guidance materials in the project include (when actually present):

- `02-sqj-writing-guide.md`: venue instructions, consistency, submission requirements.
- `argumentative-results-writing-skill.md` and/or the installed `argumentative-results-writing/SKILL.md`: claim–evidence reasoning, rather than narrated tables.
- `06-results-argumentation-guide.md`: Results design.
- `14-threats-to-validity-writing-guide.md`: concise, scoped threats.
- `15-conclusion-and-future-work-writing-guide.md`: interpretive conclusion and argued future work.
- `16-introduction-writing-guide.md`: purposeful seven-movement introduction.
- `17-abstract-and-keywords-writing-guide.md`: approved structured abstract and keywords.
- Any existing local editing/anti-AI-slop/scientific-writing skills, **if their actual instructions are available**.

**Authority order:** actual current data and validated protocol > confirmed venue rules > approved research scope and section responsibilities > academic writing skills > this concision plan's estimates. Where skills disagree, prioritize scientific accuracy and record the conflict; do not combine incompatible templates automatically.

Each agent must complete this exact **read → analyze → edit → reread → skill-check** loop:

**Pass A. Skill intake.** Read applicable skill instructions; record the names and three to six actionable rules applicable to the owned section. Confirm which skills could not be found.

**Pass B. Redundancy inventory before edits.** Read the entire owned source and the adjacent sections' boundaries (read-only). Identify every paragraph or sentence as one or more of: `ORIGINAL SCIENTIFIC ARGUMENT`, `ESSENTIAL METHOD`, `ESSENTIAL QUANTIFICATION`, `REPETITION OF TABLE`, `REPETITION OF PRIOR SECTION`, `REPEATED LIMITATION`, `UNNECESSARY META-TEXT`, `QUALITATIVE EVIDENCE`, `EXCESSIVE NUMERIC DETAIL`, `HARD-TO-VERIFY CLAIM`. For each proposed significant deletion, identify the authoritative surviving location of the information.

**Pass C. Section-local edit.** Shorten while improving the order of claims. A substantive Results paragraph should tell the reader: **what pattern matters, which specific comparison supports it, why that comparison answers this RQ, and what qualifies the inference (only when consequential)**. These are rhetorical functions, not a rigid five-sentence format. A paragraph with just a vague claim fails the skill test.

**Pass D. Mandatory fresh reread.** Close the draft mentally and read the complete edited section as if seeing it for the first time. Reread **this guide** and the **actual skills** (not merely your notes). Search for: table narration; numbers with no explanatory purpose; repeated baseline counts; identical RQ-summary/Conclusion claims; generic phrases; false certainty; excessive disclaimers; redundant model enumeration; overly long captions; unnecessary heading fragmentation. Revise again.

**Pass E. Produce a local audit.** Report the section's before/after word counts, all kept/moved/removed tables or figures, substantive claims preserved, cross-section dependencies, citation/LaTeX issues, and exact locations of remaining deliberate repetition. Include at least **three self-criticisms** of the first editing pass and how the second pass addressed them. A short “looks good” verdict is unacceptable.

**Pass F. No self-approval.** A section agent does not mark the whole paper accepted. Main integration agent must independently audit all sections and can request revisions.

### The numeric necessity test

Before including any number in prose, ask:

1. Does the number **make a specific contrast interpretable** that a reader cannot easily infer from the display?
2. Does it provide **scale, support, uncertainty, or exception** indispensable to the local argument?
3. Is it **already fully presented** in a nearby table/figure, and does the current sentence simply read it aloud?
4. Does its **denominator/unit** match the comparison? Does it get repeated in the subsection closing and Conclusion?
5. Could the scientific point be stated precisely using a **direction and meaning**, with one decisive quantitative anchor at most?

Retain a number when the answer to (1) or (2) is yes; remove the redundant narration when (3) is yes and there is no additional inference. Numbers are **not banned** from Results. Most are unnecessary in the Abstract and Conclusion, where interpretation is more valuable.

**Bad:** “The baseline had X, checkpoint A Y, checkpoint B Z, and checkpoint C W (Table N).”  
**Better:** “Specialization primarily withdrew false alarms; the accuracy-oriented checkpoint improved exact-set agreement but released more faulty candidates, so selecting by agreement alone changes the kind of validation error that is tolerated (Table N).”  
Use the manuscript's real figures when a numeric contrast is actually warranted. Never copy the hypothetical symbols above into the manuscript.

### The qualification necessity test

Every caveat must have a job: does it **change the interpretation** of a claim in its immediate vicinity, or is it merely repeating something already established? Fully describe a threat **once** in its authoritative method/threat location; elsewhere, phrase claims within the supported scope and give only a concise qualifier when essential. Never dilute the paper with “under this dataset and model family...” at the end of every paragraph. Do not remove an actual design limitation that invalidates a causal conclusion.

---

## 2. Parallel agent architecture and exclusive file ownership

The user's project keeps **each section in a separate LaTeX file**. The orchestrator must **discover the actual source tree** (`main.tex`, `\input`, `\include`, and nested files); do not invent filenames or assume a PDF page is a section file. Build a dependency graph and an owner list from actual files before editing. **For every section file, start exactly one primary editing agent with exclusive write access**. If a source file contains multiple logically separate sections, keep one owner for that file and assign tasks inside that agent rather than letting multiple agents edit it concurrently. For subsubsection files, one agent per real file; preserve coherent RQ-level coordination through the main agent.

### Recommended semantic roles (map onto actual file paths)

| Semantic section | Agent role | Exclusive edit scope | Cross-references to inspect read-only |
|---|---|---|---|
| Abstract / keywords, if separate file | `abstract-editor` | Abstract and keywords only | Introduction, Results, Conclusion |
| Introduction | `introduction-editor` | Introduction file | Related Work, Methodology, Results, Conclusion |
| Background / Related Work | `related-work-editor` | Each actual related-work file | Introduction, Methods, reference bibliography |
| Methodology | `methodology-editor` | Actual Methods files | Experimental Setup; validation threats |
| Experimental Setup | `setup-editor` | Actual setup files | Methodology; table definitions; Results |
| Results / RQ1 | `rq1-editor` | RQ1 file or its owned component files | Tables 6–7, Figures 1–2, Conclusion |
| Results / RQ2 | `rq2-editor` | RQ2 file or its owned component files | Tables 8–10, Figure 3, Conclusion |
| Results / RQ3 | `rq3-editor` | RQ3 file or its owned component files | Tables 11–12, Figure 4, Conclusion |
| Threats to Validity | `threats-editor` | Threats file | All protocols and validity boundaries |
| Conclusion / Future Work | `conclusion-editor` | Conclusion and Future Work files; one agent each if separate files | All RQs and Introduction |
| Ancillary declarations, if distinct | `declarations-editor` | Only declarations and related manuscript metadata | Verified journal instructions |

**Main agent** owns the top-level LaTeX file, bibliography integration, global cross-section choices, shared macros, final table/figure removal or relocation, final file rewrites if necessary, compile log, and acceptance verdict. Subagents may **propose** deleting a shared figure/table or relocating material, but **must not modify shared paths, images, macros, bibliography or master inputs without authorization**.

### Required workflow for parallelization

1. **Create a clean branch/checkpoint and immutable baseline.** Record current PDF's 25 pages, hashes of sources, bibliography, figure assets, and exact baseline compiler command. If access to the source is missing, **do not fabricate a split into files**: report the blocker and request the actual project; write a plan only.
2. **Discover files and dependencies.** Parse the `\input`/`\include` chain, locate figure/table source, determine whether any sections share a file, and assign **exclusive ownership** of every source file. Include standalone abstract, appendix and declarations files if present.
3. **Publish a shared, read-only evidence registry.** At minimum: RQ1/2/3 core claims, the authoritative table/figure for each, source file locations, population units, key threats and verified technical terms. Nobody edits this registry during the parallel phase except main agent with an explicit update note.
4. **Launch independent agents in parallel.** Give each the exact same global instructions, its exact allowed file(s), the relevant skill files, and a short read-only context excerpt for adjacent sections. Tell them not to wait for other agents and not to write to shared files.
5. **Collect a patch/diff + audit report from every subagent.** Reject incomplete reports or patches that modify unrelated files. Do not cherry-pick isolated sentences before reviewing a section as a whole.
6. **Main agent resolves overlaps and makes structural changes.** In particular, consolidate Methodology vs Setup after reading both agent outputs; select tables/figures to move only after ensuring their results remain verifiable; reconcile Conclusion with revised RQs; ensure one authoritative RQ listing.
7. **Compile and inspect layout.** Run actual available LaTeX build with the submission class; collect page count **including references**, under/overfull box warnings, missing labels/citations, float placement, unreadable tables, and caption length.
8. **Main agent performs two fresh, whole-paper reviews**, re-reading this guide and the installed skills each time. First: scientific consistency and evidence coverage. Second: rhetoric, repetition, AI slop, and page economy. Send targeted repair requests to the relevant owner when needed, then recompile.
9. **Deliver a verified edit log**, word/page count before/after, source-path inventory, list of intentionally retained repeated statements, moved/supplemental details, blocked factual discrepancies, and final build output. If still above 18 pages, include a ranked list of further safe cuts without claiming success prematurely.

**Avoid races and merge conflicts:** If two agents propose editing the same section file, main must reassign so only one writes it. Cross-file editing proposals belong in a `CROSS_SECTION_REQUESTS.md` queue, not direct writes. Shared figures/tables require one main-agent decision after both adjacent editors have reported.

---

## 3. High-priority, source-specific editing directives

The baseline is the uploaded **25-page `main(2).pdf`**, whose current section names and displays are reproduced below. Numbers cited in this guide identify observations **to retain or locate**, not a mandate to repeat every numeric value in revised prose. Confirm the source LaTeX corresponding to this PDF before editing.

### A. Abstract and Keywords (PDF p. 1)

**Preserve** the five labels `Background`, `Objective`, `Methods`, `Results`, `Conclusions` unless verified journal rules or authoritative author direction require otherwise. Preserve six approved keywords: **Small Language Models; Automated Software Testing; Code Failure Detection; Code Validation; Static Analysis; AI-Generated Code**. Maintain 150–250 words according to verified journal guidelines. **No sample sizes, percentages, confidence intervals, p-values, model leaderboards or numeric restatement of results.**

Preserve three integrated findings: (RQ1) failure-type and alert/diagnosis trade-offs including Runtime; (RQ2) specialization reduces false alarms while increasing missed failures; (RQ3) feedback causes correct and incorrect changes and revision has net improvements alongside regressions. Prefer *research meaning* to arbitrary adjectives like “dramatic”, “substantial”, or “promising”. Audit every phrase against the approved content and the actual Results. Do not add an unverified benefit or imply that static feedback caused the net revision gain.

### B. Introduction (PDF pp. 1–3)

**Retain the approved scientific progression:** importance; detection difficulty; existing work/gap; objective and explicit RQs; high-level research design; most important findings; contributions. A short organization paragraph is optional and is a first-cut candidate.

1. Compress the current design paragraph describing 563 tasks, 6,193 candidates, 113 held-out tasks, 1,243 candidate programs, label classes/subtypes, four adapters, tools and revision cycles. Most of it is already defined in Methods/Setup. At introduction level, one concise conceptual account is sufficient.
2. Replace the current densely numerical findings paragraph (trivial baseline, missed Runtime counts, all RQ2 transitions, feedback-pair transitions, union recall, revision percentage changes) with **three connected interpretive findings**, one per RQ. The Introduction must **preview**, not prove, the work.
3. Keep the RQs **in one designated location**. They currently appear again verbatim at the start of Methodology. Main agent selects one full listing, preferably Introduction; the Methods can say the study has three complementary comparisons without repeating their full wording.
4. Preserve the precise literature gap without claiming first use of models with static tools. A large Related Work section exists; introduction citations should be targeted.
5. Retain the contributions, but make the list additive to, rather than a third version of, the findings paragraph. Each item should name a **distinct deliverable of knowledge**, not another generic benefit.

Target **25–35% less prose**, provided scientific motivation remains convincing and relevant to automated test validation without literally mentioning the special issue in the prose.

### C. Background and Related Work (PDF pp. 3–5)

**Do not cut citations simply to shrink the paper.** Cut redundant explanations and repetitive paper-by-paper contrast scaffolds. Preserve strong prior-work comparators: CodeJudge, overcorrection/patch assessment, specialized detectors/rationale training, Dolcetti et al. static analysis + repair, and self-debugging.

- §2.1: Explain the execution-based reference and the distinction from generator-error taxonomy once; move detail on mismatch/timeouts and extraction to Methods.
- §2.2: Combine repetitive “accuracy is insufficient” reasoning into a focused closing synthesis. Do not restate the current study's methods after every cited paper.
- §2.3: Retain the justification for rationale-augmented supervision, but do not explain the missing label-only ablation in full here. Describe it where the protocol is defined and as a concise internal-validity boundary.
- §2.4: Preserve Dolcetti et al. as a genuinely overlapping study and identify a **defensible difference** in empirical target/paired evidence. Reduce the final grand synthesis paragraph that reintroduces the entire manuscript.

Avoid recurring constructions: “This study differs...”, “The question here is narrower...”, “These works establish...”, “The comparison is therefore...” in every paragraph. Use direct relational comparisons where scientifically necessary. Target **20–30% cut**, not a literature purge.

### D. Methodology and Experimental Setup (PDF pp. 5–11)

**The largest structural duplication.** The current §3 and §4 both describe dataset, task split, labels, code extraction, detector input, training records, static tools and revision protocol. **Main agent should consider merging these two sections** into one coherent `Study Design and Experimental Setup` (or comparable journal-appropriate title) after the per-file agents deliver their separate edits. Do not merge by simultaneously editing two source files in different subagents. Instead, main agent decides the authoritative content and file ownership and performs the structural integration.

Create a **single source of truth** for each:

- Dataset, generators, task-level split, candidate/rationale independence, inference parameters.
- Four top-level operational labels, subtype definitions, extraction contract, parser behavior, reference tests and execution limit. **Keep Table 1** if it succinctly defines the taxonomy.
- General detector input and structured response/empty-response rules.
- Specialization: teacher rationales vs reference labels, selected checkpoints, split strategy, model-selection protocol, and absence of a label-only ablation.
- Tools: Python compilation, selected Pyright diagnostics and their scope, feedback pairing, fixed offline combinations, and revision cycle/budget.
- Statistical analysis: task clustering, pairing, interval/test conventions, and actual analysis units.

**Concrete duplications:** §3.1 with §4.2/§4.4.2; §3.2 with §4.2/§4.3; §3.4 with §4.4.1; §3.5 with §4.5/§4.6; §3.5 revision-loop description with §4.6.2. Avoid three narratives of the same extraction and normalization rules.

**Tables:** Table 1 (labels) is likely essential; Table 2 (models/roles) usefully documents scope but assess whether redundant size or role explanations can be compressed; Table 3 (split) is concise and should not be narrated verbatim; Table 4 (hyperparameter ranges) is a candidate for **supplemental relocation** if an actual supplementary repository/document is planned and accessible; Table 5 (Pyright diagnostic groups) can be retained if it clarifies the mapping but need not be repeated in prose. Do not move essential reproducibility details into a supplement that does not exist. Use a compact appendix/supplement plan rather than quietly deleting the information.

**Important verification blocker:** Baseline Methods states that the detector receives **normalized candidate code**, while the current Threats to Validity states that the detector reads **raw generation** and the oracle evaluates normalized code. The source implementation and evidence logs must determine which is correct. **Do not reconcile by guessing or copyediting.** Main agent creates a `FACT_CHECK_BLOCKER` and obtains evidence before final acceptance.

**Second verification:** `Syntax Error` includes delivery-contract mismatch as well as grammar errors; the claim that compilation identified all 17 held-out Syntax instances must not be recast as proof compilation detects all delivery-contract violations. Preserve precise raw-input/normalized-input distinction and its subtype limits.

Target **30–40% cut across both sections** by removing repeated conceptual explanations, not required implementation details.

### E. Results RQ1 (PDF pp. 11–15; Tables 6–7; Figures 1–2)

Organize around **three substantive findings** plus a brief bounded answer, with case and self-detection evidence only as needed. Do not rewrite the entire RQ as a model leaderboard.

1. **High trivial baseline makes exact agreement misleading.** Preserve the always-Correct comparator; note that many SLMs underperform it despite detecting failures. The table contains individual exact, macro-F1 and recall values: do not narrate the three best models and several others in full.
2. **Runtime diagnosis is a systematic weakness.** Preserve distinction between Runtime-vs-Functional mislabel (still a warning) and `Correct` false clearance (failure released). Figure 1 carries class-consensus counts; avoid fully rereading it and listing ranges, medians, every model's extreme and full timeout recalculations.
3. **False alarms vs intercepted failures is the relevant operating trade-off.** Figure 2 and Table 6 should ground one decisive contrast (e.g., high-alert vs high-precision profile); avoid prose leaderboards for every local and hosted comparator.
4. **Shared failure and self-detection:** Keep the nontrivial wrong-unanimity finding. Table 7 has six cases; text currently re-describes almost every case with counts and test totals. Prefer **two opposite unanimous cases plus at most one instructive Runtime case**, and either shorten/reduce Table 7 or move additional cases to supplement. Do not claim qualitative cases establish prevalence.
5. **Closing answer to RQ1:** three or four interpretive sentences, **not another quantitative abstract** of the previous subsections. No repeated list of all model counts and corpus boundaries.

**Visual preservation decision:** retain Table 6 initially; weigh Figure 1/2 on distinct analytical function (consensus vs alert-risk); retain representative case material, not duplicates in table + prose. Target **35–45% reduction in narrative prose**.

### F. Results RQ2 (PDF pp. 15–18; Tables 8–10; Figure 3)

1. **Core finding:** supervised specialization changes **the error profile**; more exact-set agreement and fewer false alarms come with missed failures and lower failure-alert recall. Do not claim the rationale component alone caused improvement.
2. **Table 8 is the authoritative performance comparison.** The current §5.2.1 reproduces several columns (base, Best, Weighted, balanced variants, reference baseline) in prose. Keep one decisive contrast and its substantive interpretation. Leave the full matrix to the table.
3. **Table 9 is the authoritative transition ledger.** The current §5.2.2 recounts each checkpoint's corrected/regressed count and detection losses. Retain the mechanistic insight: corrected exact-set predictions predominantly come from **withdrawn unsupported alarms**, not newly found failures. A small number of decisive values may make the distinction inspectable, but do not recite the entire ledger.
4. **Figure 3 may be dispensable** if Table 8 already establishes the precision–recall operating-point shift. The RQ2 agent must propose a deletion/retention rationale; the main agent decides after seeing the page layout and argument.
5. **Table 10 and case narrative:** four verified cases are narrated again nearby. Prefer one recovered false alarm and one lost Runtime detection, with a third case only if it establishes a separate mechanism. Preserve actual case fidelity and do not infer frequency from selected examples.
6. **Avoid standalone extra summary subsection** that repeats Table 8 and both other subsections. Conclude RQ2 with concise interpretation of why selecting by exact agreement can select the wrong validator for a failure-interception task.
7. **Reserve complex precision/uncertainty discussion** for a single clear location; primary uncertainty and task clustering must remain auditable, but the narrative does not need every exploratory caveat multiple times.

Target **40–50% narrative reduction** while retaining the trade-off and selection consequence.

### G. Results RQ3 (PDF pp. 17–21; Tables 11–12; Figure 4)

Preserve **three different estimands and populations**: candidate-level tool coverage and fixed combination; detector–candidate paired feedback judgments; model–task revision outcomes. Do not imply they measure the same intervention.

1. **Standalone static checks:** Table 11 reports compilation/Pyright and offline union/intersection metrics. Current prose reads almost every row. Keep the scientific contrast: compiler reports bounded grammar evidence; Pyright has sparse Runtime coverage; a simple union makes a small recall gain at the cost of more false alarms. Do not turn the table into prose.
2. **Judgment feedback:** Figure 4 conveys corrected vs regressed exact sets and binary alert transitions. Keep the **sign reversal** that feedback can improve alert recall while worsening exact-set agreement and adding false alerts; avoid re-enumerating every bar in the prose. Clarify units wherever needed.
3. **Conditional relevance of warnings:** retain the highly informative comparison between reference-aligned diagnostics and unsupported/misleading diagnostics. One contrasting pair of counts can be retained because it makes the mechanism's observational pattern auditable. Avoid a catalog of every stratified count.
4. **Qualitative illustration:** Preserve the environment-mismatch Pyright import example and/or one other example only if it makes a distinct inference. No serial case parade.
5. **Iterative revision:** Table 12 carries three protocols' corrections/regressions/net estimates and confidence intervals. Text should explain **net positive within cohorts despite regressions** and the example of a statically clean but functionally failing program; leave full CI/count repetition to table.
6. **Causality boundary:** the absent iteration-only control is consequential. Document it properly in protocol/threats; do not repeatedly re-litigate it across the Related Work, Methods, each RQ3 paragraph and Conclusion. Never attribute the observed net gain solely to static feedback.
7. **RQ3 close:** concise answer capturing bounded static signals, conditional changes to judgments, and revision trade-offs, rather than restating Tables 11/12 and Figure 4.

Target **35–45% narrative cut** without erasing any of the three experimental questions embedded within RQ3.

### H. Threats to Validity (PDF pp. 20–21)

This section is already relatively efficient. Use the approved short grouping: `Construct validity`, `Internal validity`, `External validity` (as labeled paragraphs if suitable). The manuscript's core issues to retain:

- finite EvalPlus oracle, output-contract/grammar and exception/timeout parent labels, fixed prompts;
- nonmatched model/backend/quantization differences and limited replication, rationales not a verified truth source, no label-only training ablation, Pyright mismatch with dynamic behavior, and no iteration-only revision control;
- function-level Python and unknown behavior at repository/production scale.

Avoid repeating counts and full protocols; explain **source of threat → interpretation at risk → relevant mitigation** concisely. **Do not delete this section to save pages.** Address the raw-vs-normalized input contradiction only after checking source evidence. Target **10–20% reduction, if justified**.

### I. Conclusion and Future Work (PDF pp. 21–23)

**Main failure:** current Conclusion repeats the numerical evidence of RQ1, RQ2 and RQ3 in essentially the same detail as Results. The scientific synthesis and implications near its end are stronger than its numerical recap. Keep the approved structure of six conclusion paragraphs:

1. Answer the **title's question** directly and with bounded evidence, not with an inventory of metrics.
2. RQ1: distinction between alerting, category diagnosis, acceptance error, and erroneous unanimity; argument for risk-sensitive evaluation.
3. RQ2: increased agreement and reduced false alarms **can coexist** with more released faulty programs; discuss checkpoint choice as an operating-policy question.
4. RQ3: diagnostics and revision do not automatically produce dependable decisions; warning relevance, incomplete functional visibility, corrections and regressions.
5. Cross-RQ synthesis: distinct estimands and conflicting optimization objectives; show why the joint evidence advances the paper beyond separate benchmark comparisons.
6. Implications for AI-assisted/agentic software testing: treat SLM judgments as triage evidence, not independent correctness certificates; ensure independent functional checks for acceptance decisions; state limits without claiming deployed automation was evaluated.

**Key operation:** remove almost all specific counts that were already used to prove those findings in Results. A very small number of decisive values may be retained **only when indispensable** to the argument, not as reflexive repetition. Preserve the prose's causal discipline and consequence reasoning. The cross-RQ synthesis must not become a generic “accuracy alone is insufficient” cliché. It must identify the **observed competing objectives**, why the matched comparisons demonstrate this, and how that affects a validator's accept/reject/revise decision.

**Future Work:** Keep exactly three **argued** paragraphs, not a keyword-only list: (1) repository-scale validity and inter-file environment/context; (2) controlled ablations of feedback vs extra attempts and possibly executable tests, preserving equal budgets; (3) supervision-component isolation and selective/abstaining validation to manage missed failures and false alarms. Each should articulate current limitation, scientific question, and discriminating proposed experiment. **Do not repeat base/current full counts** at the start of each future-work paragraph.

Target **30–40% reduction** of current Conclusion/Future Work prose, keeping the reasoning density. Respect verified journal citation rules.

### J. References and Declarations

Do not cut sources arbitrarily, falsify DOIs, omit original necessary attribution, or compress bibliography with illegal style hacks. Remove references only if after responsible revision they are genuinely uncited and not needed, and then confirm they are not cited by any other retained source. Maintain exact journal style and declarations. Declarations may need to be added to the final LaTeX and could **increase** pagination; plan the page budget with them included. Check author metadata placeholders independently. Do not invent funding, repository links, ORCIDs or author contributions.

---

## 4. Cross-section repetition elimination matrix

The main agent must maintain an explicit **single authoritative location** for every repeated topic:

| Topic | Authoritative location | Allowed brief reappearance | Remove/reduce elsewhere |
|---|---|---|---|
| Central motivation and research gap | Introduction + essential literature comparison in Related Work | One-line Conclusion answer | Duplicated methods opening and repeated literature closings |
| Full wording of three RQs | Introduction | RQ1/RQ2/RQ3 headings | Second verbatim list in Methodology |
| Detailed taxonomic definitions | Taxonomy table / Methodology | Class names as needed | Repeated taxonomy exposition in Introduction/Setup/Results |
| Dataset dimensions and task partition | Study Design, split table | Denominators tied to specific Results cohort | Repeated global dataset summary in all RQs |
| Extraction/normalization and oracle | Methodology | Short validity boundary | Multiple long extraction explanations |
| Model roster and roles | Table 2 / Setup | Only named contrasts that support claims | Repeated list of model names/sizes in prose |
| Training and rationale design | Specialized Training | One-sentence scope/caveat in Threats | Multi-paragraph re-justification in Related Work and RQ2 |
| Hyperparameter ranges | Table 4 or real supplement | Only selection approach needed in text | Table values narrated in paragraphs |
| Tool diagnostic scope | Methodology and Table 5 | One direct RQ3 comparison | Repeated tooling tutorial in RQ3/Conclusion |
| Paired and clustered statistical units | Statistical Analysis | Short units in captions | Repeated explanations in each RQ's final paragraph |
| Full model-specific scores | Tables 6, 8, 11, 12 | One decisive example or contrast | Row-by-row prose and Conclusion |
| Change ledgers | Table 9, Figure 4, Table 12 | Mechanism/critical counterexample | Reenumeration of all transitions |
| Case observations | Representative cases in Results, supplemented if appropriate | One interpretive consequence | Table cases duplicated verbatim in prose |
| Absence of label-only ablation | Protocol + Threats | No causal overclaim elsewhere | Repeated paragraph-length caveat |
| Absence of iteration-only control | Revision protocol + Threats | Avoid causal claim elsewhere | Repeated full disclaimer in all sections |
| Scope of available tests/repositories | Oracle definition + Threats | Motivation for Future Work | Identical limitation at end of every RQ |
| Cross-RQ interpretation | Conclusion | Brief anticipatory finding in Abstract/Introduction | Another quantitative Results summary |

**Legitimate repetition is allowed** where different sections serve different purposes: abstract states findings, introduction motivates them, Results proves them, Conclusion explains their joint implication. Repeating the **same sentences, counts, and caveats** is not legitimate simply because the section changed.

---

## 5. Figure, table and case pruning: main agent decision gate

The goal is to retain a **minimal sufficient evidence set**, not to maximize the number of displays. Before removing a figure or table, ask: does it show a scientific relationship **not inspectable elsewhere**, reduce reading burden compared with prose, document an important unit/denominator, or support a key claim? If yes, keep. If no, consider removal or supplemental transfer.

**Initial positions, subject to main review:**

- Table 1 label taxonomy: **keep** unless equivalent authoritative definition is retained.
- Table 2 model roster: **likely keep** in compact form; verify exact model names, roles and parameter labels.
- Table 3 split: keep if it costs little and materially supports task-level partition documentation; don't narrate values again.
- Table 4 hyperparameter search: **supplement candidate** if authentic supplemental content can be provided.
- Table 5 Pyright diagnostic groups: keep if indispensable to interpreting what “Runtime warning” means; could integrate concisely into methods if that saves space.
- Table 6 RQ1 detector performance: **keep** as a principal result; reduce textual leaderboard.
- Figures 1–2: retain only if their distinct information (class consensus; alert-risk frontier) is not already communicated adequately; check legibility and floats.
- Table 7 cases: reduce to demonstrably necessary cases or move fuller ledger to supplement; do not duplicate the full table in prose.
- Table 8 RQ2 performance: **keep**.
- Table 9 RQ2 transitions: likely keep because it uniquely explains how the score changed, but check if it can be made more compact.
- Figure 3 RQ2 precision–recall: **first candidate for deletion** because Table 8 contains the operating-point data; decide after considering whether the plot makes the trade qualitatively clearer.
- Table 10 RQ2 cases: reduce/relocate if two opposite cases can make the point with less space.
- Table 11 static coverage/combinations: **keep** if preserving three RQ3 components.
- Figure 4 feedback transitions: **keep** if it distinctly communicates opposite-direction events; text should not recreate it.
- Table 12 revision outcomes: **keep**, including uncertainty and evaluable units.

Each decision must record: `KEEP`, `COMPACT`, `MOVE TO REAL SUPPLEMENT`, or `REMOVE`, with **reason, surviving source, impact on citations/refs, and before/after visual layout**. Never say “moved to supplement” unless that supplementary artifact actually exists in the submission package.

---

## 6. Mechanical and semantic verification

Main agent should automate **detection**, not delegate scientific judgment to a crude script. Suggested read-only scans:

- Extract headings, captions, labels and `\ref`/`\cite` usages to detect stale or unreferenced displays.
- Print repeated 4–8 word phrases across section files after normalization, then manually decide whether repetition is necessary.
- Compute per-section body word counts excluding bibliography, captions and LaTeX commands, alongside total PDF pages. Compare like-for-like before and after.
- Flag paragraphs with 4+ numbers or multiple `%` signs for the **numeric necessity test**; do **not** automatically delete them.
- Flag paragraphs that mention `Table`, `Figure`, `Fig.`, or `Tab.` and then provide long enumerations, for table-narration review.
- Flag repeated disclaimers: “not a proof”, “not a correctness oracle”, “no iteration-only”, “no label-only”, “does not establish”, “function-level”, “not a deployed”. Keep their strongest, best-placed versions.
- Flag repeated rhetorical frames: “This study differs...”, “What remains...”, “The evidence does not establish...”, “X has a bounded answer”, “The results show...”, “It is important to note...”, “Taken together”, “In conclusion”. Avoid automatic replacement with synonyms.
- Verify author-year citations, BibTeX, figure/table order, accessible captions, acronym expansion, source alignment and consistency of model identities.
- Confirm all intended primary tables exist and the prose's references point to the right displays.

### Manuscript-specific numerical integrity checks

The following must be verified against the sources if rementioned:

- RQ1 held-out: **113 tasks, 1,243 candidates**, reference **900 Correct, 343 failing**; Runtime/Functional/Syntax may overlap. `14` SLMs versus two hosted comparators is distinct from the 20 detector conditions used elsewhere.
- RQ1: trivial all-Correct comparator, Runtime vs Functional asymmetry, false alarms vs misses, and wrong unanimity. Do not transform wrong category assignment into an accepted defective candidate when an error alert was still raised.
- RQ2: same paired candidate cohort for base and four retained specialized variants. **Four selected checkpoints are different designs, not independent replication.** Preserve metrics in Table 8 and transition units in Table 9.
- RQ3: standalone tool comparisons are candidate-level; fixed union/conjunction values are **means over detector conditions**, not pooled candidate counts; feedback transition values refer to **24,835 valid detector–candidate pairs**, not 24,835 distinct programs.
- Revision: original attempted/evaluable populations differ across local/hosted protocols; Table 12 reports direct/agentic/hosted outcomes on **542 tasks** in the available revision slice, not the same cohort as held-out detector comparisons. No causal separation of diagnostic feedback from extra attempts.
- `Syntax` parent includes output-contract mismatch; `Runtime` parent includes timeout; do not treat parental categories as pure Python grammar and exception categories.

### Factual blockers to raise rather than edit through

**Blocker 1:** Methods' normalized candidate input versus Threats' raw generation input. Find actual prompt-construction code, logs or recorded specimens. Record the true detector input; update **every affected section** only after evidence establishes it.

**Blocker 2:** Raw-vs-normalized compilation claims and the 17 Syntax positives. Document which source representation each compile outcome uses; do not silently make `compile success` a proxy for delivery-contract compliance.

**Blocker 3:** The current source lists hosted model versions differently in places (e.g., the model roster says MiMo V2.5 while Results uses MiMo V2.6 Flash). Determine whether this is naming/version drift or an actual mismatch, and report to main rather than harmonizing by intuition.

**Blocker 4:** Ensure that standalone Pyright mapped warnings are not advertised as executable Runtime ground truth; code-environment mismatch is consequential to interpreting warnings.

**Blocker 5:** Review the current introduction and conclusion against actual revised results after pruning so any retained numeric examples and “majority of models” statements remain accurate.

---

## 7. Main agent: mandatory independent integration audits

### Audit 1: structural ownership and evidence completeness

Read **the entire revised manuscript sequentially**, not only diffs. For each retained RQ, answer:

- Is the research question visible and answered exactly once in depth?
- Are the full definitions, units, and cohorts located where the reader needs them?
- Can each substantive claim be traced to its exact table, figure, reference or qualitative case?
- Did a removed figure/table contain the only place where an important contrast or uncertainty was documented?
- Are there causal, generalization, confidence or deployment claims that evidence does not support?
- Are the analytic claims of RQ1, RQ2, RQ3 consistent with each other and with the Conclusion?
- Has every factual blocker above been resolved with source evidence or explicitly marked for the author?

Reject the revision if scientific content disappeared under the pretext of concision.

### Audit 2: independent prose and redundancy pass

**Reopen and reread this complete guide and all applicable installed writing skills**. For each section, mark any repeated number, caveat, case, study aim, RQ wording, display narration, or generic transition that fails the necessity tests. Read consecutive paragraphs aloud or in sequence; ensure each paragraph adds a new inferential step rather than paraphrasing the preceding one. Assess paper-level repetition, not just within-file repetition: each local subagent can write a good section that repeats an adjacent good section.

Perform an explicit **AI-slop audit** guided by the project's actual skills. Specifically reject: abstract claims without defined comparison; “This highlights the importance of...” endings; generic dual-benefit slogans; overbalanced pros/cons rhetoric unsupported by data; redundant “furthermore/moreover/taken together”; repetitive caution formulas; and any sentence that reads like promotional software claims instead of empirical research. Do **not** solve AI slop by changing every sentence into a shorter, equally generic sentence. Prefer substantive reasoning.

### Audit 3: compiled-layout and submission pass

Recompile with the real class and BibTeX/Biber setup. Record total PDF pages **including references and declarations**, section-level page use and float-only gaps. Inspect representative pages with dense tables and RQ transitions to check column overflow, bad float placement, caption density and tiny print. Never change Springer geometry to meet the goal. Check hyperlink/citation behavior and that figure/table numbering and references survive integration. Verify author metadata and statements are accurate, not placeholders. Check any supplement is real and cited. Do not call the paper complete while major placeholders or blocked source inconsistencies remain.

### After the audits: targeted third-pass editing

If length exceeds 18 pages, apply extra cuts **by descending safety**:

1. Remaining row-by-row narrative of tables already preserved.
2. Repeated methodological exposition across Methods and Setup.
3. RQ closings repeating entire subsection and Introduction rehearsing numeric results.
4. Duplicated qualitative case prose alongside existing case tables.
5. Figure 3 or other displays demonstrably redundant with tables, **only after evidence coverage check**.
6. Noncritical reproduction details transferred to a genuinely available supplement.
7. References with no surviving textual citation, only if genuinely unnecessary after rewrite.

If reaching 15 pages requires dropping essential research evidence, **stop at a scientifically defensible 16–18 pages rather than falsify or weaken the work**. If even 18 is impossible without material loss, report the constraints transparently and request an editorial choice from the author.

---

## 8. Deliverables and exact reporting templates

Each section editor must produce the edited `.tex` under the **real existing source path** plus a small report at e.g. `review_reports/<owned-file-stem>.md`:

```markdown
# Section Revision Report
Owner: <agent>
Owned source file(s): <real paths>
Skills actually read: <exact paths/names>
Baseline words: <method used + count>
Revised words: <same method + count>

## Claim and evidence preservation
- <each essential finding and its surviving source>

## Redundancy removed
| Original location | Problem | Action | Surviving location |
|---|---|---|---|

## Numbers and displays
- Retained decisive prose numbers: <reason each is necessary>
- Tables/figures proposed for keep/compact/move/remove: <rationale>
- References and labels affected: <exact list>

## Second-pass self-critique after rereading guide and skills
1. <problem found and repair>
2. <problem found and repair>
3. <problem found and repair>

## Cross-file requests and factual blockers
- <requests; never silently edit another owner's file>
```

The main agent must produce:

- Updated LaTeX project preserving real file structure and a **successful compiled PDF** if tools permit.
- `review_reports/MASTER_REVIEW.md` with the ownership map, skills actually used, before/after words by section, **25 → actual final page count**, removal/move table, unresolved issues, and a one-paragraph scientific-coverage verdict per RQ.
- `review_reports/CROSS_SECTION_REQUESTS.md` containing cross-file changes proposed/approved/resolved.
- `review_reports/EVIDENCE_PRESERVATION.md`: each key finding mapped to its surviving section and table/figure/case.
- `review_reports/FINAL_REDUNDANCY_AUDIT.md`: specific remaining intentional repetitions and why they are necessary, remaining avoidable repetitions (ideally none), consistency checks, and confirmation that the **guide and the writing skills were reread after editing**.
- `review_reports/FACT_CHECK_BLOCKERS.md` for evidence issues requiring author input; distinguish `RESOLVED_WITH_SOURCE`, `OPEN`, and `NOT_APPLICABLE`.

### Explicit acceptance criteria

A revision is **accepted** only if:

1. All real section files had a designated, exclusive editor and completed second-pass skill audits.
2. Main agent independently performed the full-paper integration and reread this guide and the actual skills.
3. The revised paper has a coherent, defensible argument **without row-by-row re-narration of tables**.
4. Each essential numerical result still exists somewhere verifiable and each interpretive claim has evidence.
5. Introduction previews rather than proves; Results argues rather than tabulates; Conclusion synthesizes rather than recites; Future Work is motivated rather than generic.
6. Each design caveat is correctly placed and does not recur as a formula throughout the manuscript.
7. No source/data changes or unsupported causal claims have been introduced.
8. All LaTeX cross-references, citations, figures, tables and publication metadata work; any unresolved empirical blocker is clearly identified and prevents falsely claiming final validation.
9. The actual compiled PDF's page count is measured. **15–18 pages is the editorial success target; scientific integrity outranks a numerical page goal.**
10. The final report explains **why each substantial cut is safe**, not merely how many words were deleted.

---

## 9. Ready-to-run orchestration instruction for the main agent

> You are the MAIN EDITOR for a journal paper. Read `18-parallel-manuscript-concision-review-guide.md` in full, the current manuscript PDF, the actual LaTeX source files and the installed academic-writing/SQJ/argumentative-results-writing skills. Your goal is to revise a 25-page paper toward 15–18 total pages, including references, by eliminating redundant exposition, duplicated numerical narration, repeated caveats, and manuscript-level repetition **without losing scientific evidence**. Do not produce a new Discussion section and do not alter results, protocol or journal template geometry.
>
> First discover actual LaTeX files and `\input`/`\include` dependencies. Assign **one subagent per actual section file with exclusive write access**; do not assume file names or allow multiple agents to edit a shared path. Supply all subagents the full guide, applicable real skills and their exact section ownership. Launch parallel editing only after assigning ownership and publishing the read-only evidence registry. Require each agent to inventory redundancy before edits, rewrite concisely, then **reread this guide and its writing skills and perform a second explicit self-audit**. Collect every diff and section report.
>
> After parallel work, integrate the revisions. Resolve cross-file duplication, carefully consider a Methodology+Experimental Setup merge, and review every figure/table's nonredundant role. Raise factual blockers about raw vs normalized detector input, Syntax compile signals and inconsistent hosted model names rather than guessing. **Reread the full guide and actual skills yourself**, independently review the whole article twice, compile and inspect the PDF, then run a final targeted concision pass if needed. Provide source/PDF outputs and a traceable master audit documenting safe deletions, preserved results, remaining caveats and actual page count. Treat 15–18 pages as a goal, not justification for deleting necessary evidence. Do not report completion with unresolved material discrepancies, missing source files, or unsuccessful compilation.

---

## 10. Final editorial principle

A strong empirical paper does not need to prove the same fact four times. **Introduce the problem once, define each construct once, present each full measurement in its authoritative display, develop the local inference once in Results, and synthesize its consequences in the Conclusion.** Repeat concepts across sections only when the rhetorical purpose genuinely differs. A shorter paper that removes its inferential chain is worse than a longer one. The goal is to remove words that do not contribute new evidence, reasoning or necessary precision.
