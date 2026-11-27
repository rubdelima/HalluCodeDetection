# RQ2 OPEN POINTS

**Date:** 2026-11-24. Items that RQ2 cannot resolve without editing another
section or running a new analysis.

1. **Training provenance for the balanced checkpoints.** The two balanced
   fine-tunes are documented in the dossier but lack local Optuna, metric or
   checkpoint records. RQ2 reports them as retained designs, not verified
   training replications. A data-availability note belongs outside RQ2.

2. **Raw versus normalized detector input.** The detector saw raw generation
   while the oracle scored normalized code; 684 of 1,243 candidates contain
   fences. RQ2 avoids claiming a cause for Syntax precision and reports the
   case C01R only because it is non-fenced. This belongs in Threats to Validity.

3. **C03 harness artifact.** The empty-input evidence line is a harness
   artifact; RQ2 uses only the genuine inputs. The case packet documents the
   artifact.

4. **C04 omitted.** Its runtime accusation is false under the oracle, but
   `max([])` is not excluded by the specification; it is not a clean false
   alarm. A non-fenced alternative exists if a replacement is needed.

5. **No ablation.** The study cannot separate labels, rationales, weighting or
   balancing. RQ2 attributes the observed differences to the bundled training
   procedure and says so explicitly.

6. **One out-of-vocabulary prediction.** One candidate carries a `range` label;
   filtering or excluding it leaves the conclusions unchanged.

7. **Scope.** One model family, four retained checkpoints, 113 held-out Python
   tasks and an EvalPlus-derived oracle. No deployment, repository-level or
   other-language claim is supported.
