# FINAL REDUNDANCY AUDIT

**Scope:** whole manuscript, after integration. The guide and the writing skills were reread before this audit.

## Repetition removed

| Pattern | Where it occurred | Action |
|---|---|---|
| Row-by-row Table 5/6 narration | RQ1, RQ2 | Replaced by one decisive contrast per finding; the table carries the matrix. |
| Full transition ledger in prose | RQ2 | Kept 469/73, 433/33/3 and 5/76; the rest stays in Table 7. |
| Full RQ1-RQ3 numeric recap | Conclusion | Removed; only word-form anchors remain. |
| Repeated "no iteration-only control" disclaimer | RQ3 paragraphs | Stated once in the revision subsection and once in Threats. |
| Repeated "not a label-only ablation" caveat | Related Work, RQ2, Threats | Stated once in RQ2 and once in Threats. |
| Repeated dataset sizes and cohort definitions | Introduction, Methods, Setup, each RQ | One authoritative definition in Methods/Setup; Results use only the local denominator. |
| Grand synthesis at the end of Related Work | Related Work | Removed; one short closing points to RQ1. |
| Table narration in Methods/Setup | Setup | Removed; tables 1-4 are referenced, not recited. |
| Six RQ1 cases and four RQ2 cases in table plus prose | RQ1, RQ2 | Tables removed; three cases each remain in prose. |
| RQ2 precision-recall figure | RQ2 | Removed; Table 6 carries the operating points. |

## Intentional repetition that remains

| Statement | Locations | Why it stays |
|---|---|---|
| The always-Correct floor makes exact agreement weak | Introduction preview, RQ1 §5.1.1, Conclusion | Different purposes: preview, proof, synthesis. |
| Specialization trades false alarms for missed failures | Introduction preview, RQ2, Conclusion | The central RQ2 result; one sentence in each place. |
| Feedback corrects and regresses; revision is net positive without causal attribution | Introduction preview, RQ3, Conclusion | The central RQ3 result; the Conclusion adds the joint implication. |
| Finite EvalPlus oracle and function-level scope | Methods, Threats, Conclusion | Definition, validity boundary, and scope of the answer. |
| Four retained checkpoints are not replications | RQ2 and Conclusion | Necessary to prevent a causal reading. |

## Remaining avoidable repetition

These are minor and were not cut because the page target was already met and further edits risked the argument:

- "The two hosted comparators" appears three times in RQ1. It is a stable referent, not a repeated finding.
- "Four retained checkpoints" appears in RQ2 and the Conclusion. The Conclusion uses it to bound the claim; acceptable.
- "One recall point" appears in the RQ3 body and its bounded answer. The closing answer restates the direction, not the table.

No paragraph repeats the same sentence as another section.

## AI-slop and style

- No em dash or en dash in manuscript prose; no `\texttt`; no repository paths.
- No generic "this highlights the importance" closing, no benefit stacking, no "comprehensive" or "novel" claims.
- ProseQA diagnostics: Introduction 11/100 B, RQ1 0/100 A, RQ2 0/100 A, RQ3 3/100 A, Conclusion 11/100 and Threats 18/100 (the remaining flags are citation-parser artifacts or the verbatim RQ text).
- The abstract remains 196 words, no digits, five labels, six keywords.

## Mechanical consistency

- 37 bibliography keys, all cited and all present; no missing or uncited entries.
- 0 undefined references or citations.
- 0 overfull boxes; 85 underfull boxes from two-column line breaking, not content overflow.
- All retained floats have a `\ref` in the prose; captions end with a period.
- Table numbering is contiguous after the removals: Tables 1-9; Figures 1-2.
- The 18-page PDF includes references but not the Statements and Declarations, which are still commented out.

## Verdict

The manuscript now argues rather than recites: the Introduction previews, each RQ proves its own claim, and the Conclusion synthesizes. The cuts removed repeated numbers, caveats and table narration, not findings. The remaining repetition is purposeful and bounded.
