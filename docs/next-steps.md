# Next steps

[Existing ideas](ideas-log.md) · [Run plan](PLAN.md)

Freeze the rule strengths. Compare always applying effects against a learned gate under controlled hint corruption.

## When to ignore a hint

The 32-unit gate reduced relative MASE from 1.181 to 0.859 with mismatched effects. It still lost to the history forecast (0.842). With correct future-derived effects, gating increased error from 0.522 to 0.654. These are retrospective hint-use diagnostics on 3266 previously studied windows. The gate accepted 47.6% of mismatches and 65.8% of correct hints.

Evaluate several corruption draws and a loss-weighted gate on fresh sources. Require improvement over both constant choices in the worst condition.

## Failure analysis across ten hint permutations

Weighting the gate by the cost of a wrong choice cut clean relative error from 0.654 to 0.582. With shuffled hints it increased mean error from 0.873 to 0.908. Ignoring effects scored 0.842 in the corrupted arm. Neither learned policy cleared both controls. These effects use the true future.

A larger penalty for ignoring useful effects increased exposure to bad ones. Evaluate a threshold chosen on a development-only quality mixture and a separate test corpus.
