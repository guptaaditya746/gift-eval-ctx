# Results

| File | What it holds | Rebuild with |
|---|---|---|
| [rules.json](rules.json) | **Final check on ten untouched sources**, 29 December 2026: scores, intervals, differences | `scripts/rules_study.py --data FOLDER --final` |
| [rules_chosen.json](rules_chosen.json) | The two halves of the sources and the chosen strengths, saved before the final check | `scripts/rules_study.py --data FOLDER` |
| [demo.json](demo.json) | Made-up numbers that show the metric | `scripts/demo.py` |

Data: `Salesforce/GiftEvalCTX`, revision `3e687c3ef9d6e77a4bc53dff7e9b848931ec5119`. Hardware: one CPU process, under a minute in total. No model was trained or run.
