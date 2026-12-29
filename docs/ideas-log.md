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

No benchmark runs yet. Record the idea, score change, uncertainty and run link here.

## Tried: did not work (and why)

No failed experiments recorded. Include failures and inconclusive comparisons with the evidence and next decision.
