# A07 — Independent challenge

## Strongest objection to the paper's RQ3 revision story

The revision table is presented as a comparison of three protocols. The records show:

- **Direct** is a single-agent revision loop, not one-shot generation (the one-shot baseline is
  Phase 1).
- **Hosted** is the same direct loop on two API models; it is not a third interaction strategy.
- **Agentic** is a two-agent loop; the manuscript does not define what changed beyond the label.
- The paired initial→final labels are **half derived after the fact**: final labels are historical,
  initial labels were produced by re-running the stored round-1 code with a different extractor
  version.
- The cycle count is a count of **tool checks**, and the cap is enforced differently in direct (no
  decision at round 5) and agentic (decision recorded but no revision).

A reviewer could accept every number and still reject the sentence "protocol X improved validation
by Y points" as an inference about protocols.

## Steelman of the paper

- The per-cohort counts are exact and the intervals are task-clustered.
- The manuscript does not claim agentic is superior; Guide 13 explicitly forbade that comparison.
- Direct and agentic share models, so the architecture contrast is at least model-controlled.
- The initial code is stored and the final code is stored; the pairing is within-run, not a join on
  task alone.
- The derived initial labels use the same EvalPlus oracle, and the at-risk extraction cases are few
  (3-63 fence shapes; 20 corpus format rows).

## Where the steelman fails

- It still cannot separate protocol from model for hosted.
- It cannot establish that the initial and final labels were produced by the same measurement
  instrument.
- It cannot support the McNemar/Holm sentence, which belongs to a different stored comparison.
- It cannot claim 542 tasks as the experiment's coverage; the runs cover 563.

## What would change the verdict

- A stored initial-label record produced at run time (not a reanalysis).
- A hosted cohort run under the same models as direct/agentic, or a re-labeling of hosted as a model
  cohort.
- A same-version re-evaluation of initial and final code (proposal, not authorized).

## Hostile reading of "cycles"

If a reader interprets "mean cycles" as "mean revisions", the direct/agentic comparison is wrong:
direct rows with 1 cycle may still have one review+revision (the revision is applied before the next
check), and agentic rows at the cap record a revise decision that is never executed. The manuscript
says "up to five cycles" but does not define a cycle. This is a reporting ambiguity, not a numeric
error.
