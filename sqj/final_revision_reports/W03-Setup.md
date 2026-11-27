# W03 — Experimental Setup

**File:** `sections/03_experimental_setup.tex`.
**Word count:** 724 body words (from 703; +21 for the stage distinction,
definition and roster changes).

## Changes

1. **Temperature:** the header comment and the body no longer say "all
   inference used 0.0". Candidate acquisition is 1.0; teacher rationales,
   detector judgments, feedback and revision are 0.0. Evidence:
   `B-temperature-provenance.md` §B2.
2. **MiMo identity:** roster and citation now use MiMo V2.6 Flash, 309B total,
   detection comparator. The obsolete V2.5 entry was removed from `refs.bib`
   and a verified V2.6 Flash model card was added. Evidence:
   `C-model-identity.md` §§C.1-C.3.
3. **Hosted roles:** the two hosted models are labeled detection comparators,
   not generation-and-detection roles, because the hosted revision and Phase-1
   baselines are outside the retained published scope. Evidence:
   `C-model-identity.md` §§C.1, C.5.
4. **SLM definition:** added one operational sentence: the 14 locally
   evaluated general detectors up to 35B; hosted comparators are separate.
   Evidence: `C-model-identity.md` §C.6.
5. **Caption:** sizes are described as total parameter counts; E2B/E4B remain
   checkpoint designations.

The 11-local-generator, 14-general-detector, four-specialized-checkpoint and
two-hosted-detector distinctions are preserved. No corpus or split count
changed.

## Self-review

- No global 0.0 claim remains.
- No V2.5 name or 310B figure remains.
- Hosted roles match the retained results.
- No new section or table; the definition is one sentence.

I read the current writing skills and Guides 18/20, made only evidence-grounded
edits within my assigned file, then reread both guides and my final section to
check for renewed table narration, numerical redundancy, unsupported causality,
generic AI phrasing and excessive qualifications.
