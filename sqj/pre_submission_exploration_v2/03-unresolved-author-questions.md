# Unresolved author questions

Only facts the author must supply or decide. No answers are assumed; no declarations are written.

## Administrative and metadata

1. Full author list, affiliations (department, institution, city, country), corresponding author
   e-mail and ORCID. Current `main.tex:41-42` has placeholders.
2. Competing interests for every author (financial and non-financial), or explicit "none".
3. Funding sources and grant numbers, or verified "Not applicable".
4. Authors' contributions statement.
5. Data availability: which corpus, predictions, prompts, adapters and scripts exist, what may be
   legally shared, and under which license/conditions. Verified URLs/DOIs only.
6. Ethics/consent: whether human-participant or consent declarations apply; otherwise explicit
   "Not applicable".
7. Whether generative AI was used for **editorial** assistance (copy editing need not be declared;
   other drafting assistance may). The research use is already documented in Methods.
8. Confirmation of the special-collection deadline (the collection page retrieved on 2026-11-25
   shows no date; `main.tex:5` says 15 January 2027).
9. Layout decision: keep `iicol` two-column mode and the 18-page target; the journal instructions
   retrieved do not specify a page limit or a required column mode.

## Scientific scope decisions

10. How to describe candidate acquisition vs judgment temperature. The record: corpus generated at
    1.0; detector/judge/feedback/revision inference at 0.0. The author's AD-2 requires a stage
    distinction; the current "all inference 0.0" sentence cannot stand as written.
11. Hosted revision cohort: Phase 6 hosted runs and the hosted Phase-1 baseline use `mimo-v2.5`.
    Under AD-3, the manuscript may not name V2.5. Choose: leave the hosted revision cohort unnamed,
    describe it as a legacy endpoint, or drop it from the article. Stored rows cannot be retagged.
12. MiMo parameter count: the manuscript says 310B; the official V2.6 card reports 309B total /
    15B activated. Choose to omit the count or use the verified figure with the official source.
13. Revision statistics sentence: the manuscript describes McNemar + Holm for revision, but the
    stored McNemar/Holm output is Phase 6 final vs Phase 1 original for two hosted models. Choose
    (a) describe the bootstrap actually used for initial-to-final revision, or (b) report the stored
    Phase 6-vs-Phase 1 comparison as a separate, explicitly scoped result. No new test is permitted
    in this phase.
14. Whether the retracted/superseded T=0.0 corpus is mentioned anywhere; it is not the corpus behind
    the reported numbers.

## Model-scope definition

15. Define "small language model" operationally (the roster separates 14 local models up to 35B from
    two hosted comparators, but no explicit cutoff is written).
