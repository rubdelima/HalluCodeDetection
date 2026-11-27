# 25 — Final scientific writing closure (Guide 24)

**Status:** `BLOCKED_AUTHOR_METADATA`.
**Working version:** the 15-page manuscript revised to **16 pages**.
**Final PDF:** `sqj/main.pdf`.
**Source package:** `sqj/submission_source.zip`.

The experimental and evidence phases are closed. No inference, benchmark
execution, statistical analysis, training, ablation or data edit was performed.
Only manuscript transcription and presentation were changed.

## Page count

| Version | Pages |
|---|---:|
| Received working version | 15 |
| Final scientific body + references | 16 |
| With a compact declarations block (estimated) | 17-18 |
| Actual PDF | **16, without declarations** |

The 18-page target is met with two pages of headroom. The actual PDF does not
include the mandatory declarations because author-confirmed content is absent.

## Corrected values applied

| Item | Old | Corrected |
|---|---|---|
| Accuracy-oriented informedness vs base | +0.229 (0.152 to 0.380) | **+0.266** (0.147 to 0.380) |
| Weighted informedness vs base | +0.243 (0.152 to 0.360) | **+0.257** (0.147 to 0.361) |
| Balanced Macro-F1 informedness | "includes zero" | **+0.075** (-0.044 to 0.189), no clear difference |
| Balanced accuracy informedness | "includes zero" | **+0.124** (0.002 to 0.243); independent seed -0.002 to 0.245, borderline |
| Balanced accuracy false alarms removed (Table 6) | 339 | **340** |
| Feedback exact change | -4.48 to 1.63 | **-1.07 (-4.58 to 1.56)** |
| Feedback recall change | 1.30 to 10.22 | **+5.15 (1.23 to 9.85)** |
| Feedback FPR change | -0.09 to 10.23 | **+4.49 (0.08 to 10.33)**; independent seed -0.16 to 10.57, borderline |
| Single-response sensitivity | index 0 only | **indices 0/1/2** for exact, recall and FPR; n=24,835 and n=24,854 |
| Pyright name/binding cells | "all unsupported" | **60 supported + 200 unsupported**; 10 candidates/200 cells undefined `List` |
| Training history | 29 trials, two studies, 21 complete | **54 trials, three databases, four studies; 41 complete, 9 pruned, 1 failed, 3 running** |
| Qwen 3.8 source | Qwen3.8-Max card cited for 27B | Removed; stored evaluation records identify the model, no checkpoint-specific card asserted |
| Unanimity binary convention | 98 all-alert / 84 failing (historical) | **97 all-alert / 83 failing** under alert-of-set; 98/84 noted as historical majority |
| Always-Correct baseline | "at or below" | **11 of 14 below** |

The exact-set +5.71-point gap of the accuracy-oriented checkpoint over
Always-Correct (0.72 to 10.94) and the base's -26.15-point gap (-35.24 to
-16.49) are now stated in RQ2.

## Restored content

- RQ1 self-detection: 218/343 (63.56%), peer mean 68.8%, -5.19 points
  (95% CI -9.34 to -1.07), scoped as an emitted-label association.
- RQ1 illustrative cases: MBPP/427 (109/115 tests fail, all 14 returned
  Correct) and HumanEval/103 (951/951 pass, all 14 labelled Functional).
- RQ2 informedness, its corrected paired differences, false-alarm
  decomposition (445 to 118 Functional-only; 33 to 7 Syntax-only) and the
  hypothetical decision-cost illustration.
- RQ3 Pyright group breakdown, the 460-cell/23-candidate scope, and the
  HumanEval/100 static-clean but functionally failing example.
- Revision exclusions: 542 of 563 tasks; 21 MBPP tasks absent from the
  retrospective cache; five dual-agent runs without usable final code.
- Threats: all four checkpoints have local records; benchmark pretraining
  exposure; Gemma-family scope.

## Compliance checks

- Title, three RQs, six keywords, eight tables, two figures retained.
- Abstract **235 words**, within 150-250; quantitative Results includes
  900/1,243, 575→971, 556→130, 24→95 and the corrected feedback interval.
- Table 1: Runtime timeout is per launched execution process; Syntax is the
  archived composite.
- Table 2: the three rationale teachers are marked as teachers.
- Table 6 caption uses "different outcome definitions".
- Figure 1 caption points to the upper left; both figure captions have no
  terminal punctuation.
- 36 bibliography entries, all cited and present; no undefined citations.
- No `MBPP/249` anywhere.
- No `+0.229`, `+0.243` as informedness differences, no 339 cleared count,
  no "29 trials across two studies", no "all 260 name-binding cells
  unsupported".
- Compilation is not described as executing imports; it checks normalized
  source.

## Build

```
latexmk main.tex      exit 0, 16 pages
overfull              0
undefined refs/cites  0
```

## Remaining author-only metadata

The declarations input remains commented at `main.tex:75`; no fact was
invented. Required before submission:

1. Full author list and order.
2. Department, institution, city, country.
3. Corresponding e-mail.
4. ORCID, if available.
5. Competing interests, or explicit "none".
6. Funding and grant numbers, or verified "not applicable".
7. Authors' contributions.
8. Data availability statement with a real access route and licence.
9. Ethics approval and consent status, or explicit "not applicable".
10. Consent for publication, or explicit "not applicable".
11. Editorial AI-use disclosure, if applicable.
12. Confirmation of the collection deadline and the `iicol` layout.

With those facts, the declarations can be added and should still fit within
18 pages.
