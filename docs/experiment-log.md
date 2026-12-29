# Experiment Log

## When to ignore a hint

The 32-unit gate reduced relative MASE from 1.181 to 0.859 with mismatched effects. It still lost to the history forecast (0.842). With correct future-derived effects, gating increased error from 0.522 to 0.654. These are retrospective hint-use diagnostics on 3266 previously studied windows. The gate accepted 47.6% of mismatches and 65.8% of correct hints.

Use the structured effects and seasonal naive Parquet plus its config from Salesforce/GiftEvalCTX revision 3e687c3ef9d6e77a4bc53dff7e9b848931ec5119. Run `python scripts/test_reliability.py` and `python scripts/reliability.py --data DIR` with NumPy 1.26.4, pandas 3.0.2, PyArrow 23.0.1 and Torch 2.4.0. The first run rejected singleton groups. Exclude these from both arms to permit a within-group derangement. Fit on 6,730 development windows with equal clean and corrupted copies. Five seeds vote by mean probability, with a threshold of 0.5. Width 32 is the central comparison and 8 and 64 are checks. The JSON reports paired 95% resampling intervals over whole sources, conditional on one permutation. The scale inferred from published naive errors enters scoring only. The prior study already inspected this split.

## Failure analysis across ten hint permutations

Weighting the gate by the cost of a wrong choice cut clean relative error from 0.654 to 0.582. With shuffled hints it increased mean error from 0.873 to 0.908. Ignoring effects scored 0.842 in the corrupted arm. Neither learned policy cleared both controls. These effects use the true future.

Run `python scripts/repeated.py --data DIR` with the reliability-study inputs. The follow-up holds five training seeds and the width of 32 fixed. The new objective weights binary cross-entropy by the absolute difference in per-window error, clipped at the development 99th percentile. Derange within groups at seeds 41–50 and verify identical clean controls across repeats. Checkpoint each permutation locally. The repeated draws share the same 10 sources and quantify mismatch variability only. This exploratory comparison reuses the inspected split.

## Allocation closeout

The research step closed when the five-hour Codex allowance reached the reserved 5%. Slurm still had time available. One existing allocation served all eight studies. The work stopped before additional training. The first gate run rejected singleton groups. The repeated study used groups permitting derangement. A loss-weighted objective improved the clean arm and increased error with swapped hints.
