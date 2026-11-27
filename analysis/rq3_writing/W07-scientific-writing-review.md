# W07 scientific and argumentative review

**Date:** 2026-11-24. **Reviewer:** lead. **Status:** PASS with editorial notes.

## Evidence checks

| Check | Result |
|---|---|
| Three settings and units kept separate | PASS: candidate/tool; detector-candidate pair; model-task run |
| Paired denominator | PASS: 24,835 valid, not 24,860; 19 ties and 6 missing responses explained |
| Exact transitions | PASS: 1,631 corrected, 1,896 regressed, net -265, mean -1.07 pp |
| Alert transitions | PASS: 565 new/212 lost on failing; 1,639 introduced/831 removed on accepted |
| Heterogeneity | PASS: 12 improve/8 worsen; -25.3 to +6.4 pp; qwen examples match V01 |
| Conditional cells | PASS: 170/333/1; 49/140/8; 2/0/1; 320/1/136; 1,435/9/83; class-level match stated |
| Tool coverage | PASS: compile 17/17 with 0 FP and composite Syntax; Pyright 7/79, 7/62 exceptions, 0/17 timeouts, 20 FP |
| Offline complementarity | PASS: OR +1.0 recall point and +6.3 false alerts; AND coverage loss; means over detectors |
| Revision | PASS: 5,962/5,957/1,084, 542 tasks, +3.64/+6.51/+5.81 pp, 21 absent MBPP tasks |
| No iteration-only control | PASS: stated in the revision subsection and answer |
| Cases | PASS: S1 compiler message (not class), S4 oracle namespace, S2 retained Runtime, R1 repair, R3 static-clean functional |
| S3 excluded | PASS: not used |
| No causal or internal-mechanism claim | PASS |
| No new analysis | PASS |

## MUST_FIX resolved during integration

1. Duplicated word in the S2 sentence.
2. Floats were not referenced in prose; `tab:rq3-tools`, `fig:rq3-feedback` and
   `tab:rq3-revision` are now cited.
3. Revision table overlapped at column width; rebuilt as a compact protocol
   table.
4. Case model names added for traceability (DeepSeek, Gemma 4 31B, Devstral).

## Editorial notes

- The main text uses three cases plus two revision cases; no separate case
  table, because the prose already carries the contrast and the section is at
  the upper end of a compact SQJ RQ3.
- The per-detector figure is available as a supplementary asset.
- The installed feedback figure reports a font-descriptor warning in
  `pdffonts` but renders correctly; regenerate with a single font family if the
  production check rejects it.
- The Syntax subtype counts are reported as 15 grammar, 1 no-usable-code and 1
  contract-recoverable, without a rate, as required.

## Verdict

The integrated section answers RQ3, preserves the negative complementarity
result, keeps corrections and regressions separate, and bounds the claims to the
evaluated corpus. No `NEEDS_EXPLORER` item remains.
