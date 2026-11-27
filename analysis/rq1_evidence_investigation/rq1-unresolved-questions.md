# RQ1 unresolved questions

Only questions that remain after proactive inspection. Sorted by whether they
block analysis (B), affect interpretation (I), or are cosmetic/provenance (P).

## Blocking decisions for the researcher

| ID | Question | Options and evidence | Consequence |
|---|---|---|---|
| B1 | Primary unit: candidate or row? | Candidate-majority recommended: the 3 replicas are the same input; row-vs-candidate gap ≤0.0054; row unit inflates n ×3 and hides instability up to 14.9% | Choosing the row unit makes every interval too narrow and invites a pseudo-replication objection |
| B2 | Do the 4 fine-tuned detectors appear in RQ1? | Recommended: no, except one pointer sentence. Best fine-tune (0.7812) would rank second, two never emit `syntax` | Merging them claims a fine-tuning benefit inside RQ1 and breaks RQ isolation (Gate 7) |
| B3 | How to disclose the in-place repair of the detector file? | Commit `3f24828` rewrote 7,065 rows (3,774 retired-MiMo, 2,218 gpt-oss); prior `rq2_detection_metrics_ci.csv` is a different snapshot | The historical CSV must not be quoted as current; one data-availability sentence recommended |
| B4 | Keep case C05 (timeout vs reference `runtime`)? | Recommended: keep, paired with the 62-exception-only Runtime sensitivity | Dropping it hides a construct limit of the oracle; keeping it invites a question about oracle trust |
| B5 | Report `v1` subtype splits at all? | Available: syntax grammar 14 / contract-recoverable 3; runtime exception 62 / timeout 17 | Subtype denominators are small (17 and 79); report counts, not rates, and only as description |

## Interpretation questions

| ID | Question | Evidence |
|---|---|---|
| I1 | Is the C01 subtype grammar or contract mismatch? | A07 says grammar (`compile()` reproduces the error); A02 calls it parser-recoverable. A09 traced the code and supports grammar. Changes the syntax denominator by one candidate (14/42 vs 15/45) |
| I2 | Does `classify.py` match the official EvalPlus oracle for MBPP set-equality tasks? | `MBPP_OUTPUT_SET_EQ_TASKS` is not implemented; affects an unknown subset (e.g. Mbpp/249-like tasks). Documented as a secondary oracle-fidelity risk |
| I3 | Are the 21 MBPP corpus tasks missing from the cached release a problem? | 21/399 corpus MBPP tasks absent from `MbppPlus-v0.2.0.jsonl`; their prompt/assertion text is unverifiable. Affects case analysis and any prompt-level claim |
| I4 | Should RQ1 keep the temperature-1.0 code corpus? | Detection was performed on it; the temperature-0.0 corpus is a separate generation replication (only 2,069/6,193 codes identical). Switching populations would require re-running detection |
| I5 | How should the fenced-input asymmetry be framed? | Detectors saw raw text (684/1,243 fenced); the oracle used normalized code. Alarm rate is *lower* on fenced inputs, and fenced share is confounded with generator, so it is a limitation, not a finding |
| I6 | Is "runtime is the hardest class" a safe phrasing? | Supported as a blind spot (32/79 none), but Runtime recall is partly unobservable: 17/79 are timeouts with no stored failing input |
| I7 | Should the k/N consensus use N=16 or N=20? | N=16 recommended for RQ1; N=20 changes runtime 32→27 and exact 46→41, no conclusion changes |

## Provenance / cosmetic

| ID | Question | Evidence |
|---|---|---|
| P1 | No YAML enumerates the 20 detectors | `config.yaml` lists 17 including a retired id; manifest frozen from data (`DETECTOR-MANIFEST.csv`) |
| P2 | 60 rows (0.08%) came from the earlier JSON-fence parser | Stored predictions are the measurement; re-running detection is out of scope |
| P3 | 18 rows carry a stale `error` string and a valid prediction | Counted as judgments; flagged in `reliability/A04-invalid-outputs.csv` |
| P4 | 13 contradictory `{correct, functional}` predictions and 3 `range` labels | Scored as written; `range` is invisible to the four-class F1 but breaks exact-set equality |
| P5 | Historical statistics use n=3,726 and a retired MiMo id | Obsolete: current file has 0 error rows and `mimo-v2.6-flash` only |

## Not observable from available records

- Per-row sampling temperature, run timestamp, git commit or resolved config for
  each detector run (no run manifest next to `evaluation_results.jsonl`).
- The failing input for the 17 timeout positives (only "timeout" is stored).
- Self-detection for the hosted models: they generated a different corpus that
  no Phase-4 detector scored.
- The exact prompt/assertion text for the 21 missing MBPP tasks.
- Whether a given detector "understood" a program: only labels and raw
  responses are stored, not internal state.
