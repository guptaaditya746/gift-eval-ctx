# Reliability of context

**Can a reliability gate avoid harmful hints?**

Proposed follow-up. Execution is pending. [Existing project](../README.md) · [Ideas and prior decisions](../docs/ideas-log.md) · [Learning notes](../NOTES.md)

## Reading and reproduction

The benchmark supplies verified forward information. The existing study reports 0.526 with the rules and 1.190 with mismatched hints. This motivates a robustness test with unreliable context. [Read the reference](https://arxiv.org/abs/2610.17794)

Start with [the existing project entry point](../scripts/rules_study.py). Match its split, preprocessing, scorer and compute budget before changing one factor. Record the upstream revision, dataset version, reported value, reproduced value and difference. If the population or metric differs, report the two estimates separately.

## Comparison

| Choice | Proposed design |
| --- | --- |
| Reference | existing four rules |
| Candidate | confidence-gated effects |
| Outcome | relative MASE (lower is better) |
| Independent unit | data source |
| Development grid | gate threshold · 0.25, 0.5, 0.75 |

Develop on the original development sources. Reserve fresh sources for confirmation. Evaluate clean and corrupted hints separately at matched seeds.

**Source fields.** source, series, cutoff, horizon, effect, history, target and corruption seed. Keep raw data in its authorised environment. Export only paired aggregate scores. Check missingness, duplicate IDs, group sizes, outliers, failed runs and split overlap before fitting. Keep the same cases across settings.

## Interview questions

**How is the endpoint calculated?** Divide each absolute error by the in-sample seasonal naive scale. Use the same group normalisation as the original replay before averaging within a source.

**What could produce a misleading win?** The hints are derived from future outcomes. A gain measures hint use. It cannot establish that these hints are obtainable at deployment.

**Why compare in pairs?** For matched scores A and B, Var(B − A) = Var(A) + Var(B) − 2 Cov(A,B). Shared difficulty can reduce the variance of the difference. Equal group weights answer a different question from pooling all cases.

## Next decision

Check the original study criteria first. Freeze the setting on development scores. Inspect the held-out effect, its interval and the failure cases before accepting a change. Treat this replay as exploratory wherever the project specifies a different scorer, weighting or multiple-testing rule.

[Remote workflow](REMOTE.md) · [Machine-readable grid](study.json) · [Paper draft](manuscript.md)
