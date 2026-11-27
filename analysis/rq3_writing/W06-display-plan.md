# W06 display plan (completed by the lead after the display subagent stopped early)

**Date:** 2026-11-24. **Scope:** RQ3 displays only, from the validated CSVs.

| ID | Display | Source | Unit | Claim it supports |
|---|---|---|---|---|
| `tab:rq3-tools` | Table 11, two panels: candidate-level tool counts; mean per-detector offline rules | `V03-tool-scopes.csv`, `V03-combination-aggregates.csv` | Panel A candidate; Panel B mean over 20 detector conditions | tools have different coverage; fixed union adds about one recall point and more false alerts |
| `fig:rq3-feedback` | Figure 4, two panels: exact-set transitions and binary-alert transitions | `V01-denominators.csv` | detector-candidate pair, 24,835 valid | feedback corrects 1,631 and regresses 1,896 while alert recall rises and false alarms increase |
| `tab:rq3-revision` | Table 12, protocol cohorts and initial-to-final transitions | `V05-revision-cohorts.csv`, `V05-transition-checks.csv` | model-task run, 5,962/5,957/1,084 | revision is net positive within each cohort but not uniform across models |

**Supplementary, not installed:** the per-detector exact-change figure
(`displays/figures/fig-rq3-per-detector-exact.pdf`) shows the -25.3 to +6.4 pp
spread; it is available if a reviewer asks for the full heterogeneity.

**Formatting:** vector PDF; the installed feedback figure uses embedded fonts
and grayscale-safe filled/hatched bars. Table captions state population, n and
unit. No new statistics were computed; the figures and tables are formatting-only
transformations of the validated CSVs.
