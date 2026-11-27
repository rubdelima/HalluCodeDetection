# A06 — Adversarial validity findings

## Construct validity

1. **`direct` and `hosted` are mislabels for the comparison being made.** `direct` is single-agent
   revision, not one-shot; `hosted` is the direct code path on two API models. The only true one-shot
   generation is Phase 1. The manuscript's table caption "Iterative revision by protocol" therefore
   names a model/backend cohort as a protocol. This is the highest-impact terminology issue.
2. **Agentic is not defined operationally in the manuscript.** It is a developer/analyzer split with
   separate histories; the text does not say what differs from direct beyond the name.
3. **Syntax/Runtime remain composite labels.** Grammar and contract violations; exceptions and
   timeouts. The manuscript discloses the composition, but the `17/17` row still invites a
   grammar-only reading.
4. **"Correct" is test-relative.** The manuscript says this; the risk is a reader treating it as
   semantic correctness.

## Internal validity

5. **Hosted comparison is confounded with model identity and backend.** The three net gains cannot be
   ordered as protocol effects. Guide 13 already warns against this; the manuscript table does not
   clarify.
6. **Initial revision labels are audit-derived.** The paired transitions mix a historical final oracle
   with a current initial oracle (A01-F5/F6).
7. **No iteration-only control.** Disclosed; still limits causal attribution.
8. **Aggregation differs across RQs.** Whole-set vs per-label majority (A04-F1); 19 pairs.
9. **Error-row policy differs.** 18 Phase 4 rows carry predictions; RQ2 excludes 3 indices, RQ1/RQ3
   include them (A04-F2).

## Statistical validity

10. **The McNemar/Holm sentence does not match the reported analysis.** Stored output is Phase 6 vs
    Phase 1 for 2 hosted models; reported revision is initial→final bootstrap (A04-F4).
11. **Stored statistics inputs are stale** for Phase 4/7 (hash mismatch), so the archived p-values
    cannot be cited for the current judgments.
12. **Multiplicity**: detector-level contrasts are exploratory and unadjusted (disclosed in the
    audit, not always in the paper).

## External validity

13. Function-level Python only; no repositories, CI, or real developer workflows. Disclosed.

## Reproducibility

14. Cache drift (21 tasks), missing SSD checkpoints, no per-request temperature, no HTTP alias log,
    no prompt/version hash per row. The experiment is partially reproducible from archived rows, not
    fully re-runnable.

## Overall

The numerical core is internally consistent; the **identity and provenance** of the revision
comparison are the weak points. A reader who takes "direct", "hosted", and "cycles" at face value
would form a different picture from the records.
