# 22 — Frozen results and scope check

**Mode:** transcription check only. No inference, benchmark execution,
statistical test, metric computation or data edit was performed.

## Frozen anchors checked against the manuscript

| Anchor | Frozen value | Current manuscript | Status |
|---|---|---|---|
| RQ1 always-Correct | 900/1,243 (72.41%) | 900/1,243 | unchanged |
| RQ1 SLMs below floor | 11/14 | "eleven of fourteen" in Conclusion; ranking in RQ1 | unchanged |
| RQ1 Runtime coverage | 26/79, 32/79 unnamed | 26/79 and 32/79 | unchanged |
| RQ1 wrong unanimity | 4/14 failing approved, 14/14 correct rejected | both counts | unchanged |
| RQ1 self-detection | −5.19 pp | −5.19 | unchanged |
| RQ2 exact | 575→971 | 575→971 | unchanged |
| RQ2 false alarms | 556→130 | 556→130 | unchanged |
| RQ2 missed failures | 24→95 | 24→95 | unchanged |
| RQ2 recall | 93.0→72.3% | 93.0→72.3% | unchanged |
| RQ2 transitions | 469/73; 433/33/3 | both | unchanged |
| RQ2 binary alert | 5/76; 60 exact/16 mislabelled | both | unchanged |
| RQ2 selection contrast | 95 vs 65 missed | both | unchanged |
| RQ3 archived compilation | 17/17, composite Syntax | 17/17, archived Phase 5 signal | scoped, count unchanged |
| RQ3 Pyright | 7/79, 20/1,164 | both | unchanged |
| RQ3 offline union | 0.712→0.722, +6.3 false alerts | both | unchanged |
| RQ3 feedback | 24,835 valid; 1,631/1,896 | both | unchanged |
| RQ3 alert transitions | 1,639/831 | both | unchanged |
| RQ3 conditional | 170/1; 1/136; 9/83 | all three | unchanged |
| RQ3 revision | 5,962/5,957; 472/255; 533/145; +3.64/+6.51; 542 tasks | all | unchanged |
| RQ3 exclusions | 21 MBPP tasks; five dual-agent final-code gaps | both | disclosed |

No number was recomputed, relabeled or moved between cohorts. The Hosted
revision cohort remains excluded; no hosted revision number appears.

## Statements removed or narrowed

| Old statement | Action | Reason |
|---|---|---|
| "Compilation tracked the recorded raw-input compile signal" | Narrowed to archived Phase 5 signal on the historical extraction | The recorded signal is pre-fix normalized, not raw text |
| "17/17 independent validation of Syntax" | Removed; 17/17 is descriptive of the archived comparison | Construct overlap and extractor-version dependence |
| "All inference used 0.0" | Replaced by stage-specific temperatures | Corpus acquisition was 1.0 |
| "Direct and agentic protocols" | Replaced by single-agent and dual-agent revision | Audit terminology |
| "Hosted revision protocol" | Removed; hosted models are detection comparators | Hosted used the single-agent path and older endpoint |
| "McNemar + Holm for revision" | Removed; bootstrap only | No matching McNemar output for the published cohorts |
| "310B" | Replaced by 309B total | Official V2.6 card |
| "MBPP/249" | Not introduced anywhere | Author decision |

## Unresolved scoring description

The binary-alert definition is now stated once in Methods: any predicted set
containing Syntax, Runtime or Functional. The historical signed tables were not
re-derived, so the transcription check confirms the printed values, not a new
derivation from raw predictions. The RQ1/RQ2 per-label majority and the RQ3
whole-set/one-response aggregation are now disclosed; no reanalysis was run.

No new experiment, ablation or inference is proposed or implied.
