# Section Revision Report: Methodology and Experimental Setup

Owner: `conc-methods` (exclusive editor)
Owned source files: `sqj/sections/02_methodology.tex`, `sqj/sections/03_experimental_setup.tex`
Skills and guides actually read: `sqj/guia/18-parallel-manuscript-concision-review-guide.md` (sections 0-2, directive D, section 4, deliverables), `sqj/guia/04-methodology-guide.md` (scope split, approved RQs, non-negotiable content), `sqj/guia/05-experimental-setup-guide.md` (non-negotiable parameters, subsection ownership), `sqj/guia/03-writing-contract.md` (dash, path, monospace and evidence rules), `scientific-argumentative-writing` (skill loaded and searched), `latex-anti-slop` (skill loaded), `sqj/review_reports/EVIDENCE_REGISTRY.md`.

## 1. Word counts

Method: comment lines and `table` environments removed, LaTeX commands stripped, tokens containing an alphanumeric character counted. Re-running the same script on the untouched baseline gives 1,418 + 1,401 = 2,819. The brief's "~2,679 body words" is about 95% of this count, so the equivalent brief-scale total is given in parentheses. Raw `wc -w` (keeps comments and floats) is given for reference only.

| File | Baseline prose | Revised prose | Cut |
|---|---|---|---|
| `02_methodology.tex` | 1,418 | 1,036 | 27.0% |
| `03_experimental_setup.tex` | 1,401 | 742 | 47.0% |
| Combined | 2,819 (brief: 2,679) | 1,778 (brief-scale: 1,690) | 36.9% |

Raw `wc -w`: 1,655 to 1,265 and 1,966 to 1,307 (total 3,621 to 2,572). Both revised prose counts sit inside the requested 1,650-1,850 band; the two files are now 58%/42% of the section prose, reflecting that setup rows were the more redundant.

ProseQA: `02_methodology.tex` score 0/100, `03_experimental_setup.tex` score 5/100. The only Setup flag is the triad "compiler information, exceptions, and failing tests"; it is a literal enumeration of the evidence given to a teacher, not rhetorical padding, and deleting an item would misstate the input. The earlier Methodology flag ("combinations are computed and reported") was rewritten as a record requirement, not a result claim.

## 2. Preserved methodological facts (authoritative surviving location)

- Benchmark source and size: 563 EvalPlus tasks from HumanEval+ and MBPP+ (`02:28-30`).
- 6,193 candidates and 18,579 rationale records; three teachers, one rationale per candidate (`02:30-33`).
- Task-level split: a task and all its candidates stay in one partition; per-split counts in Table 3 (`02:33-35`, `03:124-126`).
- Distinct units: task, candidate, rationale record; rationale records are not independent candidates (`02:37-43`).
- Execution-derived reference; passing tests is finite evidence, not a proof (`02:45-47`).
- Four top-level labels, contract mismatch as Syntax subtype, timeout as Runtime subtype, subtypes are not detector keys (`02:51-55`, Table 1 unchanged).
- Extraction contract: allowed recoveries and prohibited repairs; contract-mismatch versus grammar subtype (`02:57-64`).
- Aggregation: Syntax stops labeling, Runtime and Functional can co-occur, one count per label, Correct mutually exclusive (`02:66-71`).
- Detector input excludes labels, outputs and test results; unparseable response is an empty prediction kept in the denominator (`02:107-113`).
- Measures: exact-set accuracy, per-label TP/FP/TN/FN, unweighted macro average over four labels, Correct is positive, percentages carry support (`02:115-120`).
- Self-detection is model-matched and descriptive, not a ranking (`02:122-125`).
- Specialization: three teachers with identical reference-derived inputs, rationales are supervision not truth, validation selects, test used once, no label-only arm, combined-procedure attribution, Hsieh precedent (`02:129-140`; teacher names and inputs `03:114-120`).
- Three comparisons: tools alone, feedback to one judgment, five-cycle revision; offline combinations need a complete record (`02:144-154`).
- Statistics: task-clustered paired bootstrap, two-sided exact McNemar on paired discordant tasks, Holm family, no equivalence from a null result (`02:158-167`).
- Model roster and 4-bit quantized local weights; uncontrolled hosted precision; temperature 0.0; reasoning modes disabled (`03:17-19`, `03:67-73`, Table 2 unchanged).
- Model sources and all 22 Setup citation keys preserved (`03:75-84`).
- Generation prompts for HumanEval+ (body) and MBPP+ (complete function), code-only system instruction (`03:88-94`).
- 30-second limit per execution process, not per test case (`03:96-99`).
- Detector response schema: JSON keys are labels, values are justifications, predicted set is the keys present (`03:103-107`).
- QLoRA 4-bit NormalFloat, three base checkpoints, Optuna TPE over Table 4 ranges, causal cross-entropy, class-token weighting, validation accuracy or macro-F1 selection (`03:153-160`).
- Split seed 42, grouped greedy allocation, train-only balancing at 1:1:1 and 3:3:1 and train-only Syntax exclusion (`03:124-130`).
- Python 3.13.15, Pyright 1.1.414, fixed diagnostic groups (Table 5), compilation limited to grammar rather than contract, Pyright is not an execution oracle (`03:182-191`).
- Feedback block states diagnostics may be incomplete or incorrect; corrected and newly incorrect decisions counted separately (`03:215-220`).
- Revision: compile then Pyright, submit or revise, five cycles, last candidate on timeout, tests not exposed, one final EvalPlus run, no iteration-only control (`03:224-232`).

No number, denominator, model name, label, caption or citation key was changed. All 25 file-local labels are unchanged; all `\ref` targets resolve to labels in these two files; all citation keys survive (HumanEval/MBPP keys moved to the generation sentence; `liu2023evalplus` now appears only in Methodology). All five float blocks are byte-identical to the baseline.

## 3. Redundancy removed

| Original location | Problem | Action | Surviving location |
|---|---|---|---|
| `02:21-29` | Verbatim RQ list already in the Introduction (`00:50-58`) | Removed; replaced by one sentence naming three complementary comparisons | `02:19-22`; Introduction |
| `02:37-44` + `03:95-102` | Dataset size and split repeated in both files | Sizes stated once; Setup gives prompts only | `02:28-35` |
| `02:46-53`, `02:211` | Unit distinction stated twice (units paragraph and statistics) | Single statement in the units paragraph | `02:37-43` |
| `02:102-111` + `03:104-112` | Two near-verbatim extraction/normalization narratives | One authoritative narrative; Setup points to it | `02:57-64`; `03:93-94` |
| `02:113-120` + `03:114-122` | Labeling and aggregation narrated twice | One narrative; Setup cites Table 1 | `02:66-71`; `03:96-99` |
| `02:124-130` + `03:126-133` | Detector input and empty-prediction rule stated twice | Input rule once; Setup keeps only the schema | `02:107-113`; `03:103-107` |
| `02:139-144` + `03:135-139` | Self-detection defined twice | Definition once; Setup keeps one application sentence | `02:122-125`; `03:107-108` |
| `02:146-168` + `03:149-166` | Training design, teacher identity and no-label-only caveat stated twice | Design once; teacher identities once | `02:129-140`; `03:114-120` |
| `02:157-161` + `03:228-232` | Validation/test selection protocol stated twice | Protocol once; Setup keeps only the selection criterion | `02:132-133`; `03:158-160` |
| `02:172-179` + `03:247-253` | Pyright group list and tool caveats twice | Group names only via Table 5; scope caveats once | `02:145-147`; `03:184-191` |
| `02:181-193` + `03:275-296` | Feedback and revision conditions described twice | One-sentence conditions; mechanics once | `02:147-154`; `03:215-232` |
| `03:17-25` | Role prose duplicated the group headers and Role column of Table 2 | Compressed to one roster sentence | `03:17-19`; Table 2 |
| `03:167` | "All four retained adapters start from E4B" already encoded in Table 2 | Removed | Table 2 |
| `03:114-116` | "6,193 candidates expand to 18,579" repeated the Methodology count | Kept only "three records each" with Table 3 | `03:120` |

## 4. Display recommendations (proposals only; no float was edited)

- Table 1, operational labels: KEEP. It is now the sole place where the four definitions and the two subtypes appear; prose only names them.
- Table 2, model roster: KEEP and COMPACT. The Role column is fully predicted by the four group headers ("Generation, detection", "Base detector", "Specialized detection", "Generation, detection"). Dropping the Role column would cut roughly one third of the table width and remove most wrapped rows; the roster would then fit in about 20 lines instead of 32. Size must stay because parameter scale is used in RQ7.
- Table 3, split: KEEP. It is now the only place carrying the 366/84/113 and record counts; prose only cites it.
- Table 4, hyperparameters: KEEP in the main text. It is six rows and the only record of the search space; MOVE only if a real, accessible supplement is created, which is not established.
- Table 5, Pyright groups: KEEP. Prose no longer enumerates the five groups, so the table is now load-bearing rather than redundant.
- No table is proposed for REMOVE.

## 5. Proposed merged structure (main agent decides; files were not merged)

One section, `Study Design and Experimental Setup`, replacing the current §3 plus §4, with this order and float placement:

1. `Benchmark, Corpus, and Units` (current `02` §§3.1 design/units, split formula; Table 3 inserted here).
2. `Reference Outcomes and Failure Taxonomy` (current `02` §3.2; Table 1).
3. `Models and Inference Configuration` (current `03` §4.1; Table 2).
4. `Generation, Extraction, and Reference Evaluation` (current `03` §4.2 + the extraction paragraph of `02` §3.2; 30-second rule).
5. `Detector Protocol and Measures` (current `02` §§3.3 and 3.6 plus `03` §4.3 schema and self-evaluation sentence).
6. `Specialized Detector Training` (current `02` §3.4 design + `03` §4.4 distillation, partition, QLoRA; Table 4).
7. `Static Tools, Feedback, and Revision` (current `02` §3.5 + `03` §§4.5-4.6; Table 5).
8. `Use of Language Models in the Study` (current `02` §3.7, folded into the declarations if the venue prefers).

This order removes the two roadmap sentences that currently point across files, the duplicated "Section 4 gives the configurations" framing, and two of the three cross-file `\ref`s. Expected additional saving: 80-120 words and one heading level, with no factual loss. It also resolves the only structural oddity left, which is that the reader meets the taxonomy before knowing which models produced the corpus. The alternative, keeping two sections, remains defensible because Methodology carries no float-heavy content and Setup does.

## 6. Second-pass self-critique after rereading guide and skills

1. **Duplicate teacher-input claim.** The first pass preserved the same statement twice: "three teachers receive identical inputs" in Methodology and "each teacher received the task specification" in Setup. Rereading directive D ("single source of truth for specialization") exposed it. The second pass keeps the conceptual claim once in Methodology and leaves Setup with the identities, the evidence fields and the record count.
2. **The replacement sentence reproduced the removed list.** My first replacement for the RQ list packed five conditions into one sentence ("alone, combined, feedback, revision"), which was the deleted list in disguise. Rereading the guide's numeric and qualification tests, I rewrote it as three comparisons and moved protocol mechanics to Setup. This is the rhetorical version of the same defect the guide identifies.
3. **Tool caveats were still doubled.** The first pass left "neither tool observes the reference tests" in both files and the grammar-only limit in Methodology as well as Setup. The second pass assigns determinism and diagnostic scope to Methodology and the grammar-only limit, the no-reference-tests point and the timeout exclusion to Setup, so each caveat has one home.
4. **Residual table narration.** "All four retained adapters start from E4B" and "6,193 candidates expand to 18,579" repeated values that Tables 2 and 3 already carry. Both were removed on the reread, following the guide's rule that a table is a data carrier and prose should carry the inference.
5. **One evidence-contract flag survived the first pass.** ProseQA flagged "combinations are computed and reported" as a result claim without evidence. Since the combinations are reported with numbers in RQ3, the second pass converted the sentence into a scope condition ("require a complete record with both a tool output and a detector judgment") and left the quantitative claim where its evidence is.

## 7. Cross-file requests

- Introduction already holds the RQ wording verbatim (`00:50-58`); no change needed there. If the Introduction is later shortened, the three RQs must not be deleted, because Methodology no longer repeats them.
- RQ3 owns the quantitative combination results (its fixed-combination subsection, currently `06:33-38`); Methodology now states only the record condition for offline combinations.
- Threats (`08:19-20`) is the surviving statement of the raw-generation reading; do not "fix" it against `02:107` without evidence (blocker 1).
- No other file was read-modified or written by this agent.

## 8. Factual blockers (unresolved; statements preserved, not harmonized)

1. **Raw versus normalized detector input.** `02_methodology.tex:107` says the detector receives "the normalized candidate code". `08_threats_to_validity.tex:19-20` says "The detector also read the raw generation while the oracle scored normalized code". Both statements are preserved. The duplicate normalized sentence that existed at old `03:126` was removed as repetition, so the normalized claim now survives only at `02:107`; the conflict with Threats is unchanged. Status: OPEN, needs implementation evidence. Do not reconcile by copyediting.
2. **Temperature 0.0 versus generation 1.0.** `03_experimental_setup.tex:70-71` states "All inference used a temperature of 0.0". `EVIDENCE_REGISTRY.md:42` records that the detection corpus was generated at 1.0. The 0.0 statement is preserved verbatim in Setup; the duplicate in old `02:44` was removed. Status: OPEN; the "all inference" scope is unverified for generation. Do not change either side without the run configuration.
3. **MiMo version.** `03_experimental_setup.tex:62` and `03:83` say "MiMo V2.5"; `04_results_rq1.tex:80` and `04:154` say "MiMo V2.6". A third mention outside these files was removed during concurrent editing, so the conflict is now Setup versus RQ1. The Setup name is preserved exactly as it was. Status: OPEN; do not harmonize by guess.
4. **Compile scope.** `03_experimental_setup.tex:184-187` keeps the limitation that compilation checks grammar, not delivery-contract compliance, so it cannot be treated as a Syntax oracle. Status: RESOLVED_WITH_SOURCE in text; preserve in any merge. RQ3's 17/17 composite Syntax result remains bounded by this statement.

## 9. Verification performed

- Targeted reread of both edited files after the second pass.
- ProseQA audit run on both files (0/100 and 5/100).
- `chktex` on both files: no errors; only the pre-existing pagereference spacing warnings on the untouched `\label` lines and one intersentence-spacing suggestion after "Gemma 4 E4B IT".
- Brace balance 0 and `\begin`/`\end` counts matched in both files.
- No em dash, en dash, `\texttt`, repository path, internal phase name or configuration key in either file.
- All five float blocks verified byte-identical to the baseline; no caption text changed.
