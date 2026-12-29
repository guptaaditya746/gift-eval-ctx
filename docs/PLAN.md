# First reproducible run

[Project page](https://huggingface.co/spaces/Salesforce/GIFT-Eval-CTX) · [Technical reference](https://huggingface.co/datasets/Salesforce/GiftEvalCTX)

## 1. Prepare inputs

Pin the dataset revision. Store series IDs, cutoffs, horizons and the timestamp of each context item. The effects are made from the real future (dataset card), so no input check can turn this into a real forecast. State it with every result.

## 2. Establish the reference

Run seasonal naive and history-only forecasts on identical windows. Report paired MASE by dataset and horizon and use the benchmark aggregation for leaderboard comparisons.

## 3. Test one change

Compare history only, the original context and context shuffled within a dataset and horizon. Keep model and decoding fixed. Require lower MASE than both controls on unseen series with paired intervals by series. Freeze the split and decision rule before inspecting final scores.

## 4. Report

Record the commit, upstream versions, seeds, hardware, runtime, paired measurements and failure cases in [results](../results/README.md). Link each completed experiment from the [ideas log](ideas-log.md).

## 5. Follow-up: can plain rules use the effects? (fixed on 29 December 2026, before the final check)

- **Method:** start from the average of the standard history-only models that the dataset provides. Write the effects into it with four rules. No AI model reads the effects.
- **Settings:** chosen on 10 of 20 data sources (`results/rules_chosen.json`), one rule after the other. The other 10 sources are scored once.
- **It counts only if** on the untouched sources the rules are better than **both** controls, each with a 95% interval below zero:
  the same forecast without effects, and the same rules with the effects of a different example.
- **Only described, no claim fixed in advance:** the comparison with the published language models.
- Intervals draw whole data sources, not single examples.
