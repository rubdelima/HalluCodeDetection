# Final editorial report

## Scope

Bounded revision of `sqj/` against Guide 23 and `Review Assessment.md`. Existing-data analyses only;
no model, compiler, Pyright, benchmark or candidate execution; no reference label changed. Baseline
copies and hashes are in `baseline/`; the manuscript source was rewritten, not silently replaced.

## Before and after

| Dimension | Baseline | Revised |
|---|---:|---:|
| PDF pages | 18 | **15** (no declarations) |
| Active numbered headings | 28 (52 total incl. subsub and unused draft) | **20** numbered, no third-level result headings |
| Tables | 8 | **8** |
| Figures | 2 | **2** |
| Words in PDF text | 9,984 | 8,448 |

Exact heading inventory: Introduction; Background (3 subsections); Methodology (3); Experimental
Setup (4); Results and Discussion (3 RQ subsections); Threats; Conclusion. The unused Discussion draft remains excluded from the build (as in the baseline); its arguments are represented inside the RQ subsections, threats, and conclusion.

## What changed

1. **Thesis unified** in abstract, introduction, RQ answers, and conclusion: classification accuracy
   is insufficient; interception, diagnosis, and false alarms are separate dimensions; specialization
   moves the operating point; static feedback is not a free improvement; revision is complementary.
2. **RQ2 reinterpreted** with a new informedness column (0.312 base, 0.579 accuracy-oriented, 0.569
   weighted), paired differences, false-alarm decomposition, and a parametric cost analysis. The
   earlier "trade, not improvement" framing was removed.
3. **RQ1 uncertainty and denominators**: Table 4 now carries task-clustered intervals; the unanimity
   denominators (100 full sets, 91 exact, 9 wrong) and the 756-judgment reconciliation (20 Syntax +
   2 empty) are reported.
4. **RQ3 feedback** now reports task-clustered intervals: exact -1.07 pp (CI -4.48 to 1.63), alert
   recall +5.15 (1.30 to 10.22), FPR +4.49 (-0.09 to 10.23), plus the one-response sensitivity and
   the Pyright diagnostic-group decomposition with the 23-candidate effective sample.
5. **Revision** is retained as a complementary evaluation of single- and dual-agent protocols, with
   the retrospective initial side, extraction-version drift, stopping asymmetry, and absent
   iteration-only control stated. The hosted revision row and MiMo V2.5 were not reintroduced.
6. **Tables/figures**: Table 4 extended with intervals; Table 5 with informedness; Table 6 restored
   as paired transitions; Table 7 labels changed to Detector only/OR/AND with a precision note;
   Table 8 retained. The two figures are retained.
7. **Jargon and claims removed**: "Phase 5", "retained", "Best exact", "detecting and repairing
   failures require different evidence", the claim that agreement is no evidence, and the universal
   cost/superiority implications.

## New analyses: included and omitted

Included in main text: CIs, unanimity, 756 reconciliation, informedness, false-alarm decomposition,
cost ratios summary, feedback CIs, one-response sensitivity, diagnostic groups, revision caveats.
Detailed tables, the full cost grid, per-model CIs, parse rates, and group counts are in the
supplementary evidence package.

Omitted or deferred: logprob/threshold control (no logprobs stored); Pyright rerun with harness
imports (new execution, forbidden); iteration-only control (new experiment); same-extractor
re-evaluation of initial/final (new execution). These are stated as limitations, not resolved.

## Remaining author decisions

- Author names, affiliations, corresponding e-mail, ORCID.
- Competing interests, funding, contributions, data availability, ethics/consent, editorial AI
  disclosure.
- Final decision on whether to add the declarations page (page budget allows ~3 pages).
- Qwen 3.8 27B primary source (the bib entry names the Max variant); MiMo citation URL is the -RL
  card; Kowalczuk year is internally consistent but not externally verified in this session.

No result was changed because of a conflict with a frozen artifact. The only provenance correction
is documentary: all four checkpoints have local records (two outside the main results directory),
and the package marks this explicitly.
