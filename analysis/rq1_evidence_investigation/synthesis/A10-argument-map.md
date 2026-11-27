# A10 — Argument map for RQ1 (evidence order, not ranking order)

**Status of this document.** Synthesis of validated outputs only. It contains
no manuscript prose: it states *what must be argued, in what order, with which
numbers, and where each claim stops being supported*. Every number is either
taken from a validated agent table (`A03`–`A09`) or recomputed by
[`A10_verify_headline_numbers.py`](A10_verify_headline_numbers.py); the
recomputed values are in [A10-verification.txt](A10-verification.txt). The
finding identifiers refer to [A10-finding-ledger.csv](A10-finding-ledger.csv).

**Scope.** Article RQ1 = *how reliably can small language models detect
different types of failures in AI-generated code, without tool feedback*. 16
general-purpose detectors (11 local Ollama + 3 HF Gemma + 2 hosted) on 1,243
held-out candidates. The 4 fine-tuned conditions are RQ2 material (S5) and the
Phase-7 tool-assisted rows are RQ3 material; neither enters this chain.

---

## 1. How the chain was ordered

The sequence is determined by what the evidence can carry, not by the
conventional "benchmark → table → winner → ablation" paper order:

1. **Population first (F1).** Every later number is a ratio whose denominator
   is the class mix of one frozen cohort. If the reader does not know that
   72.41% of the cohort passes, they will read exact-set accuracy as skill.
2. **Class contrast second (F2, then S1).** The RQ asks about *types* of
   failure. The class-level view is where the data are unambiguous and where
   the mechanism is observable: runtime is missed roster-wide; syntax is
   claimed freely and imprecisely on 17 candidates.
3. **Error typology third (F3).** Before any ranking, the reader must know that
   the two common failures are *silent clearance* and *wrong type*, which are
   different events with different consequences.
4. **Cases fourth (C02/C05/C06/C04/C07).** The cases are what turn "recall
   0.09" into "the detector says `functional` when the program crashes on the
   task's own first example". They come *before* the ranking claim, because
   they are also the counterexamples that constrain it.
5. **Ranking claim fifth (F4).** Only now does "which detector is best" become
   answerable, and the answer is that the cohort does not separate a leader.
6. **Self-detection sixth (F5).** This is the step from "which model" to "what
   kind of instrument"; it is descriptive and must be framed that way.
7. **Boundaries last (S2, S3, S8, S9, S6, S10).** Construct limits, data
   integrity and superseded prior art belong at the end so they qualify claims
   already stated rather than pre-empting them.

Rejected orderings, and why:

- *Winner first.* The data do not support a winner (F4: CI lower bound 0.00),
  so a leaderboard lede would be retracted by its own interval.
- *Runtime first.* Tempting, because it is the cleanest result; but
  "runtime is hard" is only interpretable once the reader knows runtime is
  6.4% of the cohort, that 17 of 79 are timeouts, and that the modal
  substitution is `functional`.
- *Cases last (appendix).* The cases carry the mechanism and two of them
  (C05, C04) are arguments against the reference label or against the leader;
  relegating them would hide the counterevidence.
- *Fine-tuned block as a comparison.* It is a different condition trained on
  part of this corpus (S5). Any ordering that lets it appear above the
  general-purpose block converts RQ1 into a fine-tuning claim.

---

## 2. Where the claim is about the population, and where it is only descriptive

| Claim | Level | Population it is about | What it is **not** |
|---|---|---|---|
| F1 floor | population census | 113 held-out tasks × 11 generators = 1,243 candidates, 343 failing | not an estimate for HumanEval+/MBPP+ at large, and not a model comparison |
| F2 runtime blind spot | population census + descriptive consensus | 79 runtime-positive candidates among the 1,243; 16-detector consensus | not a probability that "SLMs cannot detect runtime errors"; 17/79 are timeouts |
| S1 syntax | population census of a rare class | 17 syntax-positive candidates (14 grammar-attributable) | not a stable rate: one candidate moves it 5.9 pp |
| F3 typology | census over 20 conditions | 18,000 correct-side and 6,860 failing-side candidate–detector groups | not a cost model, and not independent of the test suite's coverage |
| F4 ranking | inferential, post hoc | the 16-condition cohort; 113 task clusters | not a population-level claim about model families, and not a test of a pre-registered pair |
| F5 self-detection | descriptive matched contrast | 343 own-failure candidates; 11 exact generator/detector pairs | not causal, not "self-knowledge", not about the 4 fine-tunes |
| S2 fence | descriptive, confounded | 1,243 candidates split by a text property | not a causal statement about detector caution |
| S7 concentration | population census | 31 tasks with runtime positives; 563-task corpus | not a difficulty decomposition |

Two sentences that must never appear: "SLMs detect only X% of failures"
(no single population supports "SLMs"), and "the best model is Muse Glimmer"
(F4 makes that `qualified`).

---

## 3. The chain, step by step

### Step 0 — Frame (no finding yet, ~1 short paragraph)

- **Problem the reader must grasp:** the study asks whether a model can tell
  correct generated code from three kinds of failure *by reading it*, with no
  execution, no tests, no tool output.
- **What must be established before any result:** the detection cohort is
  113 held-out tasks × 11 generators (1,243 candidates), each judged by 20
  conditions; three rationales per candidate are the *same* input re-run, so
  the independent unit is the candidate, not the 3,729 rows (S3).
- **Connector:** "so that 27.59% of what the detectors read is failing code."

### Step 1 — The floor (F1)

- **Reader must understand:** 900/1,243 candidates are `{correct}`; the
  always-`{correct}` rule scores 0.7241 exact-set accuracy and 12 of the 16
  general detectors fall below it (range 0.3298–0.7973).
- **Diagnostic contrast:** exact-set accuracy vs alert recall — the two
  detectors with the highest alert recall (93.0%, 87.8%) are also two of the
  12 *below* the accuracy floor.
- **Concrete case:** none needed here; C04/C07 are held for Step 3.
- **Qualified inference:** accuracy alone cannot rank these detectors, and a
  detector below 0.7241 is not useless on that account (it may be the only one
  that alerts).
- **Limitation to carry forward:** the floor is a property of this class mix.
- **Connector to next:** "which class is actually missed?"

### Step 2 — The class contrast (F2, then S1)

- **F2 (runtime):** recall 0.0253–0.3291, median 0.1456, 11/16 below 0.20;
  32/79 runtime positives have k=0 at N=16 (27/79 at N=20); 0/79 have k=16;
  the 32 misses are *substitutions*, 16 to `{functional}` and 16 to `{correct}`.
- **S1 (syntax):** 17 candidates; recall 0.0588–0.9412; only two detectors
  exceed 0.25 precision, on 10 and 2 predictions respectively
  (6/10 = 0.60 and 1/2 = 0.50), with 13 of 16 below 0.25; the most permissive
  emits 141 false positives.
- **Diagnostic contrast:** the sharpest single contrast in the data is between
  runtime (nobody names it, everybody says something) and functional (the
  class the roster can name: 16/16 on C07).
- **Concrete case:** C02 (runtime reference, 11/16 `functional`, 4/16
  `correct`, 1 replica-split) — the mechanism is a type error, not silence.
- **Qualified inference:** the class that is hardest is the one whose evidence
  is only visible under execution; the class that is easiest to *claim* (syntax)
  is the one with the worst precision.
- **Limitation to carry forward:** 17/79 runtime positives are timeouts with no
  stored input; 3/17 syntax positives are parser-contract recoveries. Both
  change the *level*, not the ordering (A09 S4.3b, S4.5b).
- **Connector:** "if misses are substitutions, what does the error profile look
  like as a whole?"

### Step 3 — Error typology (F3) + the case block (C05, C04, C07, C06, C03)

- **Reader must understand:** 28.82% of failing groups are cleared with an
  explicit `{correct}`; 12.92% of failing rows get a wrong type; the dominant
  substitution is runtime→functional (54.57% of runtime rows); unsupported
  alarms on passing code are 34.31% of correct-side groups and 84.31% of them
  claim `functional`.
- **Diagnostic contrast:** silent clearance vs wrong diagnosis — the first is
  a validation failure, the second is a triage failure. C07 (715/1,008 tests
  fail, 16/16 catch it) vs C03 (only 6 of 115 tests pass, 0/20 detect it) shows
  the same roster at both extremes.
- **Concrete cases, in this order:**
  - **C02 / C05** — a genuine defect mislabelled (wrong type, or a timeout that
    hides a spec error). C05 is the case where the *reference* is arguably
    weaker than the detector's answer.
  - **C04** — 20/20 alarm on a program that passes 951 tests, and the leader's
    stored rationale is demonstrably false. This is the case that stops the
    reader from reading rationale text as explanation.
  - **C06** — the generator clearing its own crashing program while 10/10
    peers flag it. This is the bridge to Step 5.
  - **C03** — the only unanimous functional miss, and it is partly a
    specification convention the task statement never states.
- **Qualified inference:** the roster is not blind so much as *miscalibrated in
  class*; and at least one "false alarm" (C04) is a true alarm whose rationale
  is wrong, while at least one "miss" (C03/C05) is a label-construct case.
- **Limitation:** cases were selected on outcomes (A07 selection audit), so
  they illustrate and never estimate.
- **Connector:** "given this error profile, is any detector demonstrably
  better?"

### Step 4 — The ranking does not separate (F4)

- **Reader must understand:** +3.46 pp (991/1,243 vs 948/1,243), paired
  task-clustered 95% CI **0.00 to +6.92 pp**, post hoc from 16 conditions,
  34 tasks favour / 25 against / 54 tie.
- **Diagnostic contrast:** the same roster ordered by macro-F1 puts
  `gpt-oss:20b` second and `deepseek-v4.1-flash` third — the top three are the
  same three models under both metrics, and the middle of the table reorders.
- **Concrete case:** C04 is the leader's false alarm; the leader is also the
  most *conservative* detector (68 alarms on 900 correct candidates).
- **Qualified inference:** RQ1 can state a cohort-level result ("the best
  general-purpose detector reaches 79.7% exact-set agreement, and the top gap
  is not separated from zero") but not a winner.
- **Limitation:** no multiplicity control; the pair was chosen after ranking;
  replica instability differs by backend and the fence composition differs.
- **Connector:** "if model identity does not separate performance, does the
  generator's relation to its own code?"

### Step 5 — Self-detection as an instrument property (F5)

- **Reader must understand:** 218/343 (63.6%) own failures flagged, 161/343
  (46.9%) exact; −5.19 pp vs the 10 peer local detectors (CI −9.34 to −1.07);
  but 4 generators are stricter on their own code (+9.0 to +14.4), 5 laxer
  (−15.0 to −34.5), 2 indistinguishable; ρ=0.927 with general alert propensity.
- **Diagnostic contrast:** `qwen3.8:27b` (+14.4 pp) vs `gemma4:31b` (−34.5 pp)
  on the identical candidates.
- **Concrete case:** C06 (`qwen2.5-coder:32b` clears 0 of the 15 own failures
  its peers flag, and 1/1 of its own in C06).
- **Qualified inference:** the pooled deficit is real as a matched description
  but is an average over opposite-signed effects and tracks how often a model
  shouts, not what it knows.
- **Limitation:** supported-descriptive; per-class per-generator cells are
  refuted (S11).
- **Connector:** "these statements hold only inside the construct — state the
  construct."

### Step 6 — Boundaries (S8, S2, S3, S6, S10 — one short subsection or the Limitations section)

- `correct` = the EvalPlus suite passed (S8); timeouts have no stored input;
  the detector sees raw fenced text while the oracle compiled stripped code
  (S2 `qualified`); replicas are repeated measurements (S3); the historical
  statistics CSV is superseded (S6); A04's trivial-macro-F1 sentence is
  retracted (S10).
- **Close on what RQ1 can claim:** execution-free judgment agrees with the
  oracle on roughly four in five correct programs by the strongest condition,
  names functional failures reasonably, almost never names runtime failures,
  and does not separate a best model — with the class-conditional denominators
  attached.

---

## 4. Cross-references: what belongs to RQ1, what is parked

| Material | Where it goes | Why |
|---|---|---|
| F1–F5, S1–S4, S7 | RQ1 Results | supported or qualified on the RQ1 cohort |
| S5 (4 fine-tuned conditions: 0.6412–0.7812) | RQ2, tagged; at most one Limitations sentence | different condition, trained on part of the corpus |
| Phase-7 tool-assisted rows (22,374) | RQ3 | different protocol |
| S2 fence asymmetry, S6 prior art, S10 correction | Limitations / data-availability note | validity, not results |
| S8 (EvalPlus test-boundedness) | Limitations, mandatory | blocks real-world-effectiveness claims |
| S11 (per-generator syntax) | deleted, not reported | refuted as evidence |
| C05's implication that one reference label is partly artifactual | Discussion or Limitations, with A02's subtype counts | it is a construct observation on 1 of 79 |

---

## 5. Claim-class vocabulary used in the ledger

- `population_descriptive` — census of the frozen cohort; no inference.
- `performance_descriptive` — detector metric with stated numerator and
  denominator; no test.
- `comparative_inferential` — a contrast with an interval; post hoc unless
  stated otherwise.
- `comparative_descriptive` — a matched contrast reported without a causal
  reading (F5).
- `mechanism_observational` — a mechanism read from stored fields or re-executed
  code; explanatory power limited to the observed case.
- `data_integrity` — a property of the measurement, not of the detectors.
- `scope_boundary` / `superseded_prior_art` / `negative_result` — material that
  constrains what may be claimed.

## 6. Status vocabulary and what each status permits

| Status | May be stated as | May **not** be stated as |
|---|---|---|
| `supported` | a result of this study, with its denominator | a general law; a causal claim unless `comparative_inferential` with an interval |
| `qualified` | a result with its qualifier in the same sentence (post hoc / confounded / n small / changed estimand) | a headline without the qualifier |
| `refuted` | evidence against a claim, or a correction of a published number | silent omission — refuted claims stay in the dossier to document the search space |
| `not_evaluated` | "not addressed here" / "reported as context only" | a result |

Gate 5 of the investigation spec requires refuted and ambiguous material to be
retained; that is why S6, S9, S10 and S11 are in the ledger even though none of
them will appear as a Results paragraph.
