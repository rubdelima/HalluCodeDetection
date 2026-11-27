# SQJ build and submission check

## Build

| Check | Result |
|---|---|
| Command | `latexmk -pdf -interaction=nonstopmode main.tex` |
| Exit | 0 |
| PDF | `sqj/main.pdf`, 15 pages, A4 |
| LaTeX errors | 0 |
| Overfull boxes | 0 |
| Undefined references/citations | 0 |
| Missing bib entries | 0 |
| Tables / figures | 8 / 2 |
| Abstract | 205 words, no citations |
| Keywords | 6 |

## Page target

The author target is at most 18 pages including references and declarations. The current PDF is 15
pages **without** the Statements and Declarations section. Adding a conventional declarations block
is expected to stay within 18 pages, but compliance with the "including declarations" condition
cannot be certified until the author supplies the content and the manuscript is rebuilt.

## Metadata and declarations

| Item | Status |
|---|---|
| Title | unchanged |
| Three RQs | verbatim |
| Template | `sn-jnl`, `iicol,sn-apa` |
| Author list/order | placeholder (only one name) |
| Affiliation, city, country | placeholder |
| Corresponding e-mail | placeholder |
| ORCID | absent |
| Competing interests | absent |
| Funding | absent |
| Authors' contributions | absent |
| Data availability | absent |
| Ethics/consent | absent |
| Editorial AI disclosure | author question |
| Statements section in PDF | absent (input commented) |

## Journal rules (consulted 2026-11-25)

Abstract 150–250 words (205, pass); 4–6 keywords (6, pass); decimal headings, ≤3 levels (pass);
editable source required (present); single-blind review; declarations required (missing); data
availability required (missing). No journal page limit was found; 18 pages is the author target.

## Reference metadata flags

- `qwenteam2026qwen38` names Qwen3.8-Max, while the evaluated model is Qwen 3.8 27B. The manuscript
  says "Qwen 3.8 27B"; the citation is a family-level source. A checkpoint-specific source was not
  verified.
- `xiaomimimo2026mimov26flash` is V2.6 Flash; its URL is the `-RL` card. The evaluated endpoint is
  `mimo-v2.6-flash`; no claim swaps the variant.
- `kowalczuk2027codetrans` is assigned to the 2027 volume with online publication in November 2026;
  the entry is internally consistent but was not externally verified.

## Submission status

**`BLOCKED_AUTHOR_METADATA`.** The scientific and layout revision is complete and builds cleanly.
Submission cannot proceed until the author supplies the metadata and declarations and the
declarations section is enabled. The page target is met without declarations; re-check after adding
them.
