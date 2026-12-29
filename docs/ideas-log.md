# Ideas log (GIFT-Eval-CTX)

## To try

The repo already rebuilt the official score and showed that four rules give 0.526 on ten sources. Two facts change the next step. First, the benchmark paper has its own rule baseline, "Moirai-2 + Rules", with 0.608 on all data ([paper](https://arxiv.org/html/2610.17794)). Our number is on half the sources and another start forecast, so the two cannot be compared yet. Second, our start forecast (`tsfm_average_forecast`) is the mean of Chronos-2 and Toto-2 (checked on the data files). The paper used that same mean to decide where to label local effects. This may help rules that start from it. Also remember: the effects come from the real future, so no result here is real forecasting. The ten "untouched" sources are now used; new choices must be made on the development sources, and later scores on the other ten are not fresh.

### 1. A fair, complete leaderboard entry for the rules (size: medium, CPU, 6–8 hours)
**Why:** This finishes the real benchmark task: all 10,000 examples, the official metric and the official file format. It also answers "are your rules better than the authors' rules?".
**Plan:**
1. Run the frozen rules on three start forecasts: Moirai-2, Chronos-2 + Toto-2 mean, and TimesFM-3. Report all 10,000, short/medium/long, and dev/other sources separately.
2. Rebuild the paper's three rules as a baseline and check that Moirai-2 gives about 0.608.
3. Improve rules on development sources only, with leave-one-source-out:
   1. Mean shift: the paper holds the new level after the interval. Our code changes only the interval. In the data, 238 of 1,225 mean shifts end before the horizon, so this matters. Check which is right on development sources.
   2. Use the macro trend, repeated peaks, and phase or period changes (now ignored).
   3. Learn the peak shape from the history instead of a sine.
   4. Break down error by effect family, inside and outside the labelled intervals.
4. Write `eval/<id>/` with the Parquet and `config.json`. The owner decides about submitting.
**Decision:** New rules minus paper rules, both on Moirai-2, on all data, 95% interval over whole sources below zero. Say clearly which part was tuned on which sources. No seeds (no randomness).
**Chart:** Waterfall: Moirai-2, then each rule added, up to the final score.
**Interview angle:** Fair baselines and ablation studies.
**Sources:** [paper](https://arxiv.org/html/2610.17794), [dataset card and submission format](https://huggingface.co/datasets/Salesforce/GiftEvalCTX), [code](https://github.com/SalesforceAIResearch/gift-eval-ctx)

### 2. Teach a time series model to read the effects (size: large, GPU, 10–20 hours)
**Why:** Rules ignore some effect types and draw fixed shapes. The paper names context-aware time series models as future work. Chronos-2 (120M parameters) accepts known future covariates, and its code has LoRA fine-tuning.
**Plan:**
1. Encode effects as future covariate channels: level range, shift level, peak template, event flags.
2. Make training pairs: write a deterministic extractor that derives similar effects from the future of *training* windows.
   1. Use only data from before the benchmark's test windows. Do not train on any CTX target.
   2. Chronos-2 may have seen parts of GIFT-Eval in pretraining, so report that as a limit.
3. Baseline first: covariates with no training. Then LoRA.
4. Add random effect dropping in training, so the model also works without hints.
   1. Ablations: flags only, values only, wrong effects.
**Decision:** Fine-tuned minus rules on the same base, all data and the ten other sources, 3 seeds, interval over sources below zero and larger than the seed spread. Also it must beat its own wrong-effect control.
**Chart:** Score per effect family: no hints, rules, LoRA.
**Interview angle:** LoRA, covariates, and building labels without leakage.
**Sources:** [Chronos-2](https://huggingface.co/amazon/chronos-2), [fit code](https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/src/chronos/chronos2/pipeline.py), [GIFT-Eval data](https://huggingface.co/datasets/Salesforce/GiftEval), [DoubleCast](https://arxiv.org/html/2603.12451), [C2LoRA-TS](https://arxiv.org/abs/2611.34206)

### 3. A local open LLM that edits the forecast with code (size: large, GPU, 10 hours)
**Why:** The best published entries are large closed LLMs and agents. The repo ran no model of its own. A local agent shows whether the gain needs a frontier model.
**Plan:**
1. Choose an open-weight model that fits in 40 GB and record its version.
2. Give it effects, a history summary and the start forecast. It writes a short function; run it in a sandbox with limits.
3. Check the output (length, range, finite). Fall back to the rules if it fails.
   1. Compare: direct number output, code output, code with one repair turn.
   2. Tune prompts on development sources only. Log time per example, because 10,000 examples may not fit in one session.
**Decision:** Agent minus rules on a fixed stratified sample (for example 2,000 examples), then all data if time allows. 3 sampling seeds, interval over sources below zero. Report the failure rate.
**Chart:** Score against seconds per example: rules, local agent, published entries (no timing for those).
**Interview angle:** Tool-using agents, output validation and cost trade-offs.
**Sources:** [paper](https://arxiv.org/html/2610.17794), [official runner](https://github.com/SalesforceAIResearch/gift-eval-ctx)

### 4. When should a method distrust a hint? (size: medium, CPU, 8 hours)
**Why:** With wrong effects the rules score 1.19, worse than naive. The first gate did not beat both simple choices. Its test used only fully swapped hints, which are very unlike real mistakes.
**Plan:**
1. Make graded errors: wrong timing, wrong height, wrong sign, missing effect, invented effect.
2. Replace the yes/no gate with a strength per effect (0 to 1), predicted from history, forecast and hint.
   1. Use the past reliability of a hint source as a feature.
   2. Choose thresholds on a development-only mix of good and bad hints.
   3. Compare with a simple shrink factor per error level.
**Decision:** On the ten non-development sources (already seen, so say that), the gate must have a lower worst-condition error than both "always apply" and "never apply", with at most a small loss (fixed in advance, e.g. 0.03) on clean hints. 5 seeds, interval over sources.
**Chart:** Score against corruption level, one line per policy.
**Interview angle:** Robustness, selective prediction, distribution shift.
**Sources:** [paper](https://arxiv.org/html/2610.17794)

### 5. From plain text to effects to forecast (size: large, GPU, 8 hours)
**Why:** Real users write sentences, not JSON effects. The paper treats text understanding as a separate earlier step. This idea measures how much is lost there.
**Plan:**
1. Turn a set of effects into short notes (templates plus LLM rewrites), including vague and irrelevant sentences.
2. A local model extracts the effects as strict JSON. Then run the frozen rules.
   1. Report extraction errors (event found, timing, size) separately from forecast error.
   2. Compare a regex parser, a prompted model, and a small fine-tuned model.
**Decision:** On held-out sources and unseen wording, text pipeline minus history-only must be below zero (interval over sources). Report the gap to perfect effects. 3 seeds for the fine-tune.
**Chart:** Score bars: perfect effects, extracted effects, no effects, by wording difficulty.
**Interview angle:** Structured extraction and error propagation in a pipeline.
**Sources:** [paper](https://arxiv.org/html/2610.17794), [blog](https://www.salesforce.com/blog/gift-eval-ctx/)

### 6. History-only baselines and ensembles (size: medium, GPU, 6 hours)
**Why:** Every method starts from a history-only forecast, and the repo never ran a forecasting model itself. It takes the forecasts that the dataset provides. Running them teaches the core of GIFT-Eval.
**Plan:**
1. Run Chronos-2 and Toto-2 (open weights) on the CTX histories and reproduce the published scores.
2. Learn ensemble weights per frequency on development sources.
   1. Add seasonal naive and a small linear model as members.
   2. Feed the best ensemble into the rules from idea 1.
**Decision:** Ensemble minus the best single model on the other sources, interval over sources below zero. Reproduced scores within 0.01 of the published ones, or explain the gap.
**Chart:** Heatmap of model score by frequency and horizon.
**Interview angle:** Time series foundation models, MASE and ensembling.
**Sources:** [Chronos-2](https://huggingface.co/amazon/chronos-2), [Toto 2.0](https://arxiv.org/html/2605.20119v1), [dataset](https://huggingface.co/datasets/Salesforce/GiftEvalCTX)

## Tried: worked

| Idea | Result | Note |
|---|---|---|
| Rebuild the official scoring | All 24 leaderboard entries match | `scoring.py` |
| Write the effects into a standard forecast with rules (a simple version of idea 2) | 0.844 to 0.526 on ten untouched sources, difference −0.318 [−0.521, −0.183] | [rules.json](../results/rules.json) |
| Control for idea 1: effects of another example | 1.190, worse than naive | The content of the effects matters. Shows also why idea 3, ignoring bad advice, is needed |
| To try 1, "A fair, complete leaderboard entry for the rules", steps 1 and 4 (29 Dec 2026) | All 10,000 examples, official metric and Space code: 0.544 (Moirai-2 start: 0.782 to 0.544, −0.238 [−0.347, −0.164]; wrong hints 1.070). Paper's Moirai-2 + Rules: 0.608. Rank 5 of 26 | Strengths frozen, tuned on 10 of the 20 sources; no interval against the paper (no per-example results). Steps 2 and 3 not done. [leaderboard_entry.json](../results/leaderboard_entry.json) |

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
