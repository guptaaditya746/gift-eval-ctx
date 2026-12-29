# GIFT-Eval-CTX: what is a hint about the future worth?

**Interview prep:** [60-second pitch, questions, bugs to find and CV bullets](docs/interview.md)

[Research guide](research/README.md) · [Paper draft](research/manuscript.md) · [Remote runs](research/REMOTE.md)

**Question.** A forecast gets a hint, for example "a peak of this height between step 22 and step 33". Do you need a large language model to use it, or are simple rules enough?

**Answer so far.** Four simple rules cut the error of standard forecasts by more than a third. They beat some language models that read the same hints, but not the best ones.

![Scores on untouched sources](docs/figures/scores.png)

**Status** · Main study done on 10 untouched sources. A follow-up gate study is a diagnostic only (see the end).

> **Read this first.** In this benchmark, the hints are made **from the real future**. So this measures how well a method *uses* correct information. It is not real forecasting, and nobody would have these hints in practice.

## One example

![One example before and after](docs/figures/example.png)

The history cannot show that a peak is coming, so the normal forecast (left) misses it. The hint says: an upward deviation from step 22 to 33 with a known height, then a lower level from step 41. The rules draw both into the forecast (right). The average error falls from 0.206 to 0.139. The rounded shape is still wrong: the hint does not say that the peak comes at the very start.

## How it works

```mermaid
flowchart LR
    H["History"] --> B["Average of standard<br/>forecast models"]
    B --> S["Move to the<br/>new level"]
    S --> P["Draw peaks<br/>and troughs"]
    P --> T["Stretch a little<br/>to the named range"]
    T --> C["Cut to the<br/>named range"]
    E["Effects<br/>(hints)"] --> S & P & T & C
```

| Rule | Strength, chosen on 10 development sources |
|---|---|
| Move an interval to its new level | 100% |
| Draw a single peak or trough | 75% |
| Stretch the forecast to the named range | 25% |
| Cut everything outside the range | always. The truth lies inside the range, so this can never hurt |
| Scale the seasonal cycles | tried, did not help, switched off |

## Results

Error relative to the seasonal naive forecast, lower is better. **Ten data sources that were never used for any choice, scored once.**

| Forecast | Score | 95% interval | Rules minus this |
|---|--:|---|---|
| **Rules + effects** | **0.526** | 0.345 to 0.675 | |
| Same forecast without effects | 0.844 | 0.767 to 0.906 | **−0.318** [−0.521, −0.183] |
| Same rules, effects of another example | 1.190 | 1.014 to 1.404 | **−0.664** [−1.010, −0.364] |
| Best published language model with effects | 0.378 | 0.246 to 0.490 | +0.148 [+0.078, +0.230] |

- The success rule was [written down before the final check](docs/PLAN.md): better than both controls. **It is met.**
- With wrong hints the rules are worse than the naive forecast. They trust every hint, which is dangerous in practice.
- The published scores come from the benchmark's authors and other teams. We ran none of those models. Our scoring gives the same number as the official leaderboard for all 24 entries.

## Full benchmark: all 10,000 examples (new)

The same frozen rules, scored on **every** example with the official metric and the official leaderboard code: **0.544** relative MASE (Moirai-2 start: 0.782 alone, 0.544 with the rules, difference −0.238 [−0.347, −0.164]; wrong hints 1.070). That would place **5th of 26** on the public board, behind four language-model entries (best 0.409), and below the paper's own "Moirai-2 + Rules" (0.608, read from the paper; it publishes no per-example results, so there is no interval for that gap).

![Rules on all 10,000 examples, and the leaderboard with our entries](docs/figures/leaderboard_entry.png)

> **Limits.** The rule strengths were tuned on 10 of these 20 sources, so this is not a clean held-out entry. The hints come from the real future, so this measures hint use, not forecasting. Nothing was submitted. [Numbers](results/leaderboard_entry.json) · [How to rerun](docs/experiment-log.md)

## Run it

```bash
pip install -e ".[study]"
python -m unittest discover -s tests -v                       # no data needed
python scripts/demo.py                                        # tiny made-up example
hf download Salesforce/GiftEvalCTX --repo-type dataset --revision 3e687c3ef9d6e77a4bc53dff7e9b848931ec5119 --local-dir ../GiftEvalCTX
python scripts/rules_study.py --data ../GiftEvalCTX           # choose the strengths, about 10 seconds
python scripts/rules_study.py --data ../GiftEvalCTX --final   # the final check
python scripts/plot.py --data ../GiftEvalCTX
```

No GPU is needed. The data is about 250 MB.

[Plan and rules](docs/PLAN.md) · [Ideas log](docs/ideas-log.md) · [Learning and interview notes](NOTES.md) · [Results](results/README.md) · [Sources](NOTICE.md)

## Follow-up: can a gate learn when to ignore a hint?

Real hints can be wrong. So the follow-up trains a small gate that decides, per example, whether to use the hint or fall back to the history-only forecast. It is tested with correct hints and with hints taken from another example (wrong hints).

![Always applying hints versus a learned gate, with correct and wrong hints](docs/figures/reliability.png)

| Policy | Correct hints | Wrong hints (mean of 10 shuffles) |
|---|--:|--:|
| History only, ignore every hint | 0.842 | 0.842 |
| Always apply the hint | **0.522** | 1.216 |
| Learned gate | 0.654 | 0.873 |
| Gate that weighs the cost of each mistake | 0.582 | 0.908 |

Relative MASE, lower is better. **Neither gate beat both simple choices.** With correct hints, "always apply" is best. With wrong hints, "history only" is best. The gate lands in between. In the first shuffle it accepted 66% of correct hints but also 48% of wrong ones.

The chart shows the first shuffle of wrong hints; the table averages all 10. These 3,266 test windows from 9 sources had already been used in the main study, so this is a diagnostic, not a fresh test. The hints still come from the real future. [Gate numbers](results/reliability.json) · [Shuffle numbers](results/repeated.json) · [How to rerun](docs/experiment-log.md) · [Cluster guide](docs/slurm-guide.md)

**Next:** pick the gate threshold on a development-only mix of good and bad hints, then test it once on a separate set of sources ([next steps](docs/next-steps.md)).

## Open work

- **Question for the owner:** two entries are written in the official leaderboard format and scored with the official code, but not submitted. Submit one? If yes, the entry text must say "rule strengths tuned on 10 of the 20 sources".
- Rebuild the paper's own rules and compare on the same examples with an interval (To-try idea 1, step 2).
