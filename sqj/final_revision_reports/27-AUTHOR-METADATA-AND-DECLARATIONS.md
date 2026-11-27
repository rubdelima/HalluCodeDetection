# 27 — Author metadata, declarations, and submission closure

**Status:** `READY_FOR_AUTHOR_SIGNOFF` (scientific and editorial work complete;
coauthor review and the repository license decision remain).
**Final PDF:** `sqj/main.pdf`, **17 pages including declarations and references**.
**Source package:** `sqj/submission_source.zip`.

## Author metadata inserted

Order: Rubens Nascimento de Lima; Willams Costa; Cristiano Araújo; Verônica
Teichrieb.

Affiliation for all authors: Voxar Labs, Centro de Informática (CIn), Federal
University of Pernambuco, Recife, Brazil.

Corresponding author: Rubens Nascimento de Lima, rnl2@cin.ufpe.br.
ORCID: 0009-0001-9864-9582. Coauthor ORCIDs are intentionally omitted until
supplied.

## Declarations inserted

- Funding: no external funding.
- Competing interests: none.
- Author contributions: Rubens Nascimento de Lima performed conceptualization,
  methodology, software, validation, formal analysis, investigation, data
  curation, original draft, and visualization; Willams Costa, Cristiano Araújo
  and Verônica Teichrieb provided supervision and review/editing.
- Data availability: replication repository URL.
- Code availability: same repository.
- Ethics approval and consent to participate: not applicable; no human
  participants.
- Consent for publication: not applicable; no individual person's data.
- Use of generative AI: assistance with manuscript writing, code generation,
  and preparation of tables and figures; authors reviewed the output.

## Remaining questions

1. Repository license: MIT, Apache-2.0, CC BY 4.0, other, or no license?
   The Data/Code Availability statement currently gives the URL but no reuse
   terms.
2. Confirm the author order above. The manuscript uses Rubens first because the
   author described himself as first author; the three coauthors follow in the
   supplied order.
3. Confirm Rubens is the sole corresponding author and that the Voxar Labs
   affiliation string is correct for all four authors.
4. Coauthor ORCIDs can be added later; no placeholder is in the PDF.
5. DOI: not required at submission. Add a repository DOI later, after a tagged
   release/Zenodo archive, in the accepted version or proofs.
6. Author approval and no-concurrent-submission confirmation remain author
   actions after the coauthors review. No such claim is made in the PDF.

## Build

```
latexmk main.tex      exit 0, 17 pages including declarations
overfull              0
undefined refs/cites  0
references            36 cited / 36 entries
tables / figures      8 / 2
abstract              225 words, no confidence intervals
```
