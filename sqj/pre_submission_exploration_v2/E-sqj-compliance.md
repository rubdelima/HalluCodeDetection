# Track E — SQJ guidelines, metadata, declarations and layout

Official sources consulted on **2026-11-25** (retrieved through a read-only text proxy because the
journal site blocks non-JavaScript clients; URLs are the official journal pages):

- Instructions for Authors: <https://link.springer.com/journal/11219/submission-guidelines>
- Special collection: <https://link.springer.com/collections/fhbcieibih>

## E.1 Compliance matrix

| Policy item | Official source and exact rule | Status | Manuscript status | Evidence | Human question |
|---|---|---|---|---|---|
| Abstract length | "Please provide an abstract of 150 to 250 words. The abstract should not contain any undefined abbreviations or unspecified references." | REQUIRED | 199 words; no references | `main.tex:50` | none |
| Keywords | "Please provide 4 to 6 keywords which can be used for indexing purposes." | REQUIRED | 6 keywords | `main.tex:52` | none |
| Headings | "Please use the decimal system of headings with no more than three levels." | REQUIRED | decimal, ≤3 levels | `sections/*.tex` | none |
| Statements and Declarations | "The following statements should be included under the heading \u201cStatements and Declarations\u201d... submissions that do not include relevant declarations will be returned as incomplete." | REQUIRED | **absent**; input commented out | `main.tex:72-75`; `sections/10_statements_declarations.tex` (TODO scaffold) | author must supply content |
| Competing interests | Disclosure of financial or non-financial interests | REQUIRED | missing | same | author input |
| Funding | Funder and grant number, or verified absence | REQUIRED | missing | same | author input |
| Authors' contributions | Contribution statement | REQUIRED | missing | same | author input |
| Data availability | "All original research must include a data availability statement." | REQUIRED | missing | same | author input (deposit/reuse conditions) |
| Ethics / consent | Applicable if human participants; otherwise explicit "Not applicable" | CONDITIONAL | scaffold only | same | author input |
| Editable source files | "Please ensure you provide all relevant editable source files at every submission and revision." | REQUIRED | `.tex`, `.bib`, class, figures present | `sqj/` tree | none |
| Title page: corresponding e-mail | Active e-mail required | REQUIRED | placeholder `corresponding.author@example.com` | `main.tex:41` | author input |
| Affiliation | Department/institution/city/country | REQUIRED | placeholders | `main.tex:42` | author input |
| ORCID | "If available, the 16-digit ORCID" | CONDITIONAL | absent | `main.tex:41` | author input |
| Single-blind review | "This journal follows a single-blind reviewing procedure." | POLICY | consistent | n/a | none |
| Generative AI in research | "Use of an LLM should be properly documented in the Methods section"; AI-assisted copy editing need not be declared | REQUIRED (methods) | documented in `02_methodology.tex` "Use of Language Models in the Study" | `02_methodology.tex:170-176` | confirm whether editorial AI assistance was used |
| Class/template | Springer Nature LaTeX template recommended; `sn-jnl` is the official class | RECOMMENDED | `sn-jnl` with `iicol,sn-apa` | `main.tex:19` | none |
| Two-column layout | No rule found requiring or forbidding `iicol` | NOT_SPECIFIED | `iicol` active | `main.tex:19` | author/layout decision |
| Page limit | No journal page limit found in the guidelines | NOT_SPECIFIED | 18 pages incl. references | `main.pdf` (pdfinfo: 18) | author goal (15–18) is not a journal rule |
| Submission deadline | Collection page does not state a deadline in the retrieved text | NOT_SPECIFIED | comment says 15 Jan 2027 | `main.tex:5` | author must confirm with editors |

## E.2 Read-only source audit

- `main.pdf`: 18 pages, A4, built 2026-11-24 23:47; `pdfinfo` reports 595.276 × 841.89 pts.
- `main.tex`: placeholders at lines 41–42; declarations commented at line 75; class options
  `pdflatex,iicol,sn-apa`.
- Declarations scaffold: `sections/10_statements_declarations.tex` contains only headings and TODO
  comments; no unverified claim was activated.
- Figures: `sqj/figures/rq3-feedback-transitions.pdf` carries a font-descriptor warning (B7);
  renders correctly; packaging note, not a scientific issue.
- Build metadata: `review_reports/MASTER_REVIEW.md` records 0 undefined references and 0 overfull
  boxes; not a compliance guarantee.

## E.3 Administrative readiness

| Item | Status |
|---|---|
| Author names, affiliations, corresponding e-mail, ORCID | MISSING (author) |
| Competing interests | MISSING (author) |
| Funding | MISSING (author) |
| Author contributions | MISSING (author) |
| Data availability statement | MISSING (author) |
| Ethics/consent statement | MISSING (author; likely "Not applicable") |
| AI-use disclosure (research) | PRESENT in Methods |
| AI-use disclosure (editorial) | AUTHOR QUESTION |
| Editable source package | PRESENT |
| Layout (single vs two column) | AUTHOR DECISION; journal silent |

## E.4 Layout note

The 25→18 page comparison is layout-sensitive: the older PDF used a different column layout; the
current 18 pages use `iicol`. The journal instructions do not specify a page maximum or a required
column mode in the retrieved text, so the 15–18 page target is author-defined. Adding the mandatory
declarations may add a page; that is an author/layout decision, not a scientific claim.

Author-owned questions are consolidated in `03-unresolved-author-questions.md`.
