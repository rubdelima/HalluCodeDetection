# 04 — Author decisions and declarations

**Status:** `BLOCKED_AUTHOR_INPUT`. The manuscript is not submission-ready until
the items below are supplied and the PDF includes the mandatory declarations.

## Confirmed author decisions

| ID | Decision | Applied |
|---|---|---|
| AD-1 | Extraction/normalization is a deliberate compatibility protocol, not a logic repair. | Yes: Methods says the detector sees the raw response and the oracle evaluates the recovered candidate. |
| AD-2 | Comparison stages used 0.0; candidate acquisition is separate. | Yes: Setup states 1.0 acquisition and 0.0 teacher/detector/feedback/revision. |
| AD-3 | Only MiMo V2.6 Flash may appear. | Yes: roster, RQ1, bibliography; V2.5 entry removed. |
| AD-4 | Scientific outcomes are frozen. | Yes: no estimate, cohort or label was recomputed. |
| Scope | Exclude the combined Hosted revision cohort. | Yes: row and prose removed; Direct/Agentic retained. |
| Metadata | MiMo V2.6 Flash total parameters are 309B. | Yes: Table 2 and caption. |

## Blocked author information

| Item | Current state | Required from author |
|---|---|---|
| Full author list and order | Only Rubens Nascimento de Lima is listed | Confirm all authors and order |
| Affiliations | `Department`, `Institution`, `City`, `Country` placeholders | Full department, institution, city, country |
| Corresponding e-mail | `corresponding.author@example.com` | Working corresponding address |
| ORCID | Absent | Supply if available |
| Competing interests | Absent | Financial and non-financial interests, or explicit "none" |
| Funding | Absent | Sources and grant numbers, or verified "not applicable" |
| Authors' contributions | Absent | Role statement for each author |
| Data availability | Absent | Which corpus, predictions, prompts, adapters and scripts can be shared, under which licence/conditions, with verified links |
| Ethics/consent | Absent | Human-participant or consent status, or explicit "not applicable" |
| AI-use declaration | Methods documents research use; editorial assistance not declared | State whether generative AI assisted drafting/copy editing as required by the journal |
| Collection deadline | `main.tex` says 15 January 2027 | Confirm against the current collection page before submission |
| Layout | `iicol` two-column, 18 pages | Confirm this is the intended submission layout |

## Declarations file

`sections/10_statements_declarations.tex` contains only a scaffold and its
`\input` is commented out in `main.tex:75`. It was **not** enabled because
enabling it with invented content would violate the evidence rules. Once the
items above are confirmed:

1. fill the declarations file with the confirmed statements;
2. uncomment `\input{sections/10_statements_declarations}`;
3. rebuild and confirm the final PDF includes the declarations;
4. recheck the page count, which may exceed 18 once declarations are present.

## What was not done

No affiliation, e-mail, ORCID, funder, licence, repository URL, conflict
statement or contribution was invented. No claim of submission readiness is
made.
