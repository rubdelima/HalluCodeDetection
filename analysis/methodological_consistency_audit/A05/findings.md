# A05 — Findings

## Verified

- 24,860 attempted = 24,835 valid + 19 ties + 6 missing responses.
- 1,631 corrected / 1,896 regressed; mean exact −1.07 pp; alert recall +5.15 pp.
- Conditional cells reconcile exactly (sum 24,835 cells, 1,631/1,896).
- 26/343 failing candidates covered by tools alone; union adds ~1 recall point and ~6 false alarms.

## Divergences and limitations

1. **Compile row provenance (P2).** The 17/17 row is a frozen pre-fix signal; the current normalizer
   compiles one contract candidate. The manuscript says "recorded raw-input compile signal"; the
   recorded input was a pre-fix normalized candidate. No label change.
2. **Two MiMo cells (P3).** Extraction-version drift; 2/24,835; no retained claim depends on them.
3. **Bundled feedback (P1, known).** The prompt adds diagnostics plus a reliability statement; the
   effect cannot be attributed to a specific sentence. Already a disclosed limitation.
4. **Class-level Pyright match (P2, ambiguity).** "Correct diagnostic" means a mapped runtime rule
   fired, not that Pyright identified the observed exception (e.g., S3: float/int warning vs
   IndexError).

## Not re-tested

No model call, no compiler/Pyright rerun, no new test. All values are from archived rows and the
frozen audit tables.
