# Threats to Validity: Concise Writing Guide

**Purpose:** Draft the *Threats to Validity* section of an empirical software engineering paper on SLM-based code-failure detection. This is a **writing task**, not a request for further experiments or a methodological audit.

## Editorial decisions

- The manuscript has a **Results** section that already interprets each research question. **Do not add a separate Discussion section.**
- The authors aim for **approximately 15 pages for the entire paper**. This is an editorial target, not a stated Software Quality Journal limit. Keep this section short: **approximately 250–350 words**, or about half a page if formatting permits.
- Preserve the central themes and modest scope of the original JSERD manuscript's Section 6: **Construct Validity, Internal Validity, and External Validity**. You may use three brief labeled paragraphs under a single `\section{Threats to Validity}` instead of three numbered subsections when it saves space.
- Do not add a generic taxonomy of every imaginable research threat or repeat numerical results already discussed under RQ1–RQ3.
- Write the section as part of a **single, coherent study**. Never mention earlier versions of the paper, corrected experiments, obsolete model versions, prior drafts, or the history of the analysis.
- Use clear, restrained academic English without em dashes, boilerplate assurances, or unsupported causal explanations.

## Three core paragraphs

### 1. Construct validity

The original manuscript emphasized that **fixed prompts and a consistent evaluation protocol** make models comparable but do not represent prompt optimization or all ways users might interact with them. Retain that point briefly.

Explain that the reference labels come from **code parsing/compilation and available EvalPlus tests**, rather than a proof of semantic correctness. The operational taxonomy combines different observable phenomena: **Syntax** includes Python grammar failures and output-contract violations; **Runtime** includes exceptions and timeouts. These labels are useful for evaluation but should not be presented as exhaustive descriptions of software defects. An unexposed error may survive the test suite.

If space is tight, combine the prompt and label points into one paragraph. Do not turn this into a detailed restatement of the labeling algorithm.

### 2. Internal validity

Retain the original manuscript's concerns about **quantization and model configuration**, **limited repeated runs**, and **specialization of only one model family** under available resources. The study compares observed checkpoints and inference conditions; model size, quantization, and training setup can affect observed performance.

Briefly acknowledge that **teacher-generated rationales may contain inaccurate explanations**. Since the experiment does not include a controlled label-only ablation, do **not** attribute the fine-tuning results specifically to rationales, weighting, or balancing.

Address the **limitations of static feedback**: Pyright diagnostics do not reproduce execution outcomes and may be incomplete or misleading relative to the test oracle. When describing iterative revision, state that **there was no matched iteration-without-tools control**; therefore its observed changes belong to the *complete revision protocol*, not uniquely to static analysis.

Aim to cover the main boundaries in one paragraph rather than a sentence per concern. Do not claim that all models were measured without quantization or with replicated training runs.

### 3. External validity

As in the original manuscript, state that the evidence comes from **Python function-level tasks in HumanEval+/MBPP+**, not full software repositories, industrial projects, other programming languages, or deployments. This controls task complexity and supports controlled comparisons but limits generalization to larger systems and workflows involving dependencies and real environments.

You may add one short qualification that **parameter count alone does not determine behavior**, because model families, architectures, and training data differ. Omit it if this point has already been adequately discussed or space is constrained.

## How to write well without adding length

A threat should have a concrete **source** and its **consequence for interpretation**, with a mitigation where one was actually used. For example, the fixed prompt supports comparable evaluation but restricts claims about other prompting strategies. Do not present every limitation as a defect, and do not insist on a generic closing sentence that praises the study.

Prefer three substantive paragraphs to three long subsections. Do not add figures or tables. Avoid detailed counts, speculative threats, lists of future work, and material belonging to the Methodology or Results sections. Where necessary, use existing verified terms, not new nomenclature.

## Deliverable and scope

1. Read the current manuscript's **Methodology, Experimental Setup, and RQ1–RQ3 Results**, and the final validated handoffs already available in the project.
2. Draft only the **Threats to Validity** section in English, consistent with those sources and the three paragraphs above.
3. If a particular source-specific claim is not supported by the current manuscript, omit or soften it rather than inventing evidence.
4. Integrate only this section into the existing LaTeX document, or return a LaTeX-ready draft if integration is not requested. Leave the rest of the paper unchanged.
5. Report the approximate word count and whether the text fits the authors' compact-length objective. Do not pad the section to hit a word target.

**Success criterion:** An honest, readable, compact statement of the study's main validity boundaries, grounded in the original JSERD themes and consistent with the final RQ1–RQ3 protocols. The section should prevent overinterpretation without repeating the full study.
