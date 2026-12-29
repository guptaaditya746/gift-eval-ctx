# Interview prep: GIFT-Eval-CTX

How to use this page: answer each question out loud in under 90 seconds, then open the model answer. Interviewers ask "why?" next, so practise that too.

> **Read this first.** In this benchmark the hints are made **from the real future**. So every number here measures how well a method *uses* correct information. It is **not** real forecasting, nobody would have these hints in practice, and it is not a leaderboard submission. The published language-model scores come from other teams; I ran none of those models. The gate study is a diagnostic on windows the main study had already used.

[Back to the README](../README.md) · [Learning notes](../NOTES.md) · [Plan](PLAN.md)

## Whole project in one picture

```mermaid
flowchart LR
    A["Data<br/>GIFT-Eval-CTX:<br/>history + hints made<br/>from the real future"] --> B["Split by source<br/>10 sources to choose settings<br/>10 untouched sources"]
    B --> C["Method<br/>average of standard forecasts<br/>+ 4 plain rules<br/>no AI model reads the hints"]
    C --> D["Evaluation<br/>relative MASE, lower is better<br/>3267 windows, scored once<br/>intervals over whole sources"]
    D --> E["Result<br/>0.844 to 0.526<br/>wrong hints: 1.190<br/>best language model: 0.378"]
    E --> F["Follow-up<br/>learned gate: 0.654 with good hints,<br/>0.873 with wrong hints<br/>beat neither simple choice"]
    F --> G["Lesson<br/>rules are a strong baseline,<br/>not the winner; trusting every<br/>hint is dangerous"]
```

## 60-second pitch

> GIFT-Eval-CTX is a forecasting benchmark where each forecast gets hints about the future, like "a peak of this height inside this time window". Published results show language models use these hints well. I asked a simpler question: can four plain rules do it too? I chose the rule strengths on ten data sources, wrote down the success rule, and then scored ten untouched sources once. The rules cut the error of a standard forecast from 0.844 to 0.526, and the interval of that gain stays below zero. With hints from another example, the same rules scored 1.190, worse than the naive forecast, so the content of the hint matters. The best language model is still clearly better at 0.378. Two honest limits: the hints come from the real future, so this measures hint use, not forecasting; and a learned gate that should skip bad hints beat neither simple choice. The lesson: build a cheap, honest baseline first.

(About 150 words. Practise it, then use your own words.)

## Likely interview questions

1. Isn't it cheating to use hints made from the future?
   > *your answer*

   <details><summary>Model answer</summary>

   In a normal project this would be data leakage, a serious mistake. Here it is the point of the benchmark: it asks "if the information is correct, can the method use it?" So I never say "my model forecasts better". I say "my rules use correct hints well": 0.844 to 0.526 on ten untouched sources. The README states this limit at the top, before any result.

   </details>

2. What is relative MASE, and why use a geometric mean over groups?
   > *your answer*

   <details><summary>Model answer</summary>

   MASE divides the forecast error by the typical step from one season to the next in the history. That makes electricity and road traffic comparable. Then each group (dataset and forecast length) is divided by the seasonal naive forecast, so 1.0 means "as good as repeating the last season" and 0.526 means about half of that error. The geometric mean over groups stops one group with huge errors from deciding everything. I rewrote the benchmark's own scoring so my numbers are on the same scale as the published ones.

   </details>

3. How do you know the rule strengths are not just tuned to the test data?
   > *your answer*

   <details><summary>Model answer</summary>

   I split the 20 sources with a hash, not by hand. I chose the strengths on 10 development sources, one rule after another, and saved them to `rules_chosen.json` before the final check: shift 1, bump 0.75, stretch 0.25, season scaling 0. I also wrote the success rule down in advance. Only then did I score the 10 untouched sources, once. If I had looked at the test sources while choosing, the 0.526 would be too optimistic.

   </details>

4. Why does the bootstrap draw whole data sources, not single windows?
   > *your answer*

   <details><summary>Model answer</summary>

   Windows from one source look alike, for example hourly and daily data from the same transformer. If I resample single windows, I pretend I have 3267 independent cases, and the interval becomes too narrow. Drawing whole sources treats the 10 sources as the real unit. That is why the intervals are wide: the rules score 0.526 with a 95% interval of 0.345 to 0.675. Wide but honest is better than narrow and wrong.

   </details>

5. Why compare the rules to the same forecast without hints, in pairs, instead of comparing two separate scores?
   > *your answer*

   <details><summary>Model answer</summary>

   Some sources are simply harder for every method. If I resample the difference on the same sources, that shared difficulty cancels out. The paired difference, rules minus no hints, is −0.318 with an interval of −0.521 to −0.183. The two separate intervals (0.345 to 0.675 and 0.767 to 0.906) do not show that as clearly. Paired tests answer the real question: does the change help on the same cases?

   </details>

6. What is the "wrong hints" control and why do you need it?
   > *your answer*

   <details><summary>Model answer</summary>

   I gave the same rules the hints of a different example from the same dataset and length. If the rules only helped because "any change to the forecast helps", wrong hints would help too. Instead the score went to 1.190, worse than naive (1.0). The rules beat this control by −0.664 [−1.010, −0.364]. So the content of the hint is what helps. It also shows a danger: the rules trust every hint blindly.

   </details>

7. The rules lost to the best language model. Why report it, and is the comparison fair?
   > *your answer*

   <details><summary>Model answer</summary>

   It is the honest result: the best published entry scored 0.378, and its gap to the rules, +0.148 [+0.078, +0.230], is clearly above zero. Four published entries with hints beat the rules, all with intervals above zero. The comparison is also not fully fair in my favour: my rules start from the dataset's average of standard forecasts, while the language models start from history alone. And the rules ignore trends, repeated peaks and period changes, which a language model can read. So the rules are a strong, cheap baseline, not the winner.

   </details>

8. Which rule is safe without any tuning, and how much does it give?
   > *your answer*

   <details><summary>Model answer</summary>

   Cutting the forecast to the named range. The truth always lies inside that range, so moving a point outside it to the edge can only bring it closer to the truth. Alone it took the average forecast from 0.844 to 0.807, with no setting to choose. The other rules move the forecast toward the named level or draw a peak, and those need a strength.

   </details>

9. Real hints can be wrong. What did you try, and did it work?
   > *your answer*

   <details><summary>Model answer</summary>

   I trained a small gate: a neural network that sees the history, the base forecast and the forecast after the hint, and decides whether to apply the hint. It never sees the truth at prediction time. It did not work well enough. With correct hints it scored 0.654, worse than "always apply" (0.522); that gap has an interval of +0.050 to +0.225, so the gate clearly hurt. With wrong hints it scored 0.873 averaged over 10 shuffles, worse than "history only" (0.842). It lands in the middle, so it beats neither simple choice.

   </details>

10. Why did the gate fail?
    > *your answer*

    <details><summary>Model answer</summary>

    It cannot tell good hints from bad ones well. In the first shuffle it accepted 66% of correct hints but also 48% of wrong ones, which is not much better than a coin. Its inputs only describe how much the hint changes the forecast, and a wrong hint from the same dataset looks similar. A gate weighted by the cost of each mistake moved the trade-off, not the quality: 0.582 with correct hints but 0.908 with wrong ones. Also, in all 10 shuffles both gates stayed above "history only" (0.842).

    </details>

11. The gate study scores "always apply" at 0.522, but the main study says 0.526. Why the difference?
    > *your answer*

    <details><summary>Model answer</summary>

    The windows are slightly different. To make a wrong hint, I swap hints inside a group, and a group with one window has nobody to swap with. So the gate study dropped single-window groups: 3266 windows from 9 sources instead of 3267 from 10. Small changes in the set of cases change the score, so I only compare numbers measured on the same windows. This is also why I call the gate study a diagnostic: those windows were already used in the main study.

    </details>

12. When would you pick the rules over a language model in production?
    > *your answer*

    <details><summary>Model answer</summary>

    When cost, speed or explanation matter more than the last bit of accuracy. The rules need no model training and run on one CPU process; I can show why every point moved. If accuracy is all that matters and the hints are reliable, the best language model wins here (0.378 versus 0.526). If the hints may be wrong, neither should be trusted blindly: my rules went to 1.190 with wrong hints.

    </details>

13. What would you do next, and what would change your mind?
    > *your answer*

    <details><summary>Model answer</summary>

    Pick the gate threshold on a development-only mix of good and bad hints, then test it once on separate sources. I would keep the success rule strict: beat both "always apply" and "history only" in the worst condition. If a gate cannot do that on fresh sources, I would conclude that these features cannot judge hint quality and stop tuning it. I would also add the missing hint types (trend, repeated peaks) to the rules to see how much of the 0.148 gap to the best language model they close.

    </details>

## Bugs to find

These bugs were **planted for practice**. The real code in `src/` and `scripts/` does not have them.

**Bug 1. The interval that is too sure.** (adapted from `src/gift_eval_ctx/scoring.py`)

```python
def bootstrap(scores, draws=2000, seed=0):
    """Scores for many random draws of whole sources."""
    logs = np.log(relative(scores))
    names = logs.index.get_level_values("dataset")      # e.g. "ett1/H", "ett1/D"
    sums, sizes = logs.groupby(names).sum(), logs.groupby(names).size().to_numpy()
    picks = np.random.default_rng(seed).integers(0, len(sums), (draws, len(sums)))
    return np.exp(sums.to_numpy()[picks].sum(1) / sizes[picks].sum(1)[:, None])
```

Hint: what counts as one independent unit here?

<details><summary>Answer</summary>

`ett1/H` and `ett1/D` are the same source at two frequencies, but here they are drawn as two independent units. The interval becomes too narrow. The real code cuts the name at the slash: `.str.split("/").str[0]`, so one source is one unit.

</details>

**Bug 2. The control that is partly not a control.** (adapted from `scripts/rules_study.py`)

```python
rng = np.random.default_rng(0)
other = np.arange(len(data))                  # whose hints each window gets
for rows in data.groupby(["dataset", "term"]).indices.values():
    other[rows] = rng.permutation(rows)       # give each window another window's hints
```

Hint: can a random permutation leave something where it was?

<details><summary>Answer</summary>

A random permutation can map a window to itself, so some windows keep their own, correct hint. The "wrong hints" score then looks better than it should, and the control is weaker. The real code shuffles and then shifts by one (`other[order] = np.roll(order, 1)`), so no window keeps its own hint.

</details>

**Bug 3. The gate that peeks.** (adapted from `scripts/reliability.py`)

```python
def features(history, base, candidate, truth):
    scale = max(np.nanstd(history), 1e-6)
    delta = np.abs(candidate - base) / scale
    return [np.nanmean(delta), np.nanmax(delta),
            np.nanstd(candidate) / scale, np.nanstd(base) / scale,
            np.nanmean(np.abs(candidate - truth)) / scale]
```

Hint: which of these would you have at prediction time?

<details><summary>Answer</summary>

The last feature uses `truth`, the real future. That is leakage: the gate would learn to read the answer and look perfect in the test, then fail in use. The truth may only be used for the training label, never as an input. The real `features()` uses only the history, the base forecast, the forecast after the hint and the hint itself.

</details>

**Bug 4. The peak that ends one step early.** (adapted from `src/gift_eval_ctx/rules.py`)

```python
def span(effect, horizon):
    """Steps covered by an effect. The hint's "end" step is part of the effect."""
    return max(int(effect["start"]), 0), min(int(effect["end"]), horizon)

y[a:b] += strength * shape * (level - y[a:b])   # a, b = span(effect, len(y))
```

Hint: Python slices exclude the stop index.

<details><summary>Answer</summary>

The effect includes its end step, but `y[a:b]` stops before `b`. So the last step of every peak or level shift is never moved. It is an off-by-one window. The real code uses `int(effect["end"]) + 1`.

</details>

## CV bullet points

- Showed that four transparent rules cut the error of a standard forecast from 0.844 to 0.526 (relative MASE) on 10 untouched GIFT-Eval-CTX sources when correct hints from the real future are given; a hint-use study, not a leaderboard score.
- Used a success rule written before the final check, a wrong-hint control (1.190, worse than naive) and paired intervals over whole data sources (gain −0.318 [−0.521, −0.183]); reported that the best published language model is still better (0.378).
- Tested a learned gate for unreliable hints on 3266 already-seen windows (diagnostic): it scored 0.654 with correct hints and 0.873 with wrong ones, beating neither "always apply" (0.522) nor "history only" (0.842), and reported this as a negative result.

## Be ready for these follow-ups

- *"Is 0.526 good?"* It is good for cheap rules: a 37.7% lower error than the same forecast without hints, on sources never used for a choice. But four published language-model entries are better, the best at 0.378. And it only measures hint use, because the hints come from the real future.
- *"What was your part?"* Say openly that you worked with an AI assistant. Then explain one decision: "I split by source with a hash and froze the strengths before the final check, because otherwise the test score would be tuned to the test."
- *"Why not just use the best language model?"* If its cost and speed are fine and the hints are reliable, do. The rules need no training and explain every change; both follow wrong hints into large errors.
- *"What would you do differently?"* Build the wrong-hint test into the design from day one, and keep fresh sources aside for the gate study instead of reusing the main test windows.

## Where every number comes from

All files are in `results/`. "Derived" means computed from the listed values.

| Number | Meaning | Source |
|---|---|---|
| 10 (untouched sources) | Sources scored once | `rules.json -> sources` (length) |
| 10 (development sources) | Sources used to choose strengths | `rules_chosen.json -> development_sources` (length) |
| 20 | All sources | Derived: 10 + 10 |
| 3267 | Windows on the untouched sources | `rules.json -> examples` |
| 0.526 | Rules + hints | `rules.json -> score -> rules -> value` (0.5258) |
| 0.345 to 0.675 | Its 95% interval | `rules.json -> score -> rules -> ci95` |
| 0.844 | Same forecast without hints | `rules.json -> score -> average -> value` (0.8436) |
| 0.767 to 0.906 | Its 95% interval | `rules.json -> score -> average -> ci95` |
| 0.807 | Without hints, only cut to range | `rules.json -> score -> average_cut -> value` |
| 1.190 | Rules with wrong hints | `rules.json -> score -> rules_wrong_effects -> value` (1.1895) |
| 1.0 | Seasonal naive forecast | `rules.json -> score -> seasonal_naive -> value` |
| 0.378 | Best published language model with hints | `rules.json -> score -> gpt_6_3_astra_hist_macro_micro -> value` (0.3781) |
| −0.318 [−0.521, −0.183] | Rules minus no hints | `rules.json -> rules_minus -> average` |
| −0.664 [−1.010, −0.364] | Rules minus wrong hints | `rules.json -> rules_minus -> rules_wrong_effects` (−0.6637 [−1.0099, −0.3636]) |
| +0.148 [+0.078, +0.230] | Rules minus best language model | `rules.json -> rules_minus -> gpt_6_3_astra_hist_macro_micro` |
| 0.148 | Same gap, in question 13 | as above |
| Four entries beat the rules | Published entries with a lower score than 0.526, all with intervals above zero | Count of `rules.json -> score` values below `rules`; `rules_minus` of `gpt_6_3_astra…`, `gpt_6_1_sol…`, `claude_opus_5_5_hist_macro_micro`, `moirai_agent_hist_macro_micro` |
| 37.7% | Lower error than without hints | Derived: 0.3177 / 0.8436 from `rules.json` |
| 1, 0.75, 0.25, 0 | Chosen strengths: shift, bump, stretch, season | `rules_chosen.json -> chosen` |
| 6730 | Gate training windows | `reliability.json -> train` |
| 3266 | Gate test windows | `reliability.json -> held` |
| 9 | Sources in the gate test | `reliability.json -> conditions -> clean -> by_source` (count of keys) |
| 0.522 | Always apply, correct hints | `reliability.json -> conditions -> clean -> scores -> always` (0.5218) |
| 0.842 | History only | `reliability.json -> conditions -> clean -> scores -> history` (0.8417) |
| 0.654 | Gate, correct hints | `reliability.json -> conditions -> clean -> scores -> gate32` (0.6538) |
| +0.050 to +0.225 | Gate minus always apply, correct hints | `reliability.json -> conditions -> clean -> paired_gate32_minus_always` |
| 66%, 48% | Share of hints the gate accepted, correct / wrong (first shuffle) | `reliability.json -> conditions -> clean -> accept` (0.6577), `wrong -> accept` (0.4761) |
| 10 (shuffles) | Wrong-hint shuffles in the repeat study | `repeated.json -> mismatched` (length) |
| 0.873 | Gate, wrong hints, mean of 10 shuffles | `repeated.json -> mean_wrong -> binary` (0.8732) |
| 0.582 | Cost-weighted gate, correct hints | `repeated.json -> clean -> cost` (0.5823) |
| 0.908 | Cost-weighted gate, wrong hints, mean | `repeated.json -> mean_wrong -> cost` (0.9080) |
| "in all 10 shuffles above 0.842" | Smallest gate scores over the shuffles: 0.858 (gate), 0.885 (cost) | `repeated.json -> mismatched[*] -> binary`, `-> cost` (minimum) |
