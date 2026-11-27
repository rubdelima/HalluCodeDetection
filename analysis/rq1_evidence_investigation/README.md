# RQ1 evidence investigation — working directory

Investigation of RQ1 (*How reliably can small language models detect different
types of failures in AI-generated code?*) for the Software Quality Journal
submission. This directory is **read-only with respect to the repository**: no
file outside `analysis/rq1_evidence_investigation/` may be created or modified.

## Ground rules

- Primary data are treated as immutable. Nothing is re-generated, relabeled or
  rewritten; every derived file lives here.
- Inference temperature is 0.0 throughout. This is one unified experiment, not a
  chronology of settings.
- **MiMo V2.5 is out of scope.** The MiMo condition is `mimo-v2.6-flash`
  (verified in the persisted rows). Never compare against V2.5.
- Detector outputs are `{syntax, runtime, functional, correct}`, multilabel with
  the documented scoring parser. `correct` is an explicit label, not the absence
  of labels.
- Populations (`CORPUS_ALL`, `DETECTION_TEST`, `DETECTION_MATCHED`,
  `OWN_FAILURES`, `REFERENCE_CORRECT`) must be reported with their counts before
  any percentage.
- Scripts go in `scripts/`; every table records the script and input that
  produced it.

## Data identity (verified by the lead agent before delegation)

See `provenance/LEAD-RECON.md`. In short:

| Role | Path | Rows |
|---|---|---|
| Generated candidates (T=1.0 corpus, 11 local generators) | `data/results/evalplus/dataset_base.json` | 6,193 |
| Rationale records (3 judges × 6,193) | `data/results/evalplus/judge/dataset_judge.jsonl` | 18,579 |
| Detector judgments (Phase 4, 20 detectors) | `data/results/evalplus/evaluation_results.jsonl` | 74,580 |
| Task split reproduction (audit artifact) | `sqj/revisao/a4_split_dump.json` | train 12,078 / val 2,772 / test 3,729 |
| Hosted generation baseline (T=0.0, separate corpus) | `data/results/evalplus/phase1_temp0/hosted/dataset_base.json` | 1,126 |
| Tool-assisted detection (RQ3, not RQ1) | `data/results/evalplus/phase7_local_tools/…` | 22,374 |

`DETECTION_TEST` = 113 held-out tasks × 11 local generators × 3 rationale
records = 3,729 detector rows per model; 1,243 unique candidate programs.

## Detector manifest

The 20 evaluated detectors are frozen from the persisted rows, not from YAML
(no configuration file enumerates them). `provenance/DETECTOR-MANIFEST.csv`
SHA-256: `95ea72396850cccc1d7e2979ba55e0232e521595baf8e15e4b6979bb13a70284`.

## Result

Read `rq1-final-investigation-report.md` first; decisions and open questions
are in `rq1-unresolved-questions.md`; exact formulas and denominators in
`rq1-methods-and-denominators.md`.

## Reproduce

```bash
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A01_build_canonical.py
# ... A02 ... A09; see rq1-methods-and-denominators.md section 10
```

Every script is read-only with respect to the repository and writes only inside
this directory. The canonical tables are 38 MB in total; the largest file is
`provenance/canonical_rq1_rows.csv` (74,580 rows x 35 columns).
