# GIFT-Eval-CTX · learning notes

## Research question

When does advance information improve a time series forecast?

The benchmark pairs series with information available about the forecast period. The demo compares two forecasts using mean absolute scaled error (MASE). The denominator is the mean absolute seasonal difference in the history. Lower is better.

## Follow one example

Read [the implementation](src/gift_eval_ctx/baseline.py) alongside the [demo output](results/demo.json). The [tests](tests/test_baseline.py) exercise a known result and an invalid input.

```mermaid
flowchart LR
    A["History and context"] --> B["Seasonal scaling"] --> C["Paired errors"]
```

## What could make the result misleading?

Context written after forecast time can reveal the target. Preserve publication timestamps.

## Reproduction

Run seasonal naive and history-only forecasts on identical windows. Report paired MASE by dataset and horizon and use the benchmark aggregation for leaderboard comparisons.
