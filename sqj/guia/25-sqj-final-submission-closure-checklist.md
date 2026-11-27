# SQJ final submission closure checklist

**Purpose:** Finish the existing manuscript and prepare it for submission. Scientific writing, evidence exploration, and experimentation are closed. This is a bounded copy-editing and submission-preparation checklist, not another scientific revision guide.

**Working manuscript:** the current SQJ LaTeX project corresponding to `main(7).pdf` (16 pages before declarations), titled *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*. Do not use `main(8).pdf`, which is the earlier JSERD manuscript used for comparison.

**Target:** Software Quality Journal, Original Paper, collection *Artificial Intelligence and agentic-based automation for software testing*. The official collection deadline is 15 January 2027 (checked 27 November 2026).

Official sources:
- https://link.springer.com/journal/11219/submission-guidelines
- https://link.springer.com/collections/fhbcieibih

## 1. Non-negotiable scope

- [ ] Work on the existing SQJ source, not a new manuscript. Preserve the title, three RQs, eight tables, two figures, current simplified structure, and all approved findings.
- [ ] Do not run any new experiments, model inference, training, candidate execution, static analysis, benchmark evaluation, statistical calculations, or exploratory analysis. Do not delegate any work to exploration agents. LaTeX compilation and submission-file checks are allowed.
- [ ] Use the corrected writing handoff and Guide 24 as documentary references only. Do not reopen accepted methodological decisions. Do not add the previously excluded benchmark case to the manuscript.
- [ ] Preserve the author target of at most 18 pages including references and declarations. This is not a stated SQJ page limit. Do not manipulate margins, fonts, or spacing to meet it.
- [ ] Do not invent affiliations, authorship, declarations, repository URLs, licenses, or missing methodological details. No additional scientific revision is required after completing this checklist.

## 2. One bounded textual cleanup (writing agent)

These are the specific remaining edits identified in the final review of `main(7).pdf`. Apply them once, without changing results or rewriting entire sections. Page numbers refer to that PDF.

| Location | Required edit |
|---|---|
| p. 3, Related Work | Replace the claim that compilation answers an import-level question with: “Compilation checks whether the source can be compiled, while type checking reports possible faults without observing execution.” |
| p. 5, Evaluation and Statistical Analysis | State that RQ1/RQ2 exact-set predictions use per-label majority. Table 4 uses the presence of an error label in the aggregated set. Historical direct binary-majority analyses use a separate convention; nine cells differ. Identify the convention where relevant without changing any results. Do not imply that repeated inference exposes teacher rationales to the detector. |
| p. 5, Statistical Analysis | Distinguish the 10,000 task-clustered draws for new RQ1/RQ2 intervals from the 2,000 task-and-detector draws for feedback. Preserve the original provenance of historical self-detection and revision intervals. Describe added analyses as exploratory, not as editorial responses to reviewers. |
| pp. 6–7, Training | Remove the stale assertion that two checkpoints have only configuration records. Replace it with “All four checkpoints are supported by local training and validation records.” Keep 54 recorded trials, 41 complete, across three databases and four studies. Restore the documented reference-derived teacher evidence (compiler information, exceptions, failing inputs and expected/observed outputs); distinguish it from detector inputs. Do not assert teachers saw the entire test suite. Fix “Training pair a candidate.” |
| p. 7, Static Analysis and Tool-Assisted Revision | Replace the contradictory once-without/once-with statement: “The feedback experiment compared the aggregated no-feedback baseline with a single judgment receiving compiler and Pyright diagnostics. A retrospective single-response sensitivity analysis assessed the influence of aggregation.” Keep whole-set majority, 19 ties, six missing responses, and all three sensitivity indices. |
| pp. 8–9, RQ1 | State that no stored individual prediction had an empty label set, but 18 records carried inference-error indicators and nine aggregated predictions were empty. Do not assert that all inference calls succeeded. Describe the two Runtime-only empty sets as empty aggregated predictions, not empty responses. Keep the five reconciled categories and both unanimity conventions. |
| pp. 9, 13, RQ2 and Threats | Replace the unsupported exclusion of formatting effects with: “Most of the reduction in false alarms occurs among Functional-only predictions rather than Syntax-only predictions, although the influence of response formatting cannot be isolated.” Do not imply a reduction in a predicted class identifies its cause. |
| Throughout | Use “observed operating points” instead of implying an established optimal frontier. Use “the direction persisted under single-response aggregation” instead of claiming that aggregation cannot explain any effect. Describe unsupported diagnostic cases as associated with regressions, not proven causes. For feedback exact agreement, say that a clear difference was not established; do not infer equivalence. |
| p. 13, Threats | Clarify in one sentence that informedness measures observed decisions, not discrimination across alternative thresholds. Keep the existing four validity dimensions; do not expand the section into a new investigation. |
| Introduction and conclusion | Make the intended scenario explicit: prospective triage when test outcomes are not available, not a replacement for accessible tests or a measured efficiency improvement. Preserve the substantive conclusion on specialization, recall, false alarms, and static feedback. |

Remove process-specific phrasing such as “the earlier 734,” “the earlier reading,” “added for this revision,” “Phase 5” and “frozen artifact.” Preserve historical extraction provenance and identify retrospective or exploratory analyses accurately. Replace informal wording such as “not a free improvement” with precise statements of observed gains and limitations. Avoid em dashes. Do not create new subsections or duplicate caveats. If needed, restore the already documented software versions (Python 3.13.15 and Pyright 1.1.414), task split seed 42 and grouped greedy allocation, and JSON label-key response schema from `main(6).pdf` in compact prose; do not investigate new configurations.

### Small presentation fixes

- [ ] Define CI in the abstract and all remaining acronyms (LLM, TP, FP, TN, FN, FPR, FA, LoRA, etc.) at first use or in table notes as appropriate.
- [ ] Table 4: clarify that the displayed confidence intervals are for exact-set accuracy and alert precision, not every column.
- [ ] Table 5: always-Correct precision is undefined, whereas informedness is zero.
- [ ] Retain the corrected Table 6 value of 340 and all corrected values approved in Guide 24. Preserve the borderline interpretations of feedback FPR and balanced-accuracy informedness.
- [ ] Keep the 27B Qwen identity as recorded without citing the Max variant as its card. Check the MiMo reference against the already recorded model identifier; if a variant-specific match is unavailable, describe the citation as a family reference rather than assert a precise variant. Do not guess or initiate research about model provenance. Keep official publication year for online-first papers.

## 3. Author-only information (complete before submission)

Supply actual information to the agent. Never substitute plausible defaults. The present PDF has a placeholder affiliation and corresponding email, and its declarations are absent.

- [ ] Confirm complete author list, order, corresponding author, affiliations (department where applicable, institution, city, state where applicable, country), active email, and ORCIDs where available.
- [ ] Confirm all authors' approval of the final manuscript and consent to submit. Confirm that the work is not published or under concurrent review elsewhere, subject to the collection's policies.
- [ ] Confirm funding and grant identifiers, competing financial/non-financial interests, contributions, applicable ethics and consent information, and any acknowledgments.
- [ ] Confirm actual data/code availability and applicable reuse conditions.
- [ ] Confirm the nature of any AI-assisted writing. SQJ exempts copy-editing alone from disclosure, not generative editorial content. Document scientific LLM use and any reportable generative editorial use in Methods or another suitable section; accurately identify tools and purpose. Authors remain responsible for the content. Do not claim copy-editing only if substantive generative drafting occurred.

### Compact declarations template (English; replace all brackets)

Use `Statements and Declarations` before References. Include the relevant statements and enter the same author-confirmed information in the submission system. The journal specifically requires author contributions and competing interests in the interface. Ethics and consent statements are conditional on applicability. The following are templates, not factual declarations:

```text
Funding: [Confirmed funding sources and grant numbers, or a truthful statement that no funding was received.]

Competing interests: [Confirmed relevant financial and non-financial interests, or a truthful declaration of none.]

Author contributions: [Actual contributions of each author; identify contributors by name or consistent initials.]

Data availability: [Actual URL/version/DOI, description of accessible research data, and any access or reuse restrictions.]

Code availability: [Actual URL and tagged release/commit, with applicable license or access conditions.]

Ethics approval and consent: [Applicable approval/consent details, or not applicable if confirmed.]
```

If appropriate, provide a separate consent-for-publication statement. Place applicable acknowledgments in accordance with the title-page instructions. If reportable AI use occurred, include an accurate statement in Methods or a suitable alternative location, rather than relying on a generic declaration. Author biographies and photographs are desired by SQJ, not stated as a universal mandatory item.

## 4. Replication repository (author and packaging agent)

Use the existing project and previously generated artifacts. No regeneration of experimental results.

- [ ] Prepare the actual GitHub repository and a stable release/tag or commit. Optional: archive the release in a repository issuing a DOI. Test that the intended reviewers can access it.
- [ ] Provide a README mapping RQ1–RQ3 and tables/figures to the stored evidence and analysis scripts; describe environment, dependencies, inputs, outputs and commands for reproduction. Include a clear distinction between existing results and optional instructions for users who wish to rerun experiments.
- [ ] Include, insofar as rights and practical access allow, task identifiers/splits, stored candidates and labels, predictions, diagnostic records, revision outcomes, training configurations/checkpoint identifiers, verified analysis scripts/tables, and figure-generation scripts. If artifacts cannot be redistributed, document precisely what is unavailable and how it can be accessed. A repository URL alone does not establish full reproducibility.
- [ ] Include the corrected analysis artifacts, not obsolete erroneous derived tables. Retain evidence history separately, clearly marking superseded files. Do not modify original records. Do not rerun analysis to create the release.
- [ ] Remove credentials, API keys, private paths and non-shareable information from the distributable copy. Confirm rights and appropriate licenses for code, generated data, and third-party material; do not redistribute model weights without permission.
- [ ] Add the actual repository and release link to the Data Availability and Code Availability statements. Public data sharing is strongly encouraged; the data availability statement itself is required for original research. Do not claim that data are public before they are accessible.

## 5. Build and formal submission gate

- [ ] Insert confirmed declarations and author metadata; remove all template placeholders. Compile with the existing `sn-jnl` Springer Nature LaTeX configuration. Keep `iicol` unless the journal's submission interface explicitly requires otherwise; the consulted instructions do not mandate single-column layout.
- [ ] Confirm compiled PDF has at most 18 pages, abstract 150–250 words with defined abbreviations, 4–6 keywords (retain six), at most three heading levels (retain current two), author-date citations, and no citations in abstract or conclusion.
- [ ] Check no undefined citations or cross-references, no compilation errors, and no visible clipping or overflow. Check both figures at final size, including legibility, embedded fonts for vector artwork, line thickness and grayscale distinction. Check raster resolution if applicable (line art 1200 dpi, halftones 300 dpi, combination art 600 dpi). Keep captions and numbering compliant. Do not redesign readable figures unnecessarily.
- [ ] Prepare `main.pdf` and the complete editable LaTeX source bundle: `.tex`, bibliography, class/style files and original figures, plus relevant supplemental material. Check that the package builds using its existing inputs. Upload individual files or ZIP as the portal requests.
- [ ] Prepare a short cover letter naming the collection, the contribution (reliability of SLM validation and complementary static feedback), originality and author approval, using confirmed information only. Do not promise universal effectiveness or operational savings.
- [ ] Submit through the official SQJ page, select Original Paper and the correct collection, fill author/funding/contribution/interest information consistently, preview the uploaded manuscript, and obtain author approval before clicking Submit. Preserve the submitted PDF and source package and confirmation ID. Do not submit automatically without authorization.

## 6. Finish condition

Deliver only the final compiled PDF, editable source bundle, replication link/version, and a short checklist recording completion or genuine missing author information. If the author has not supplied a required declaration, mark `BLOCKED_AUTHOR_METADATA`; if the repository or source package is incomplete, identify the actual missing item. Otherwise mark `READY_FOR_SUBMISSION` after the final build and author approval.

**Stop here.** Do not propose new scientific analyses, a new research guide, further exploratory work, or changes to research questions. The scientific manuscript is closed; the remaining work is submission preparation.
