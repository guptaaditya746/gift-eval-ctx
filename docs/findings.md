# Findings

## When to ignore a hint

The 32-unit gate reduced relative MASE from 1.181 to 0.859 with mismatched effects. It still lost to the history forecast (0.842). With correct future-derived effects, gating increased error from 0.522 to 0.654. These are retrospective hint-use diagnostics on 3266 previously studied windows. The gate accepted 47.6% of mismatches and 65.8% of correct hints.

## Failure analysis across ten hint permutations

Weighting the gate by the cost of a wrong choice cut clean relative error from 0.654 to 0.582. With shuffled hints it increased mean error from 0.873 to 0.908. Ignoring effects scored 0.842 in the corrupted arm. Neither learned policy cleared both controls. These effects use the true future.

## The frozen rules on the whole benchmark (a leaderboard-comparable number)

![Rules on all data, by horizon, and the leaderboard with our entries](figures/leaderboard_entry.png)

```mermaid
flowchart LR
    D["GiftEvalCTX<br/>10,000 examples"] --> S["Start forecast<br/>shipped in the data"]
    S --> R["Four rules<br/>strengths frozen"]
    E["Effects<br/>(from the real future)"] --> R
    R --> M["Official MASE<br/>(ported, checked on 24 entries)"]
    M --> L["Official aggregation<br/>geometric mean of 78 groups"]
    L --> F["eval/id/ files<br/>scored by the official Space code"]
```

**Result.** On all 10,000 examples the frozen rules score **0.544** (relative MASE, lower is better), with every start forecast between 0.544 and 0.555. Starting from Moirai-2 they go from 0.782 to 0.544, difference −0.238 [−0.347, −0.164]. With wrong hints the same rules score 1.070, worse than naive. Both controls are beaten with intervals below zero for all five starts, so the rule fixed in advance is met.

| Start = Moirai-2 | Short | Medium | Long | All |
|---|--:|--:|--:|--:|
| No hints | 0.740 | 0.798 | 0.852 | 0.782 |
| Only cut to range | 0.677 | 0.783 | 0.848 | 0.744 |
| **Our frozen rules** | **0.457** | **0.665** | **0.620** | **0.544** |
| Same rules, wrong hints | 1.071 | 1.064 | 1.074 | 1.070 |
| Paper's "Moirai-2 + Rules" (from the paper) | 0.519 | 0.692 | 0.725 | 0.608 |

- **Against the paper's own rules**, on the same Moirai-2 start, ours are lower in every horizon (0.544 against 0.608 overall). But the paper gives no per-example results, so there is no interval, and our strengths were chosen on 10 of these 20 sources. On the 10 other sources alone the rules on Moirai-2 score 0.529.
- **Development and other sources.** Development sources (used to choose the strengths): 0.559 with the Chronos-2 + Toto-2 mean start. Other sources: 0.526. The other sources were already scored once for `rules.json`, so they are not fresh.
- **Place on the leaderboard:** 5th and 6th of 26 entries (24 published plus our two). Four entries that read the hints are better: GPT-6.3 Astra 0.409, GPT-6.1 Sol 0.472, Claude Opus 5.5 0.483, MoiraiAgent 0.497.
- **The start forecast hardly matters** (0.544 to 0.555); the hints do most of the work.
- **Cutting to the range** helps short horizons (0.740 to 0.677) but almost not long ones (0.852 to 0.848).

**Honest limits.** The hints come from the real future, so this measures hint use, not real forecasting. The strengths were tuned on half of this benchmark, which a clean leaderboard entry would not do. The entries are written but not submitted; that is the owner's decision. All numbers: [leaderboard_entry.json](../results/leaderboard_entry.json).
