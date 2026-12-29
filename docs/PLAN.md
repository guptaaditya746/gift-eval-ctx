# First reproducible run

[Project page](https://huggingface.co/spaces/Salesforce/GIFT-Eval-CTX) · [Technical reference](https://huggingface.co/datasets/Salesforce/GIFT-CTX)

## 1. Prepare inputs

Pin the dataset revision. Store series IDs, cutoffs, horizons and the timestamp of each context item. Verify that every input was available at forecast time.

## 2. Establish the reference

Run seasonal naive and history-only forecasts on identical windows. Report paired MASE by dataset and horizon and use the benchmark aggregation for leaderboard comparisons.

## 3. Test one change

Compare history only, the original context and context shuffled within a dataset and horizon. Keep model and decoding fixed. Require lower MASE than both controls on unseen series with paired intervals by series. Freeze the split and decision rule before inspecting final scores.

## 4. Report

Record the commit, upstream versions, seeds, hardware, runtime, paired measurements and failure cases in [results](../results/README.md). Link each completed experiment from the [ideas log](ideas-log.md).
