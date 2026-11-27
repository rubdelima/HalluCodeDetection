# RQ3 revision trajectories, stopping and tool overhead

Sources: `RQ3-cycle-histogram.csv`, `RQ3-stop-decisions.csv`, `RQ3-tool-call-counts.csv`,
`RQ3-trajectories.csv`; script `scripts/E08_cycles.py`.

## 1. Cycle use

| Protocol | Runs | Mean cycles | Single-cycle | Hit five-cycle cap |
|---|---:|---:|---:|---:|
| direct | 6,193 | 1.854 | 67.9% | 15.9% |
| agentic | 6,193 | 1.534 | 73.1% | 6.5% |
| hosted | 1,126 | 1.143 | 89.9% | 0.9% |

## 2. Stopping decisions

- Direct: 985 runs reached five cycles; the last stored decision is `submit` for 5,208 runs and
  absent for the capped remainder. Agentic: 405 capped, 5,830 ending in `submit`, 363 with a final
  `revise` decision. Hosted: 1,116 ending in `submit`, 10 capped.
- Code versions per run: 1.65 (direct), 1.34 (agentic), 1.13 (hosted). 4,247 direct runs ended with
  the same code hash as the first round; 232 submitted with a failing compile or Pyright status.

## 3. Diagnostic transitions

- A warning present in an earlier cycle disappeared by the final cycle in 637 direct runs and 536
  agentic runs.
- A revision can remove the static warning without fixing the program: `RQ3-R3` ends with compile
  and Pyright clean and a functional failure. Many such runs are in the `both_failing` bucket with a
  final functional label.
- Revision does not require a warning: many runs revise at least once with no failing diagnostic,
  and some regress without any tool signal (`RQ3-S6` in the feedback setting is an analogous case).

## 4. Tool overhead (measured tool time only, not cost)

| Protocol | Compile calls | Pyright calls | Mean Pyright seconds | Total tool seconds |
|---|---:|---:|---:|---:|
| direct | 12,294 (2 per cycle) | 11,482 | 0.675 | 4,183 |
| agentic | 9,502 | 9,502 | 0.561 | 3,477 |
| hosted | 1,287 | 1,287 | 0.448 | 505 |

No token counts, prices or wall-clock latencies are stored for the revision loop. The only efficiency
evidence is cycle count and measured static-tool execution time; no cost claim is made.

## 5. Trajectory-level caution

Cycle counts and outcomes are associated descriptively (capped runs are more common in the direct
protocol, which also has the lowest net gain), but initial difficulty is not controlled. No causal
claim about cycle count is possible.
