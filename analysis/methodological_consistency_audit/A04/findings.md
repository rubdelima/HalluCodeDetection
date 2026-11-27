# A04 — Findings

| ID | Severity | Status | Issue |
|---|---|---|---|
| A04-F1 | P2 | CONFIRMED_DIVERGENCE | RQ1/RQ2 reduce replicas per label; RQ3 reduces whole sets. The 19 RQ3 ties are a whole-set artifact. 0.08% of pairs; no expected direction change, but the rules are not interchangeable and the paper does not define both. |
| A04-F2 | P2 | CONFIRMED_DIVERGENCE | 18 Phase 4 rows carry `syntax` predictions despite recorded errors (OOM/token repeat). RQ2 excludes 3 indices; RQ1/RQ3 include the rows. Policy differs across RQs. |
| A04-F3 | P1 | CONFIRMED_DIVERGENCE | Revision initial labels are audit-derived post hoc; final labels are historical. The transition table is valid as a derived comparison but is presented without provenance. |
| A04-F4 | P1 | CONFLICTING_OUTPUT | The McNemar/Holm sentence describes a test whose stored output is a different cohort; the reported revision analysis uses bootstrap. Stored statistics inputs for Phase 4/7 are stale. |
| A04-F5 | P3 | KNOWN_LIMITATION | S3 is class-level only (float/int warning vs IndexError); removed from the five core cases. |
| A04-F6 | P3 | SUPPORTED_NO_DIVERGENCE | 3,726 valid = 3,729 − 3 OOM indices; 900/1,243 and 0.210 macro-F1 reconcile. |

## Verified anchors

- 900/1,243 exact = 0.724055; macro-F1 0.209986.
- 24,860 attempted; 24,835 valid; 1,631 corrected / 1,896 regressed.
- 5,962 / 5,957 / 1,084 evaluable; 472/255, 533/145, 67/4.
- 19 ties, all three-distinct; no missing replica groups (24,860 groups × 3).

## Consequence

The numerical results are arithmetically reproducible from the stored tables. The unresolved items
are provenance/definition: which reduction is canonical, how initial labels were obtained, and which
statistical output supports the methods sentence.
