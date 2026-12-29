# Ideas log (GIFT-Eval-CTX)

## To try

Start with the [reference run](PLAN.md). Freeze the comparison before tuning and use paired measurements on held-out examples.

### 1. Estimate the value of context

Compare history only, the original context and context shuffled within a dataset and horizon. Keep model and decoding fixed.

**Decision.** Require lower MASE than both controls on unseen series with paired intervals by series.

### 2. Translate events into forecast adjustments

Extract event onset, duration and direction into structured fields. Train a residual model on separate datasets and compare with raw text prompting.

**Decision.** Require gains on held-out domains and report extraction errors separately from forecast errors.

### 3. Learn when to ignore advice

Train a gate using past context reliability and forecast disagreement. Test stale, contradictory and missing context against always-on and never-on policies.

**Decision.** Keep the gate if it lowers worst-group error while retaining gains on clean examples.

## Tried: worked

| Idea | Result | Note |
|---|---|---|
| Rebuild the official scoring | All 24 leaderboard entries match | `scoring.py` |
| Write the effects into a standard forecast with rules (a simple version of idea 2) | 0.844 to 0.526 on ten untouched sources, difference −0.318 [−0.521, −0.183] | [rules.json](../results/rules.json) |
| Control for idea 1: effects of another example | 1.190, worse than naive | The content of the effects matters. Shows also why idea 3, ignoring bad advice, is needed |

## Tried: did not work (and why)

| Idea | Result | Why |
|---|---|---|
| Scale the seasonal cycles to the named height | 0.573 to 0.577 (half strength) and 0.581 (full) on the development sources | Not investigated. Switched off |

## When to ignore a hint

The 32-unit gate reduced relative MASE from 1.181 to 0.859 with mismatched effects. It still lost to the history forecast (0.842). With correct future-derived effects, gating increased error from 0.522 to 0.654. These are retrospective hint-use diagnostics on 3266 previously studied windows. The gate accepted 47.6% of mismatches and 65.8% of correct hints.

Evaluate several corruption draws and a loss-weighted gate on fresh sources. Require improvement over both constant choices in the worst condition.

## Failure analysis across ten hint permutations

Weighting the gate by the cost of a wrong choice cut clean relative error from 0.654 to 0.582. With shuffled hints it increased mean error from 0.873 to 0.908. Ignoring effects scored 0.842 in the corrupted arm. Neither learned policy cleared both controls. These effects use the true future.

A larger penalty for ignoring useful effects increased exposure to bad ones. Evaluate a threshold chosen on a development-only quality mixture and a separate test corpus.
