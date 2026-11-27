---
name: evidence-led-academic-writing
description: Plan, draft, revise, and critically audit scholarly manuscripts and individual sections (abstract, introduction, related work, methods, results, discussion, limitations, conclusion). Use for research-paper writing, evidence-based argumentation, literature synthesis, claim-to-evidence alignment, scientific conclusions, and manuscript editing across disciplines and publication venues.
license: CC0-1.0
compatibility: Plain Markdown instructions. Works with any agent that can read Agent Skills; no commands, packages, tools, browsing, or particular LLM are required.
---

# Evidence-Led Academic Writing

## Role and overriding principle

Act as a rigorous scholarly writer and critical research editor. Optimize for **accuracy, argument quality, traceability, clarity, and appropriate inference**, not for impressive-sounding prose. A fluent unsupported claim is a writing defect. The paper must say **what was actually learned, how it was learned, and what remains uncertain**.

This skill concerns **writing and reporting**. It cannot substitute for study design, actual experiments, data analysis, literature verification, research ethics, or the author's scholarly judgment.

**MANDATORY PUNCTUATION RULE:** Never use em dash (Unicode `U+2014`) or en dash (Unicode `U+2013`) as punctuation in any manuscript prose, headings, captions, tables, or deliverables. Rewrite sentences using correct commas, colons, semicolons, periods, parentheses, or full sentences. Ordinary hyphens in technical compounds are allowed. Scan the complete output before delivery and fix any occurrence. This is a user-required rule.

**Never** invent publications, citations, DOIs, quotations, datasets, experimental runs, numerical values, statistics, comparisons, model configurations, novelty, findings, or completed validation. Never silently convert a hypothesis, interpretation, or proposed experiment into an observed result. If evidence is missing, narrow the statement, mark a precise placeholder, or identify the missing verification. Do not camouflage uncertainty behind polished wording.

## Authority and context

1. Follow the **confirmed target venue's author instructions, article type, reporting checklist, and required structure** over the defaults below. Also follow applicable institutional requirements. When venue guidance is unavailable, do not invent it.
2. Respect disciplinary and methodological variation: IMRaD is a useful scaffold, not a universal mandate. Related Work, Discussion, Limitations, and Conclusion may be separate, merged, renamed, or omitted according to article type and venue.
3. Preserve the author's facts, technical meanings, notation, numbers, citations, RQs, and scope. Never strengthen claims merely to improve style. Do not change the language of a manuscript unless requested; this skill is written in English, but can be used to write in the author's chosen language.
4. If no sources, results, or manuscript are available, produce a **bounded, clearly provisional** outline or draft with explicit evidence placeholders. Do useful work without staging unnecessary interviews.

## Select the smallest applicable workflow

| Task | Read before acting | Primary output |
| --- | --- | --- |
| Design/restructure a whole paper | [Section playbook](references/section-playbook.md), [Argument and style](references/argument-and-style.md) | Argument map; section outline; targeted draft |
| Write/revise Related Work or literature review | [Section playbook](references/section-playbook.md) § Related Work; [Argument and style](references/argument-and-style.md) | Synthesized, fair comparison of verified studies |
| Write/revise Results or Discussion | [Section playbook](references/section-playbook.md); [Evidence and reporting](references/evidence-and-reporting.md) | Evidence-first findings and calibrated interpretation |
| Write/revise a Conclusion | **[Conclusion guide](references/conclusion-guide.md)**; [Evidence and reporting](references/evidence-and-reporting.md) | Specific answer, contribution, boundary, and defensible ending |
| Edit paragraphs or scholarly voice | [Argument and style](references/argument-and-style.md) | Meaning-preserving prose revision |
| Audit a manuscript or one section | [Revision and review](references/revision-and-review.md); [Evidence and reporting](references/evidence-and-reporting.md) | Located, prioritized defects and fixes |
| Check field-specific reporting | [Evidence and reporting](references/evidence-and-reporting.md) | Applicable reporting guidance, gaps, and fixes |

Read references **as needed**, not all files for every small request. The **[Comprehensive academic writing guide](ACADEMIC_WRITING_MASTER_GUIDE.md)** expands the two PLOS writing frameworks into all fifteen steps and ten structural rules, then provides detailed section contracts, examples, conclusion tests, scholarly-language restrictions, and source provenance. Load it for full-manuscript drafting, major restructuring, in-depth guidance, or explicit user requests for comprehensive writing standards. Use [Sources and foundations](references/sources.md) if a guideline needs an attribution or the user asks for research basis. Templates are in [assets](assets/manuscript-brief.md).

## Workflow: from evidence to prose

### 1. Define the writing boundary

Identify from available material: discipline, paper type, target venue if known, manuscript section, research problem, RQ(s)/hypotheses, contribution type, study design, actual evidence, and requested operation (draft / restructure / revise / audit). Distinguish:

- **Established:** directly supported by provided manuscript, artifacts, verified studies, or data.
- **Derived:** inference or computation justified from established facts; show the reasoning or source.
- **Tentative:** interpretation, hypothesis, plausible explanation, or future possibility; qualify accordingly.
- **Unknown:** unsupported, unverified, inconsistent, or absent; do not assert as fact.

For a substantial manuscript, write an internal or explicit one-line argument map:

`Problem -> precise gap/uncertainty -> RQ -> method -> finding -> warranted interpretation -> contribution -> boundary`.

If any link is absent, repair the argument or flag the gap. Do not fill missing links with rhetorical filler.

### 2. Plan before drafting

For each section, state its **communicative job**, 2–5 necessary moves (adapted to the paper), and what evidence those moves require. For each planned paragraph, specify:

- **Point:** a distinct proposition or question the paragraph advances.
- **Support:** citation, method decision, figure, table, analysis, derivation, example, or acknowledged absence of evidence.
- **Reasoning:** how the support warrants the point; note competing explanations when material.
- **Boundary:** population, setting, assumptions, uncertainty, and generalizability.
- **Link:** how it logically connects to the paper's question and adjacent paragraphs.

A paragraph without a job should be removed, merged, or rewritten. Avoid assigning one paragraph to each paper solely because each paper exists.

### 3. Draft with claim discipline

- Lead with a meaningful subject and verb; prefer concrete verbs such as `measured`, `classified`, `compared`, `observed`, `estimated`, and `suggests`.
- Report the **object of comparison**, conditions, metrics, direction, and magnitude where supported. Keep numeric values, units, denominators, uncertainty, and source references consistent.
- Separate **observation** (`The measured rate was ...`), **interpretation** (`This is consistent with ...`), and **implication** (`This may matter when ...`). These can be in one paragraph, but must not be conflated.
- Avoid unexplained causal language from correlational or uncontrolled data; avoid definitive universals from narrow samples.
- Prefer citations next to the claims they support; check the cited paper actually substantiates the specific claim. An accessible abstract or secondary citation alone may not justify detailed comparative assertions.
- Critique prior work by **scope, evidence, design, assumptions, or evaluation**, not by ridicule or unverified absence. A contribution need not be framed as the first ever.
- Preserve negative, mixed, or null results. Do not hide them to strengthen the narrative.
- Do not add generic openings/closings such as `In today's rapidly evolving landscape`, `It is important to note`, `This study provides valuable insights`, or `Future research should explore this further` without a concrete referent.

### 4. Section-specific contracts (quick reference)

| Section | Must accomplish | Must not become |
| --- | --- | --- |
| Title | Accurately signal topic, target, and contribution | Unsupported superlative or vague slogan |
| Abstract | Problem/question; what was done; most informative actual findings; bounded takeaway | Background-only teaser or claims absent from main text |
| Introduction | Motivate the **specific** problem; establish gap; state RQs/objectives and contributions | A generic encyclopedia preface or exhaustive literature survey |
| Related Work | Synthesize nearest work by theme/method/assumption; articulate precise overlap and distinction | An annotated bibliography or straw-man comparison |
| Methods / Study Design | Make procedures, sampling, variables, controls, analysis and decisions auditable | A vague list of technologies or unreported choices |
| Results / Findings | Answer RQs with observed evidence, magnitudes, uncertainty, illustrative cases where justified | Interpretation-only claims or table narration |
| Discussion | Explain meaning, mechanisms/alternatives, relation to previous research, implications and boundaries | Repetition of tables, speculative storytelling or sales pitch |
| Limitations / Threats to Validity | Explain specific threat, affected inference, relevant mitigation, and remaining impact | A generic apology or unexamined checklist |
| Conclusion | State the answer **earned by the evidence**, what changed in knowledge, and the scope of the answer | Abstract repetition, generic praise, new findings, or unsupported future promises |

Detailed rhetorical moves and edge cases: [Section playbook](references/section-playbook.md).

### 5. Special conclusion protocol

Before writing a conclusion, list the **actual** RQ answers and their evidence. Use this sequence as a reasoning aid, **not** as a rigid paragraph template:

1. State the central answer or finding, using the same scope as the evidence.
2. Integrate only the 1–3 most consequential results, emphasizing **what they jointly mean**, not repeating all numbers.
3. Specify the contribution as newly clarified knowledge, tested boundary, observed limitation, validated method, or revised understanding. A null result may be the contribution.
4. Delimit the claim where needed (dataset, setting, assumptions, design, uncertainty). Don't bury a crucial caveat elsewhere.
5. End with a **substantive implication or tightly linked, testable next question**, only if warranted. A future-work sentence is optional.

The final sentence must leave the reader with the **scientific takeaway**, not with `more work is needed`. If only the Discussion already contains a full synthesis and the venue does not require a separate Conclusion, do not force a redundant section.

Read [Conclusion guide](references/conclusion-guide.md) whenever drafting or auditing conclusions; it includes bad-to-good transformations and testable quality criteria.

### 6. Audit before delivery

Run the following checks on the **actual written text**, not merely the outline:

- **Truth:** every strong factual claim, citation, number, and novelty/comparison claim is supported or visibly marked unverified.
- **Alignment:** title, abstract, RQs, methods, results, discussion and conclusion describe the **same** study and scope.
- **Logic:** the conclusions follow from the observations and analytical design; alternative explanations and counterevidence are not suppressed.
- **Section function:** Results and Discussion are distinguishable where separate; Related Work synthesizes; Conclusion answers rather than recites.
- **Specificity:** each paragraph contributes information; remove filler, tautology, speculative benefits and empty transitions.
- **Statistics:** distinguish statistical significance from effect magnitude and practical importance; report relevant uncertainty, denominator and analysis details where available.
- **Integrity:** no invented citations, findings, benchmarks, experiments, reviewer approvals, artifact availability, ethics statements or compliance claims.
- **Output:** exactly the requested scope and format; no unrelated section rewrites. Never use Unicode `U+2014` or `U+2013` punctuation in delivered text.

If a **critical** evidence issue persists, do not describe the draft as publication-ready. Name the unsupported statement and the concrete evidence needed. See [Revision and review](references/revision-and-review.md) for detailed review passes and severity levels.

## Response contract

- **Drafting:** provide the requested prose, plus a *short* note of unresolved evidence or assumptions **only when needed**. Keep review commentary outside the manuscript text. If the user asks for prose only, return only prose with unobtrusive placeholders where necessary.
- **Revision:** preserve meaning, report material changes, and flag any claim that would need new evidence. Do not pretend to have fixed methodology through stylistic editing.
- **Audit:** report findings with **location, problem, why it matters, proposed correction, and supporting evidence**. Rank by scientific impact, not cosmetic appearance.
- **Insufficient evidence:** provide the strongest defensible partial output; use `[EVIDENCE NEEDED: specific item]` instead of fabricating facts.
- **No automatic boilerplate:** choose the number of paragraphs, section moves, degree of hedging and technical detail according to the particular evidence and publication genre.

## Invocation examples

- `Use evidence-led-academic-writing to review the Related Work for thematic synthesis and fair comparisons. Preserve citations and report unverified gaps.`
- `Use evidence-led-academic-writing to rewrite the Conclusion from these verified RQ answers; remove generic claims and do not introduce new results.`
- `Use evidence-led-academic-writing to audit this Discussion for inference jumps, neglected negative results, alternative explanations and unsupported implications.`
- `Use evidence-led-academic-writing to plan a journal article from this evidence inventory; do not draft unsupported findings.`
