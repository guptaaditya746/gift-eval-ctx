# Experiment Log

## When to ignore a hint

The 32-unit gate reduced relative MASE from 1.181 to 0.859 with mismatched effects. It still lost to the history forecast (0.842). With correct future-derived effects, gating increased error from 0.522 to 0.654. These are retrospective hint-use diagnostics on 3266 previously studied windows. The gate accepted 47.6% of mismatches and 65.8% of correct hints.

Use the structured effects and seasonal naive Parquet plus its config from Salesforce/GiftEvalCTX revision 3e687c3ef9d6e77a4bc53dff7e9b848931ec5119. Run `python scripts/test_reliability.py` and `python scripts/reliability.py --data DIR` with NumPy 1.26.4, pandas 3.0.2, PyArrow 23.0.1 and Torch 2.4.0. The first run rejected singleton groups. Exclude these from both arms to permit a within-group derangement. Fit on 6,730 development windows with equal clean and corrupted copies. Five seeds vote by mean probability, with a threshold of 0.5. Width 32 is the central comparison and 8 and 64 are checks. The JSON reports paired 95% resampling intervals over whole sources, conditional on one permutation. The scale inferred from published naive errors enters scoring only. The prior study already inspected this split.

## Failure analysis across ten hint permutations

Weighting the gate by the cost of a wrong choice cut clean relative error from 0.654 to 0.582. With shuffled hints it increased mean error from 0.873 to 0.908. Ignoring effects scored 0.842 in the corrupted arm. Neither learned policy cleared both controls. These effects use the true future.

Run `python scripts/repeated.py --data DIR` with the reliability-study inputs. The follow-up holds five training seeds and the width of 32 fixed. The new objective weights binary cross-entropy by the absolute difference in per-window error, clipped at the development 99th percentile. Derange within groups at seeds 41–50 and verify identical clean controls across repeats. Checkpoint each permutation locally. The repeated draws share the same 10 sources and quantify mismatch variability only. This exploratory comparison reuses the inspected split.

## Allocation closeout

The research step closed when the five-hour Codex allowance reached the reserved 5%. Slurm still had time available. One existing allocation served all eight studies. The work stopped before additional training. The first gate run rejected singleton groups. The repeated study used groups permitting derangement. A loss-weighted objective improved the clean arm and increased error with swapped hints.

## Full leaderboard entry for the frozen rules (To try 1, steps 1 and 4), 29 December 2026

**What ran.** The four rules with the strengths frozen in `results/rules_chosen.json` (shift 1, bump 0.75, season 0, stretch 0.25, cut on). No new tuning. All 10,000 examples, 20 sources, 78 (dataset, term) groups. Five start forecasts, all shipped with the dataset, so no model was run: the Chronos-2 + Toto-2 mean (`tsfm_average_forecast`), Moirai-2, Chronos-2, Toto-2.0-313m and TimesFM-3. Controls on the same examples: the start alone (no hints), cut to range only, and the same rules with the effects of another example from the same dataset and term (4 examples sit in groups of one and keep their own effects).

**Decision rule, fixed before scoring:** for every start, rules minus no-hints and rules minus wrong-hints must both have a 95% interval over whole sources below zero. The comparison with the paper's "Moirai-2 + Rules" is described only. **Outcome: met for all five starts.**

**Metric.** MASE is now computed directly with a line-by-line port of the official `metrics.py` (seasonal lag from the frequency, NaNs removed from the history, epsilon floor), not from a scale inferred from the naive score. Checks, all stored in the JSON:
- The port reproduces the shipped `mase` column of all 24 entries (largest relative gap 3.3e-16).
- Our aggregation equals the official leaderboard Space code (`src/leaderboard.py`, run unchanged) for all 24 entries (largest gap 2.2e-16).
- On the ten other sources the new code gives exactly the numbers of `results/rules.json` (0.8436, 0.5258, 1.1895).
- Our two entries, written in the official `eval/<id>/` format and scored by the official Space code, get the same numbers as ours.
- Moirai-2, Chronos-2, Toto-2 and TimesFM-3 alone give the paper's Table 1 numbers to three decimals.

**Commands** (data: `Salesforce/GiftEvalCTX` revision `3e687c3ef9d6e77a4bc53dff7e9b848931ec5119`, downloaded without login; Space: a clone of the public leaderboard Space):
```bash
python -I scripts/leaderboard_entry.py --data GiftEvalCTX --space GIFT-Eval-CTX-space --out SUBMISSION --limit 3   # smoke test
python -I scripts/leaderboard_entry.py --data GiftEvalCTX --space GIFT-Eval-CTX-space --out SUBMISSION             # full run, about 30 s
python -I scripts/plot_leaderboard_entry.py
```
numpy 2.4.6, pandas 3.1.2, Python 3.11, one CPU process, wall time 28.9 s. The two submission folders (`rules_frozen_tsfm_average`, `rules_frozen_moirai_2`, about 18 MB each) were written outside the repo; their SHA-256 is in the JSON. They were not submitted.

**Failures on the way.** The first smoke run crashed because the seasonal naive column was left out of the scored table (it is the divisor of every group). Fixed before the full run. The first chart coloured two hint-using entries as history-only (guessed from the name); now the colour comes from each entry's `config.json`.

**Not done.** Plan step 2 (rebuild the paper's three rules) and step 3 (improve the rules). The paper's rule baseline is not in the dataset or in the leaderboard Space, and the paper releases no code or forecasts for it, so the comparison with it has no interval.
