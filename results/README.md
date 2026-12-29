# Results

| File | What it holds | Rebuild with |
|---|---|---|
| [rules.json](rules.json) | **Final check on ten untouched sources**, 29 December 2026: scores, intervals, differences | `scripts/rules_study.py --data FOLDER --final` |
| [leaderboard_entry.json](leaderboard_entry.json) | **Frozen rules on all 10,000 examples**, 5 start forecasts, by horizon and by development/other sources, controls, official-code checks, leaderboard rank | `scripts/leaderboard_entry.py --data FOLDER --space SPACE --out SUBMISSION` |
| [rules_chosen.json](rules_chosen.json) | The two halves of the sources and the chosen strengths, saved before the final check | `scripts/rules_study.py --data FOLDER` |
| [reliability.json](reliability.json) | Follow-up gate study: correct versus wrong hints, per source (diagnostic, windows already seen) | `scripts/reliability.py --data FOLDER` |
| [repeated.json](repeated.json) | The gate under ten different hint shuffles, plus a cost-weighted gate | `scripts/repeated.py --data FOLDER` |
| [demo.json](demo.json) | Made-up numbers that show the metric | `scripts/demo.py` |

Data: `Salesforce/GiftEvalCTX`, revision `3e687c3ef9d6e77a4bc53dff7e9b848931ec5119`. Hardware: one CPU process. The main study took under a minute and trains no model. The follow-up gate studies train small neural gates.
