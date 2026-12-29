"""The benchmark's own scoring, rewritten: MASE per example, then a geometric mean over (dataset, term) groups."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

KEYS = ["dataset", "term", "item_id", "window_id"]
BASELINE = "seasonal_naive"


def load_scores(folder):
    """One row per example, one column of MASE per method; and {id: config} of the methods."""
    columns, configs = [], {}
    for path in sorted(Path(folder, "eval").glob("*/config.json")):
        config = json.loads(path.read_text())
        frame = pd.read_parquet(next(path.parent.glob("*.parquet")), columns=[*KEYS, "mase"])
        columns.append(frame.set_index(KEYS)["mase"].astype(float).rename(config["id"]))
        configs[config["id"]] = config
    scores = pd.concat(columns, axis=1)
    if scores.isna().any().any():
        raise ValueError("the methods do not cover the same examples")
    return scores, configs


def relative(scores):
    """Mean MASE of every (dataset, term) group, divided by the seasonal naive forecast. Below 1 is better than naive."""
    means = scores.groupby(level=["dataset", "term"]).mean()
    return means.div(means[BASELINE], axis=0)


def leaderboard(scores):
    """The official number: geometric mean over the groups. Lower is better."""
    return np.exp(np.log(relative(scores)).mean())


def bootstrap(scores, draws=2000, seed=0):
    """Leaderboard numbers for many random draws of whole datasets. Examples of one dataset are not independent."""
    logs = np.log(relative(scores))
    names = logs.index.get_level_values("dataset").str.split("/").str[0]      # ett1/H and ett1/D are one source
    sums, sizes = logs.groupby(names).sum(), logs.groupby(names).size().to_numpy()
    picks = np.random.default_rng(seed).integers(0, len(sums), (draws, len(sums)))
    return pd.DataFrame(np.exp(sums.to_numpy()[picks].sum(1) / sizes[picks].sum(1)[:, None]), columns=logs.columns)
