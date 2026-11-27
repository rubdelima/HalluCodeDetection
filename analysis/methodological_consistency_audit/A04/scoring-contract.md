# A04 — Scoring, aggregation and pairing contract

## Parser and empty prediction

`src/evaluations/run.py` parses the model JSON into a set of labels. A response that cannot be parsed
becomes an empty prediction and **stays in the denominator** (methodology §3.2 says this). Archived
Phase 4 rows have 0 empty predictions; 18 rows carry an error flag but a non-empty prediction
(`syntax`), so "error" and "empty prediction" are different states.

## Metrics

- Exact-set accuracy: predicted set equals reference set.
- Per-label TP/FP/TN/FN; precision, recall, F1, FPR; macro averages over four labels.
- Alert: any of syntax/runtime/functional.
- Correct is a positive label, not an omitted negative.

## Replicas and aggregation

| Quantity | RQ1/RQ2 | RQ3 feedback |
|---|---|---|
| Candidate label set | per-label majority (label if ≥2/3 replicas contain it) | whole-set majority (most common exact set; `None` if all three sets differ) |
| Alert | binary majority (≥2/3) | alert of the reduced set |
| Ties | label-level ties impossible with 3 votes | 19 whole-set 3-way-distinct ties, excluded |

This is a **real cross-RQ inconsistency**. The 19 ties are all 3-way-distinct sets; per-label majority
would classify all of them (RQ1 A05 comment: all 19 have a binary majority). Effect on RQ3: 19 of
24,860 pairs (0.08%) are excluded that the RQ1/RQ2 rule would retain; exact transitions would change
by at most 19 rows; alert transitions by at most 19. No direction change is expected, but the
manuscript's "19 majority ties" is a whole-set concept that is not defined for RQ1/RQ2.

## RQ2 valid rows

3,729 judgment slots per detector minus 3 CUDA-OOM indices = 3,726. The three indices are invalid for
the five compared conditions. Devstral's three token-repeat errors are outside that family and remain
in RQ1/RQ3. Different exclusion rules across RQs are a reporting inconsistency, not a numerical
error.

## Initial revision labels

The 472/255, 533/145 and 67/4 transitions are computed from:
- final labels stored in Phase 6 rows;
- initial labels produced by re-executing `rounds[0].code` with the current harness (RQ3 E07).

No Phase 6 row stores initial labels. The manuscript does not disclose this derivation. The paired
unit (same run, same code chain) is valid; the oracle version differs from the historical final
labels (see A01-F6).

## Statistical provenance

See `statistical-provenance.csv`. The manuscript's revision CIs come from the RQ3 bootstrap over 542
tasks. The stored McNemar/Holm table is a different comparison (Phase 6 vs Phase 1, 2 hosted models);
the methods sentence does not match the reported analysis. Stored statistics inputs for Phase 4/7 are
stale (hash mismatch).
