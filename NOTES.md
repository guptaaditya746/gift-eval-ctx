# Learning and interview notes

## 1. The project in five sentences

1. The benchmark gives a forecast model extra hints about the future, for example the height and time of a peak.
2. Published results show that language models use these hints well.
3. I asked if simple rules can do it too, because rules are cheap, fast and easy to explain.
4. On ten data sources that I never used for a choice, four rules cut the error from 0.84 to 0.53.
5. The best language model is still clearly better (0.38), so the rules are a strong baseline, not the winner.

## 2. The key ideas

### 2a. The score

```mermaid
flowchart LR
    A["Error of<br/>my forecast"] --> D["divide by the usual<br/>step from season to season<br/>= MASE"]
    D --> G["average inside each<br/>dataset and length"]
    G --> R["divide by the<br/>naive forecast"] --> M["geometric mean<br/>over 78 groups"]
```

- 1.0 = as good as repeating the last season. 0.5 = half of that error.
- The division makes electricity and road traffic comparable. The geometric mean stops one group with large errors from deciding everything.

### 2b. The hints come from the future

```mermaid
flowchart LR
    F["Real future"] --> X["Effects: trend, range,<br/>peaks, level shifts"]
    X --> M["Method"]
    F --> S["Score"]
    M --> S
```

In a normal project this is **data leakage**, a serious mistake. Here it is the purpose: the benchmark asks "if the information is right, can the method use it?" So I never say "my model forecasts better". I say "my rules use correct hints well".

### 2c. Cutting to the range can never hurt

If the truth is always between 2 and 8 and my forecast says 10, then 8 is closer to the truth, whatever the truth is. This rule alone brings 0.84 to 0.81, without any setting to choose.

### 2d. The control with wrong hints

![Scores](docs/figures/scores.png)

I gave the same rules the hints of a different example from the same dataset. The score went to 1.19, worse than naive. This shows that the *content* of the hint helps, and not just "some change to the forecast".

## 3. What did not work, and limits

- **Scaling the seasonal cycles** made it slightly worse on the development sources, so it is off.
- **Repeated peaks, and phase or period changes, are ignored.** The rules do not use the trend either. Here a language model has an advantage.
- **The peak shape is a guess.** The hint gives the height and the interval, but not the exact moment.
- **The starting forecast comes with the dataset** (an average of standard models). The language models had to start from the history alone. So the comparison with them is not fully fair.
- **Only ten sources in the final check.** The intervals are wide.

## 4. Practice questions

<details><summary>1. Isn't it cheating to use the future?</summary>

For a real forecast, yes. This benchmark tests something else: how well a method uses correct information. I say this at the top of the README, and I do not claim better forecasts.
</details>

<details><summary>2. How do you know the rules are not just tuned to this data?</summary>

I split the 20 data sources with a hash, chose four numbers on ten of them and wrote down the success rule. Then I scored the other ten once.
</details>

<details><summary>3. Why do you draw whole sources for the interval, not single examples?</summary>

Examples of one source look alike, for example 15-minute and hourly data of the same transformer. If I treat them as independent, the interval becomes too narrow and I am too sure.
</details>

<details><summary>4. When would you choose the rules over a language model?</summary>

When cost, speed or explanation matter more than the last bit of accuracy. The rules handle thousands of examples in seconds on one CPU, and I can show why every point moved. If accuracy is everything, the best language model wins here.
</details>

<details><summary>5. What happens if a hint is wrong?</summary>

The rules follow it blindly and end up worse than the naive forecast (1.19). In production I would first check how reliable a source of hints was in the past, and trust it only that much. That is the next idea in the log.
</details>

## 5. For the CV

- Showed that four transparent rules cut the error of standard time series forecasts by 38% on ten untouched data sources when correct future hints are given (GIFT-Eval-CTX, 10,000 examples).
- Rebuilt the official scoring and matched all 24 leaderboard entries; used a pre-written success rule, a wrong-hint control and intervals over data sources.

*If asked about your part:* say openly that you worked with an AI assistant, then explain one decision and its reason.
