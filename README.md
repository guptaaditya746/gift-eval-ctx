# GIFT-Eval-CTX

**When does advance information improve a time series forecast?**

The benchmark pairs series with information available about the forecast period. The demo compares two forecasts using mean absolute scaled error (MASE). The denominator is the mean absolute seasonal difference in the history. Lower is better.

**Status** · CPU demonstration with synthetic inputs. Official evaluation pending.

## Quick start

Use Python 3.11 or newer from the repository root. The demo and tests use the standard library.

```bash
python scripts/demo.py
python -m unittest discover -s tests -v
```

The demo prints JSON. The [saved example](results/demo.json) is reproducible without a GPU or a dataset download.

## First experiment

Pin the dataset revision. Store series IDs, cutoffs, horizons and the timestamp of each context item. Verify that every input was available at forecast time.

[Run plan](docs/PLAN.md) · [Ideas log](docs/ideas-log.md) · [Learning notes](NOTES.md) · [Results](results/README.md)

[Project page](https://huggingface.co/spaces/Salesforce/GIFT-Eval-CTX) · [Technical reference](https://huggingface.co/datasets/Salesforce/GIFT-CTX)
