# Experiment Log

## When to ignore a hint

The 32-unit gate reduced relative MASE from 1.181 to 0.859 with mismatched effects. It still lost to the history forecast (0.842). With correct future-derived effects, gating increased error from 0.522 to 0.654. These are retrospective hint-use diagnostics on 3266 previously studied windows. The gate accepted 47.6% of mismatches and 65.8% of correct hints.

Use the structured effects and seasonal naive Parquet plus its config from Salesforce/GiftEvalCTX revision 3e687c3ef9d6e77a4bc53dff7e9b848931ec5119. Run `python scripts/test_reliability.py` and `python scripts/reliability.py --data DIR` with NumPy 1.26.4, pandas 3.0.2, PyArrow 23.0.1 and Torch 2.4.0. The first run rejected singleton groups. Exclude these from both arms to permit a within-group derangement. Fit on 6,730 development windows with equal clean and corrupted copies. Five seeds vote by mean probability, with a threshold of 0.5. Width 32 is the central comparison and 8 and 64 are checks. The JSON reports paired 95% resampling intervals over whole sources, conditional on one permutation. The scale inferred from published naive errors enters scoring only. The prior study already inspected this split.
