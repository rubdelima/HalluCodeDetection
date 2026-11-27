# 00 — Executive report

**Audit:** independent methodological consistency and experimental provenance.
**Manuscript:** `sqj/` (18-page PDF, `main.pdf`; `main.tex` unchanged at sha `5d8f548d…`; PDF rebuilt
since the prior audit: sha `242c2995…`).
**Mode:** read-only. No manuscript, code, data, config, guide or result was modified; no inference,
generation, revision, compilation, Pyright, EvalPlus or statistical test was executed.
**Verdict: `AUDIT_COMPLETE_AUTHOR_DECISIONS_REQUIRED`.**

## 1. What Direct, Agentic, Hosted and `cycles` actually are

| Term | Code/records | Consequence |
|---|---|---|
| **Phase 1** | one-shot generation, no review (6,193 candidates) | the only true one-shot baseline |
| **Direct** | one fresh generation + up to 5 tool-check rounds; same model reviews with tool text and returns whole-code revisions; 4,232/6,193 runs never changed code | it is a **single-agent revision protocol**, not one-shot; label is ambiguous |
| **Agentic** | same outer loop with developer/analyzer split and separate histories; analyzer decides submit/revise; developer revises | a real architectural variant; at the cap the analyzer records `revise` but cannot revise |
| **Hosted** | the **direct** code path (no `interaction_mode` in config, default direct) on two API models (`deepseek-v4.1-flash`, `mimo-v2.5`) | **not a third protocol**; confounded with model identity and backend |
| **Cycle** | one stored `rounds` entry = one compile/Pyright check of the current candidate | direct round 5 is check-only; agentic round 5 has a decision but no revision |

Reported anchors are arithmetically correct: 6,193 attempted, 5,962/5,957/1,084 evaluable, mean
cycles 1.854/1.534/1.143, caps 985/405/10, transitions 472/255, 533/145, 67/4, net +3.64/+6.51/+5.81
pp, CIs from the stored 542-task bootstrap. The 5,957 reconciles exactly: 6,193 − 231 missing-task − 6
missing-final + 1 overlap.

## 2. Top findings

### F1 — Direct is a revision protocol, not one-shot (P1, confirmed)
`src/phase6/run.py:224-296` has reviewed and revised code since commit `cd92540` (2026-09-15). The
author's recollection matches Phase 1. The manuscript does not explicitly claim one-shot direct, but
the term is never defined.

### F2 — Hosted is not a protocol (P1, confirmed)
The hosted config has no `interaction_mode`; `Phase6Config` defaults to `direct`. The hosted rows show
the direct signature (no decision at the cap). The table caption "Iterative revision by protocol"
therefore compares two protocols plus a model/backend cohort.

### F3 — Initial revision labels are audit-derived (P1, confirmed)
Final labels are stored historical oracle outcomes. Initial labels are **not stored**; they were
produced by re-executing `rounds[0].code` with the current harness in the RQ3 workstream. The
472/255 and 533/145 transitions are a derived comparison, not a recorded experimental measurement.
The manuscript presents them without this provenance.

### F4 — Oracle-version asymmetry (P2, unverified risk)
The initial side used the current extractor; the final side used the historical extractor. At-risk
fence shapes are small (3 direct, 4 agentic initial; 63 agentic final), but the direction of any bias
is unknown. A same-version re-evaluation would be a proposal, not executed.

### F5 — Agentic empty-revision bug (P2, confirmed)
Six `muse-glimmer:30b` agentic runs end with empty code; the empty-revision guard exists only in the
direct branch. Excluding them is correct; the asymmetry is undocumented. One of the six is also a
missing-task row, explaining 5,957 rather than 5,956.

### F6 — Cap semantics differ (P2, confirmed)
Direct breaks before review at round 5 (985 rows with `decision=null`); agentic reviews at round 5 and
may record `revise` that is never executed (363 rows). Cycle counts are checks, not revision
opportunities.

### F7 — Cache drift (P1, confirmed, outside Phase 6)
The current EvalPlus cache has 542 tasks; 21 dataset tasks are absent, including Mbpp/249. Phase 7
nonetheless stored 18 rows for Mbpp/249, so the task was present at run time. The 231/236/42 "missing
task" exclusions are a **reanalysis** limitation; final labels exist for all runs.

### F8 — Frozen labels are not reproducible with the current extractor (P1, confirmed)
20 corpus rows (2 test) depend on the pre-fix extraction; the current classifier has no
contract-mismatch branch. Labels are frozen; the current code would classify them differently.

### F9 — Aggregation differs across RQs (P2, confirmed)
RQ1/RQ2 use per-label majority; RQ3 uses whole-set majority. The 19 RQ3 ties are whole-set
three-way-distinct; per-label majority would retain them. 19/24,860 pairs; direction unchanged.

### F10 — McNemar/Holm sentence mismatched (P1, conflicting output)
The stored McNemar+Holm table compares Phase 6 final vs Phase 1 original for 2 hosted models; the
reported revision analysis is initial→final bootstrap over 542 tasks. Stored statistics inputs for
Phase 4/7 are stale (hash mismatch).

### F11 — MiMo hosted cohort is V2.5 (P1, confirmed)
Detection uses `mimo-v2.6-flash`; hosted revision and Phase-1 baseline use `mimo-v2.5`; roster and
citation still say V2.5. Under AD-3, hosted revision must not be attributed to V2.6.

### F12 — Administrative gaps (P0 for submission, not scientific)
Declarations, data availability, affiliation/e-mail/ORCID are absent; 310B is unsupported (official
card 309B total / 15B activated).

## 3. RQ impact matrix

| RQ | Status | What is supported | What needs qualification |
|---|---|---|---|
| RQ1 | supported | counts, trade-off table, hosted comparators, 900/1,243 | error-row policy; aggregation rule; MiMo roster |
| RQ2 | supported | 575→971, +31.9 CI, baseline 0.210, transitions | 3,726 exclusion; two checkpoints documented only |
| RQ3 static | supported with wording fix | 17/17 recorded signal, Pyright 7/79, union | "raw-input" wording; pre-fix normalizer |
| RQ3 feedback | supported | 24,835, 1,631/1,896, conditional cells | class-level diagnostic; bundled prompt |
| RQ3 revision | numbers supported; interpretation restricted | within-run pairing, final labels, CIs | direct/hosted labels, derived initials, no control, cap semantics |

## 4. Gate status

| Gate | Status | Note |
|---|---|---|
| G1 primary-source coverage | PASS | code, raw rows, hashes; no HTTP logs |
| G2 Direct/Agentic/Hosted/counter | PARTIAL | semantics established from code/records; no run manifest |
| G3 corpus/label/oracle | PARTIAL | counts pass; cache drift, set-equivalence unresolved |
| G4 config/identity/info/training | PARTIAL | 2 checkpoints documented only; temperature inferred |
| G5 scoring/pairing/statistics | PARTIAL | aggregation inconsistency; stale stats |
| G6 RQ3 tools/feedback | PASS | numbers verified; provenance caveats |
| G7 whole-paper claims/reproducibility | PARTIAL | multiple wording/provenance issues |
| G8 read-only + portable evidence | PASS | package and hashes; no modifications |

## 5. Proposals (no implementation)

- **Documentation only:** define direct/agentic/cycle; state that hosted is the direct path on API
  models; disclose derived initial labels; correct "raw-input"; describe the actual bootstrap.
- **Restrict claim/scope:** do not compare direct/agentic/hosted as protocols; report hosted as a
  model cohort; restrict revision claims to the paired 542-task analysis.
- **Author decision:** MiMo hosted cohort, McNemar sentence, aggregation rule, 542 vs 563 wording,
  310B, declarations.
- **Reanalysis (requires approval):** same-version initial/final labels; per-label aggregation
  sensitivity; recompute statistics on current inputs.
- **Reexecution (not authorized):** none required merely to describe the records; only the
  same-version label check would need it.

## 6. Paths

- `00-EXECUTIVE-REPORT.md` (this file)
- `01-phase-and-cohort-map.md`, `phase-map.csv`
- `00-source-manifest.csv`
- `02-issue-register.csv` (24 issues)
- `03-author-decision-queue.md` (11 decisions)
- `A01/` … `A07/` workstream reports and CSVs
- `A07/claim-evidence-ledger.csv` (24 claims)
- `evidence/` portable excerpts, `MANIFEST.sha256`
- ZIP: `methodological_consistency_audit_2026-11-25.zip`

## 7. Assurance

No model inference, API call, generation, revision, fine-tuning, compilation, Pyright, EvalPlus
execution, or new statistical test was performed. No source, manuscript, guide, config, result or
label was modified. Baseline and final git status are in `evidence/`. The audit is complete for the
available evidence; remaining gaps are named in the issue register.
