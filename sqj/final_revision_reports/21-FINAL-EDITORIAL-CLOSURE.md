# 21 — Final editorial closure

**Status:** `BLOCKED_AUTHOR_METADATA`.
**Guide:** `sqj/guia/22-final-editorial-closure-and-page-reduction-guide.md`.
**Final PDF:** `sqj/main.pdf`, **18 pages**, references included, declarations
**not** included.
**Experimental phase:** closed. No inference, training, benchmark execution,
statistical test, metric computation or data edit was performed.

## Page count

| Version | Pages | Layout |
|---|---:|---|
| Guide 20 final | 18 | `iicol`, two columns |
| Guide 22 final | 18 | same `iicol` geometry |

The page count stayed at 18 because the protocol/provenance additions were
offset by removing the hyperparameter table (values inlined), one RQ1 case, one
RQ3 case, one Related Work sentence, two redundant sentences, and compressing
the Conclusion from six to three paragraphs and Future Work from three to one. The final PDF
does **not** include the mandatory Statements and Declarations; adding them
would require a nineteenth page or further cuts. This is the unresolved page
gate.

## Terminology mapping applied

| Old label | Publication label | Where |
|---|---|---|
| Phase 1 | One-shot generation | Setup §4.2 |
| Direct | Single-agent revision | Setup, RQ3, Table 8, Introduction |
| Agentic | Dual-agent revision | Setup, RQ3, Table 8, Introduction |
| Hosted | Hosted detection comparators; not a revision protocol | Setup Table 2 and text |
| cycles | Static-analysis rounds | Setup, RQ3, Threats |

The revision section now states five rounds and four applied revision steps,
including the stopping-rule asymmetry at round five. It no longer calls the
hosted cohort a protocol.

## Issue-to-action ledger

| Issue | Action | Evidence |
|---|---|---|
| Direct was not defined and could be read as one-shot | Defined as single-agent revision; one-shot generation defined separately | Guide 22 §3; A01 protocol matrix |
| Agentic label ambiguous | Defined as dual-agent revision with Developer and Analyzer roles and separate histories | Guide 22 §3; A01 |
| Hosted treated as a protocol | Removed from revision comparison; hosted models are detection comparators only | Guide 22 §§3-4; C model identity |
| Cycles implied edits or model calls | Renamed static-analysis rounds; round counts are checks | Guide 22 §3; A01 |
| Initial revision labels presented as recorded | Disclosed retrospective evaluation of stored first-round candidates; final outcomes archived | Guide 22 §4; A01 |
| 542 tasks and exclusions unexplained | Stated 21 missing MBPP tasks and five dual-agent runs without usable final code | Guide 22 §4 |
| Aggregation rules differed silently | Stated whole-set majority for no-feedback versus one response for feedback | Guide 22 §5.2 |
| Archived compilation called raw-input | Relabeled archived Phase 5 signal on the historical extraction; table row and caption qualified | Guide 22 §5.3 |
| Syntax treated as a universal current rule | Qualified as the archived outcome definition, with extraction-version limitation | Guide 22 §5.1 |
| Hyperparameter table consumed space | Values inlined in one sentence; table removed | Guide 22 §7 page strategy |
| MBPP/249 | Not introduced anywhere | Author decision |

## Known limitations retained

- Finite EvalPlus oracle; passing tests is not a proof for all inputs.
- Detector reads raw stored response; oracle evaluates the recovered candidate.
- Archived Syntax includes grammar and certain delivery/extraction failures.
- Initial and final revision evaluations used different extraction versions;
  sensitivity is unquantified.
- No matched iteration-only control; revision gains belong to the full protocol.
- Four specialized checkpoints are not independent replications; no label-only
  ablation.
- Function-level Python only; benchmark exposure during pretraining cannot be
  ruled out.

## Author metadata and declarations

Still missing: full author list/order, affiliation, corresponding e-mail, ORCID,
competing interests, funding, contributions, data availability, ethics/consent,
editorial AI-use disclosure. The declarations input remains commented out.
No fact was invented. See `04-AUTHOR-DECISIONS-AND-DECLARATIONS.md`.

Because the declarations are mandatory, the manuscript is **not**
submission-ready. Once supplied, the declarations will need either one added
page or a further evidence-preserving cut.
