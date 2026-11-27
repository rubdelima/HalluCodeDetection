# RQ1 OPEN POINTS

**Owner:** W07. **Date:** 2026-11-24.
Only items that RQ1 could not resolve inside `sqj/sections/04_results_rq1.tex`
without editing a section owned by another agent. None of these was silently
"fixed" in the RQ1 text.

## 1. Generation temperature in Experimental Setup (blocking for provenance)

`sqj/sections/03_experimental_setup.tex` states that all inference conditions
used a temperature of 0.0. The detection corpus was generated at 1.0, and the
records for RQ1 are detector judgments made over that corpus.

- Effect on RQ1: the section deliberately makes no temperature claim, and no
  RQ1 number depends on it. The cohort paragraph describes the candidates, not
  the decoding settings.
- Effect on the manuscript: the Setup sentence is inconsistent with the
  provenance of every candidate in the cohort. This must be decided by the
  coordinator (state 1.0 for generation and 0.0 for detection, or regenerate).
- Not edited here: Experimental Setup is out of scope for W07.

## 2. MiMo version label (visible inconsistency between sections)

The Setup table lists **MiMo V2.5**; the detection records, the detector
manifest and the RQ1 table use **MiMo V2.6 Flash** (`mimo-v2.6-flash`). The
source contract requires the record identifier, so `tab:rq1-reliability` says
V2.6.

- Effect: a reader comparing Setup and Results sees two different model names
  for the same comparator row.
- Needed: one global decision. If the records are authoritative, Setup must be
  renamed to V2.6 (and the citation rechecked); if not, RQ1 must be renamed and
  the contract updated.
- Not edited here: Experimental Setup and `refs.bib` are out of scope.

## 3. Operational label definitions still undecided

Two upstream decisions remain open and both would move RQ1 denominators:

- **Syntax versus format failure**: 18 of 6,193 corpus rows (3 of the 1,243
  test rows) are output-format failures previously labelled Syntax. RQ1 reports
  the frozen 17-candidate Syntax class and says that the class pools grammar
  errors with output-contract mismatches, but the split is unresolved.
- **Timeout folded into Runtime**: 17 of the 79 Runtime positives are timeouts.
  RQ1 reports the exception-only recomputation (denominator 62) as a changed
  estimand.

If either definition changes, these RQ1 quantities must be recomputed: the
900/343 split, the 32 of 79 Runtime all-miss count, the 43 of 272 Functional
all-detect count, the 756-cell cut (147/435/152/22) and the pooled alert cells.

## 4. MBPP `SET_EQ` oracle fidelity

The task-level oracle used by the MBPP+ suite is still unresolved. RQ1 inherits
it: every Functional label, including 247 Functional-only candidates and the
C07 mismatch case, depends on that comparison. The section makes no claim that
would survive a change in the oracle, but the 272 Functional supports and the
Functional recall column of `tab:rq1-reliability` would all move.

## 5. Raw versus normalized detector input

684 of the 1,243 candidates were stored with a code fence and the detectors saw
the normalized extraction. This belongs in Threats to Validity, not in the RQ1
findings; RQ1 claims nothing about formatting sensitivity. It needs an explicit
sentence in `sqj/sections/08_threats_to_validity.tex`, which is out of scope
here.

## 6. Coordination hazard: superseded draft numbers

W02 and W03 contain three counts that the canonical recomputation does not
reproduce and that must not be reintroduced:

| Draft value | Canonical value used in the section |
|---|---|
| 602 of 756 raised some error | 147 Runtime + 435 Functional + 152 only Correct + 22 other = 756 |
| 455 of 756 named another error | 435 Functional (Runtime-only cut) |
| "12 of 16" as an SLM count | 11 of 14 SLMs; 12 of 16 general conditions (hosted included) |

The canonical values are asserted at build time by
`analysis/rq1_writing/plots/make_rq1_figures.py`, which aborts on drift.
