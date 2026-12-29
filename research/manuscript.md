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
