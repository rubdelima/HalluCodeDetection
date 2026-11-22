# SQJ preflight report

**Input:** `/mnt/data/_JSERD_2027__Rubens.pdf`  
**Assessment:** **NOT READY** — not a prediction of acceptance.  
**Counts:** PASS 5 · FAIL 1 · WARN 3 · UNVERIFIED 12

| ID | Status | Check | Evidence | Next action |
|---|---|---|---|---|
| J05 | UNVERIFIED | SQJ-specific sn-jnl LaTeX class | Only a PDF supplied; extracted via PyMuPDF | Provide main.tex to verify source and class. |
| J07length | FAIL | Abstract length 150–250 words | Detected approximately 346 words | Revise the abstract to 150–250 words; verify final compiled text manually. |
| J07citations | UNVERIFIED | No citations in abstract | PDF extraction cannot reliably identify all citations | Visually verify the abstract has no citations. |
| J08 | PASS | 4–6 keywords | Detected 4: Code Generation, Hallucination Detection, Specialized Fine-tuning, Small Language Models | Use 4–6 meaningful indexing terms. |
| SEC_introduction | PASS | Recommended introduction content | Found | Ensure readers can locate this content; exact section titles are editorial recommendations. |
| SEC_methods | PASS | Recommended methods content | Found | Ensure readers can locate this content; exact section titles are editorial recommendations. |
| SEC_results | PASS | Recommended results content | Found | Ensure readers can locate this content; exact section titles are editorial recommendations. |
| SEC_conclusion | PASS | Recommended conclusion content | Found | Ensure readers can locate this content; exact section titles are editorial recommendations. |
| J09 | UNVERIFIED | Heading hierarchy | PDF text cannot consistently reveal deep LaTeX headings | Check the LaTeX commands or rendered hierarchy. |
| J19 | UNVERIFIED | No conclusion citations | PDF extraction cannot reliably establish this rule | Inspect Conclusion and verify absence of citations. |
| J12 | WARN | Data Availability Statement | No obvious statement detected | Add and verify an explicit declaration near end of manuscript; confirm portal metadata too. |
| J13 | WARN | Competing Interests declaration | No obvious statement detected | Add and verify an explicit declaration near end of manuscript; confirm portal metadata too. |
| J14 | UNVERIFIED | LaTeX source, bibliography and figures complete | PDF only | Supply source tree and compiled version. |
| P_RQ | WARN | Project target: four RQs | RQ headings found: 1, 2, 3, 4, 5, 6, 7 | Project constraint, not journal requirement: target four RQs with original generation/size as support. |
| J04 | UNVERIFIED | Correct article type (Original Paper) | Semantic or external evidence required | Confirm the article type chosen in the submission portal; SQJ does not accept systematic mapping/SRL manuscripts. |
| J06 | UNVERIFIED | Title page/author metadata | Semantic or external evidence required | Confirm all authors, affiliations, corresponding-author email and ORCID where available, and author approval. |
| J10style | UNVERIFIED | Author-year references, APA guidance and DOI accuracy | Semantic or external evidence required | Inspect final bibliography output, alphabetic author order, actual cited claims and DOI links; citation keys alone cannot prove correctness. |
| J11 | UNVERIFIED | Tables and figures compliant | Semantic or external evidence required | Check ordered numbering/refs, captions, legibility, grayscale accessibility, figure provenance and any permissions. |
| FIT | UNVERIFIED | Relevance and significance to collection | Semantic or external evidence required | Human review: AI-based validation/testing claim must be precise, with tested methods and evidence. |
| METHOD | UNVERIFIED | Technical quality, controls and uncertainty | Semantic or external evidence required | Human review: inspect aligned cohorts, static baseline FPs, label-only ablation, iteration-only control, confidence/assumptions. |
| ETHICS | UNVERIFIED | Originality, coauthor consent, AI assistance, permissions | Semantic or external evidence required | Human review: verify originality and declarations against current official policy. |

## Limits

Passing automated checks does not establish novelty, correct experimental analysis, true disclosures, data reproducibility, or editorial acceptance. Review the semantic gate checklist with the authors.
