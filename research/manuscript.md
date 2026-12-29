# Reliability of context — working manuscript

## Abstract

The benchmark supplies verified forward information. The existing study reports 0.526 with the rules and 1.190 with mismatched hints. This motivates a robustness test with unreliable context. We propose a paired study of confidence-gated effects against existing four rules. The primary question is whether the change improves relative MASE on unseen groups.

## Methods

Develop on the original development sources. Reserve fresh sources for confirmation. Evaluate clean and corrupted hints separately at matched seeds. The proposed search varies gate threshold over 0.25, 0.5, 0.75. We select the best mean development gain, resolving ties by the listed order. Each data source contributes equally to the exploratory estimate.

Divide each absolute error by the in-sample seasonal naive scale. Use the same group normalisation as the original replay before averaging within a source.

## Planned results

| Comparison | Independent groups | Reference | Candidate | Signed gain | Interval |
| --- | --- | --- | --- | --- | --- |
| relative MASE | pending | pending | pending | pending | pending |

Figure 1 will show the held-out paired gain with a zero reference line. Report the study-specific checks alongside the [replay report](REMOTE.md). Keep synthetic controls separate from measured evidence.

## Limitations

The hints are derived from future outcomes. A gain measures hint use. It cannot establish that these hints are obtainable at deployment. The development search adds selection uncertainty. The group bootstrap conditions on the already selected setting. Report how many groups were available and whether confirmation used genuinely fresh data.

## Reference

[GIFT-Eval-CTX](https://arxiv.org/abs/2610.17794)

## When to ignore a hint

The 32-unit gate reduced relative MASE from 1.181 to 0.859 with mismatched effects. It still lost to the history forecast (0.842). With correct future-derived effects, gating increased error from 0.522 to 0.654. These are retrospective hint-use diagnostics on 3266 previously studied windows. The gate accepted 47.6% of mismatches and 65.8% of correct hints.

Evaluate several corruption draws and a loss-weighted gate on fresh sources. Require improvement over both constant choices in the worst condition.

![Paired study](../docs/figures/reliability.png)

## Failure analysis across ten hint permutations

Weighting the gate by the cost of a wrong choice cut clean relative error from 0.654 to 0.582. With shuffled hints it increased mean error from 0.873 to 0.908. Ignoring effects scored 0.842 in the corrupted arm. Neither learned policy cleared both controls. These effects use the true future.

A larger penalty for ignoring useful effects increased exposure to bad ones. Evaluate a threshold chosen on a development-only quality mixture and a separate test corpus.
